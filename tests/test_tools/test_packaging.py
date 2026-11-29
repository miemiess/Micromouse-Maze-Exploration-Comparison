"""打包相关的测试：打包版启动时的工作区同步规则（tools/MazesTest/packaging/launcher.py）与版本号检查。

不需要 PyInstaller 和 PySide6；真正的打包与冒烟测试由 build.py --smoke-test 完成。
"""

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
PACKAGING = ROOT / "tools" / "MazesTest" / "packaging"


def _load(name: str, path: Path):
    """按文件路径导入模块（不把 packaging/ 加入 sys.path）。"""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


launcher = _load("maze_launcher", PACKAGING / "launcher.py")
build = _load("maze_build", PACKAGING / "build.py")


def make_bundle(folder: Path, files: dict[str, str], version: str) -> Path:
    """写出一个假的安装包 project/：文件内容与 bundle.json 清单。"""
    for rel, text in files.items():
        (folder / rel).parent.mkdir(parents=True, exist_ok=True)
        (folder / rel).write_text(text, encoding="utf-8")
    digests = {rel: hashlib.sha256(text.encode()).hexdigest() for rel, text in files.items()}
    manifest = {"version": version, "id": f"id-{version}", "files": digests}
    (folder / launcher.MANIFEST).write_text(json.dumps(manifest), encoding="utf-8")
    return folder


class WorkspaceSyncTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.ws = self.base / "workspace"
        self.v1 = {"src/core/a.py": "a1", "src/ext/algorithms/b.py": "b1", "tools/MazesTest/c.py": "c1",
                   "src/old.py": "old", "src/old_edited.py": "old", "mazes/classic/m.json": "m1",
                   "mazes/classic/n.json": "n1"}
        launcher.sync_workspace(make_bundle(self.base / "v1", self.v1, "1"), self.ws)

    def tearDown(self):
        self.tmp.cleanup()

    def read(self, rel: str) -> str:
        return (self.ws / rel).read_text(encoding="utf-8")

    def test_first_sync_copies_everything_then_skips(self):
        """首次同步复制全部文件并记录清单；清单不变时不再同步。"""
        for rel, text in self.v1.items():
            self.assertEqual(self.read(rel), text)
        self.assertEqual(json.loads(self.read(launcher.INSTALLED))["version"], "1")
        self.assertIsNone(launcher.sync_workspace(self.base / "v1", self.ws))

    def test_missing_code_file_is_restored(self):
        """清单相同但程序文件被删：重新同步补回；只删地图不触发同步（用户可以清理地图库）。"""
        (self.ws / "src/core/a.py").unlink()
        counts = launcher.sync_workspace(self.base / "v1", self.ws)
        self.assertEqual(counts, {"added": 1})
        self.assertEqual(self.read("src/core/a.py"), "a1")
        (self.ws / "mazes/classic/m.json").unlink()
        self.assertIsNone(launcher.sync_workspace(self.base / "v1", self.ws))
        self.assertFalse((self.ws / "mazes/classic/m.json").exists())

    def test_upgrade_keeps_user_work(self):
        """升级：未改过的文件更新；改过的程序文件备份后覆盖，新版本没动的保留；改过的地图保留；用户新增文件不动。"""
        (self.ws / "src/core/a.py").write_text("a-user", encoding="utf-8")            # 新版本也改了
        (self.ws / "tools/MazesTest/c.py").write_text("c-user", encoding="utf-8")     # 新版本没改
        (self.ws / "mazes/classic/m.json").write_text("m-user", encoding="utf-8")     # 用户的地图
        (self.ws / "src/old_edited.py").write_text("edited", encoding="utf-8")        # 新版本删除、用户改过
        (self.ws / "src/ext/algorithms/mine.py").write_text("mine", encoding="utf-8")  # 用户新增
        v2 = {"src/core/a.py": "a2", "src/ext/algorithms/b.py": "b2", "tools/MazesTest/c.py": "c1",
              "mazes/classic/m.json": "m2", "mazes/classic/n.json": "n2", "src/new.py": "new"}
        counts = launcher.sync_workspace(make_bundle(self.base / "v2", v2, "2"), self.ws)

        self.assertEqual(self.read("src/core/a.py"), "a2")
        backups = list((self.ws / "src/core").glob("a.py.bak-*"))
        self.assertEqual([b.read_text(encoding="utf-8") for b in backups], ["a-user"])
        self.assertEqual(self.read("src/ext/algorithms/b.py"), "b2")
        self.assertEqual(self.read("tools/MazesTest/c.py"), "c-user")
        self.assertEqual(self.read("mazes/classic/m.json"), "m-user")
        self.assertEqual(self.read("mazes/classic/n.json"), "n2")
        self.assertEqual(self.read("src/new.py"), "new")
        self.assertFalse((self.ws / "src/old.py").exists())
        self.assertEqual(self.read("src/old_edited.py"), "edited")
        self.assertEqual(self.read("src/ext/algorithms/mine.py"), "mine")
        self.assertEqual(counts, {"added": 1, "updated": 3, "backed_up": 1, "kept": 2, "removed": 1})
        self.assertEqual(json.loads(self.read(launcher.INSTALLED))["version"], "2")

    def test_existing_folder_without_manifest(self):
        """工作区已有文件但没有清单（如 MAZE_EXPLORER_HOME 指向旧目录）：不同的程序文件先备份，地图保留。"""
        other = self.base / "other"
        (other / "src/core").mkdir(parents=True)
        (other / "src/core/a.py").write_text("mine", encoding="utf-8")
        (other / "mazes/classic").mkdir(parents=True)
        (other / "mazes/classic/m.json").write_text("my map", encoding="utf-8")
        launcher.sync_workspace(self.base / "v1", other)
        self.assertEqual((other / "src/core/a.py").read_text(encoding="utf-8"), "a1")
        self.assertEqual(len(list((other / "src/core").glob("a.py.bak-*"))), 1)
        self.assertEqual((other / "mazes/classic/m.json").read_text(encoding="utf-8"), "my map")

    def test_workspace_location(self):
        """MAZE_EXPLORER_HOME 优先；否则为各平台用户数据目录下的 MicromouseMazeExplorer。"""
        with patch.dict(os.environ, {launcher.HOME_ENV: str(self.base / "custom")}):
            self.assertEqual(launcher.default_workspace(), self.base / "custom")
        with patch.dict(os.environ, {launcher.HOME_ENV: ""}):
            self.assertEqual(launcher.default_workspace().name, launcher.APP_ID)


class VersionTests(unittest.TestCase):
    def test_version_and_release_tag(self):
        """build.py 读到的版本号与 app/__init__.py 一致；发布标签必须是 app-v<版本号>。"""
        text = (ROOT / "tools" / "MazesTest" / "app" / "__init__.py").read_text(encoding="utf-8")
        version = re.search(r'^__version__ = "([^"]+)"', text, re.M).group(1)
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        self.assertEqual(build.read_version(), version)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(build.main(["--check-tag", f"app-v{version}"]), 0)
        with self.assertRaises(SystemExit):
            build.main(["--check-tag", "app-v0.0.0-wrong"])
        self.assertIn(f"v{version}", build.usage_text(version, "windows"))
        self.assertIn(f"-v{version}-macos-arm64.dmg", build.release_notes(version))


if __name__ == "__main__":
    unittest.main()
