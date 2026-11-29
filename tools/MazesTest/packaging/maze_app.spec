# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller 配置：打包上位机（由 build.py 调用，也可直接 python -m PyInstaller <本文件>）。

打包方式（原因见 launcher.py）：
    - 程序入口是 launcher.py；src/、tools/MazesTest/、mazes/ 以源码原样放进 project/，启动时同步到工作区再导入；
    - 这些模块仍交给 PyInstaller 分析（hiddenimports），以便收齐它们用到的标准库、PySide6 和 matplotlib，
      分析后再从 PYZ 中剔除，避免同一模块出现两份；
    - 生成 project/bundle.json 清单（版本、构建标识、每个文件的 sha256），供启动时判断是否需要同步。
"""

import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(SPECPATH)                 # tools/MazesTest/packaging
APP_DIR = HERE.parent                 # tools/MazesTest
ROOT = APP_DIR.parents[1]             # 项目根目录
SRC = ROOT / "src"
NAME = "MicromouseMazeExplorer"
DISPLAY_NAME = "Micromouse Maze Explorer"
BUNDLE_ID = "io.github.miemiess.micromouse-maze-explorer"
VERSION = re.search(r'^__version__ = "([^"]+)"', (APP_DIR / "app" / "__init__.py").read_text(encoding="utf-8"),
                    re.M).group(1)
ICON = APP_DIR / "app" / "icon.png"   # PyInstaller 借助 Pillow 转成 .ico / .icns

SHIPPED = ("src", "tools/MazesTest", "mazes")            # 随包分发、启动时同步到工作区的目录
SKIP_PARTS = {"__pycache__", ".DS_Store", ".pytest_cache"}
SKIP_PREFIXES = ("tools/MazesTest/packaging/",)           # 打包脚本本身不分发
MODULE_ROOTS = (SRC, APP_DIR)                             # 与源码运行时 sys.path 中的目录一致
# 用户自己写的新算法常用、但现有代码未必导入的标准库模块，一并打包。
EXTRA_STDLIB = ["array", "bisect", "copy", "decimal", "fractions", "functools", "heapq", "itertools",
                "operator", "queue", "random", "statistics", "string", "textwrap"]


def shipped_files() -> dict[str, Path]:
    """要分发的文件：{相对项目根目录的 POSIX 路径: 源文件}。"""
    files = {}
    for top in SHIPPED:
        for path in sorted((ROOT / top).rglob("*")):
            rel = path.relative_to(ROOT).as_posix()
            if (path.is_file() and not SKIP_PARTS & set(path.parts) and path.suffix != ".pyc"
                    and not rel.startswith(SKIP_PREFIXES)):
                files[rel] = path
    return files


def own_modules(files: dict[str, Path]) -> list[str]:
    """分发的 .py 文件对应的模块名（相对 src/ 或 tools/MazesTest/），如 core.rules、app.main_window。"""
    modules = []
    for path in files.values():
        base = next((r for r in MODULE_ROOTS if path.is_relative_to(r)), None)
        if base is None or path.suffix != ".py":
            continue
        parts = path.relative_to(base).with_suffix("").parts
        modules.append(".".join(parts[:-1] if parts[-1] == "__init__" else parts))
    return sorted(set(modules))


def git_describe() -> str:
    """当前提交号；有未提交改动时加 +dirty；不是仓库时为空字符串。"""
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True,
                                capture_output=True, timeout=10).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", *SHIPPED], cwd=ROOT, text=True,
                               capture_output=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""
    return commit + ("+dirty" if commit and dirty else "")


def write_manifest(files: dict[str, Path], folder: Path) -> Path:
    """写出 bundle.json：id 由版本号和全部文件内容决定，任何文件变化都会触发工作区同步。"""
    digests = {rel: hashlib.sha256(path.read_bytes()).hexdigest() for rel, path in files.items()}
    build_id = hashlib.sha256(json.dumps([VERSION, digests], sort_keys=True).encode()).hexdigest()[:16]
    manifest = {"app": NAME, "version": VERSION, "id": build_id, "commit": git_describe(),
                "built": datetime.now(timezone.utc).isoformat(timespec="seconds"), "files": digests}
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "bundle.json"
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return path


def windows_version_info():
    """Windows 可执行文件的版本资源（资源管理器“属性 → 详细信息”中显示）。"""
    from PyInstaller.utils.win32.versioninfo import (FixedFileInfo, StringFileInfo, StringStruct,
                                                     StringTable, VarFileInfo, VarStruct, VSVersionInfo)
    numbers = (tuple(int(n) for n in re.findall(r"\d+", VERSION)[:4]) + (0, 0, 0, 0))[:4]
    strings = {"FileDescription": f"{DISPLAY_NAME}（电脑鼠迷宫探索）", "FileVersion": VERSION,
               "InternalName": NAME, "OriginalFilename": f"{NAME}.exe", "ProductName": DISPLAY_NAME,
               "ProductVersion": VERSION, "CompanyName": "CTAI Micromouse Project",
               "LegalCopyright": "CTAI Micromouse Project"}
    return VSVersionInfo(
        ffi=FixedFileInfo(filevers=numbers, prodvers=numbers),
        kids=[StringFileInfo([StringTable("080404B0", [StringStruct(k, v) for k, v in strings.items()])]),
              VarFileInfo([VarStruct("Translation", [0x0804, 1200])])])


def macos_minimum(binaries) -> str:
    """打进包的二进制中要求最高的最低系统版本（写入 LSMinimumSystemVersion，旧系统上给出明确提示）。"""
    from PyInstaller.utils.osx import macosx_version_min
    best = (11, 0, 0)
    for _dest, src, typecode in binaries:
        if typecode in ("BINARY", "EXTENSION"):
            try:
                best = max(best, macosx_version_min(src))
            except Exception:  # noqa: BLE001  非 Mach-O 文件（如脚本）跳过
                continue
    return ".".join(map(str, best[:2]))


FILES = shipped_files()
MODULES = own_modules(FILES)
OWN_TOP = {name.split(".")[0] for name in MODULES}
MANIFEST = write_manifest(FILES, Path(workpath))
DATAS = [(str(path), str(Path("project", rel).parent)) for rel, path in FILES.items()]
DATAS.append((str(MANIFEST), "project"))

a = Analysis(
    [str(HERE / "launcher.py")],
    pathex=[str(r) for r in MODULE_ROOTS],
    datas=DATAS,
    hiddenimports=MODULES + EXTRA_STDLIB,
    excludes=["tkinter", "_tkinter"],
    noarchive=False,
)
# 自己的模块只用于依赖分析：运行时从工作区的源码导入。
a.pure = [entry for entry in a.pure if entry[0].split(".")[0] not in OWN_TOP]

pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=NAME,
    console=False,
    upx=False,
    icon=str(ICON),
    version=windows_version_info() if sys.platform == "win32" else None,
)
coll = COLLECT(exe, a.binaries, a.datas, upx=False, name=NAME)

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name=f"{NAME}.app",
        icon=str(ICON),
        bundle_identifier=BUNDLE_ID,
        version=VERSION,
        info_plist={
            "CFBundleName": DISPLAY_NAME,
            "CFBundleDisplayName": DISPLAY_NAME,
            "CFBundleVersion": VERSION,
            "LSMinimumSystemVersion": macos_minimum(a.binaries),
            "LSApplicationCategoryType": "public.app-category.education",
            "NSHumanReadableCopyright": "CTAI Micromouse Project",
        },
    )
