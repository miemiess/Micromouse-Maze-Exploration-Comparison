"""打包上位机：在当前平台生成免安装版本（不需要 Python 环境），输出到项目根目录的 dist/。

    python -m pip install -r tools/MazesTest/packaging/requirements-build.txt
    python tools/MazesTest/packaging/build.py                 # Windows → .zip；macOS → .dmg
    python tools/MazesTest/packaging/build.py --smoke-test    # 打包后在临时工作区启动一次并自检
    python tools/MazesTest/packaging/build.py --check-tag app-v1.0.0   # 发布前检查标签与版本号一致
    python tools/MazesTest/packaging/build.py --release-notes          # 写出 dist/release-notes.md

PyInstaller 不能交叉编译：Windows 版要在 Windows 上打包。推送 app-v* 标签后，
GitHub Actions（.github/workflows/release-app.yml）会在 Windows 和 macOS 上分别打包并发布到 Releases。
"""

import argparse
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP_DIR = HERE.parent
ROOT = APP_DIR.parents[1]
NAME = "MicromouseMazeExplorer"
DIST = ROOT / "dist"
WORK = ROOT / "build" / "pyinstaller"
PYI_DIST = DIST / "pyinstaller"
REPO_URL = re.search(r'^REPO_URL = "([^"]+)"', (APP_DIR / "app" / "__init__.py").read_text(encoding="utf-8"),
                     re.M).group(1)


def read_version() -> str:
    """读取 tools/MazesTest/app/__init__.py 中的 __version__（不导入 PySide6）。"""
    text = (APP_DIR / "app" / "__init__.py").read_text(encoding="utf-8")
    return re.search(r'^__version__ = "([^"]+)"', text, re.M).group(1)


def platform_tag() -> str:
    """安装包文件名中的平台标记，如 windows-x64、macos-arm64。"""
    machine = platform.machine().lower()
    arch = {"amd64": "x64", "x86_64": "x64" if sys.platform == "win32" else "x86_64",
            "aarch64": "arm64"}.get(machine, machine)
    system = {"win32": "windows", "darwin": "macos"}.get(sys.platform, sys.platform)
    return f"{system}-{arch}"


def usage_text(version: str, system: str) -> str:
    """Plain-text README bundled inside the standalone archive. system is 'windows' or 'macos'."""
    install = {
        "windows": [
            "1. Extract the entire ZIP archive first (do not double-click inside the ZIP preview).",
            f"2. Double-click {NAME}.exe to launch. No Python or external dependencies are required.",
            "3. On first launch, if Windows SmartScreen appears, click 'More info' -> 'Run anyway' (unsigned build).",
        ],
        "macos": [
            f"1. Open the DMG and drag {NAME}.app into Applications (Apple Silicon / M-series Mac required).",
            "2. If macOS warns about an unverified developer, open System Settings -> Privacy & Security",
            "   and click 'Open Anyway', or run in Terminal:",
            f"   xattr -dr com.apple.quarantine /Applications/{NAME}.app",
        ],
    }[system]
    data_dir = {"windows": r"%LOCALAPPDATA%\MicromouseMazeExplorer",
                "macos": "~/Library/Application Support/MicromouseMazeExplorer"}[system]
    return "\n".join([
        f"Micromouse Maze Explorer v{version}",
        "",
        "[Installation & Running]",
        *install,
        "",
        "[Data Directory]",
        f"  {data_dir}",
        "  The map library (mazes/), exported figures and results (results/), and algorithm",
        "  source code (src/) live here. Open it anytime via Help -> Open Data Folder.",
        "  Files are synced automatically on first launch. Upgrading updates program files",
        "  only; your custom maps and results are preserved, and modified program files are",
        "  backed up as <filename>.bak-<timestamp> before updating.",
        "",
        "[Adding Custom Algorithms]",
        "  Place a new algorithm file in src/ext/algorithms/ inside the data directory",
        "  (see src/ext/README.md) and restart the app. Standard library modules and numpy",
        "  are available.",
        "",
        f"Project & Releases: {REPO_URL}/releases",
        "",
    ])


def release_notes(version: str) -> str:
    """GitHub Release notes (Markdown)."""
    tag = f"v{version}"
    return "\n".join([
        f"Micromouse Maze Explorer {tag}: **No Python installation required** — download and run directly.",
        "",
        "| Platform | Download | How to Run |",
        "| --- | --- | --- |",
        f"| Windows 10 / 11 (64-bit) | `{NAME}-{tag}-windows-x64.zip` | Extract all files, then double-click `{NAME}.exe` |",
        f"| macOS (Apple Silicon) | `{NAME}-{tag}-macos-arm64.dmg` | Open DMG and drag the app into Applications |",
        "",
        "**First-launch OS prompts** (unsigned build):",
        "- Windows SmartScreen: click **More info** → **Run anyway**.",
        "- macOS Gatekeeper: open **System Settings → Privacy & Security** and click **Open Anyway**, "
        f"or run `xattr -dr com.apple.quarantine /Applications/{NAME}.app`.",
        "",
        "**Data Directory**: Maps, exported figures/results, and algorithm sources are stored in "
        "`%LOCALAPPDATA%\\MicromouseMazeExplorer` (Windows) or "
        "`~/Library/Application Support/MicromouseMazeExplorer` (macOS), accessible via **Help → Open Data Folder**. "
        "Upgrades update program files only and preserve user maps and results.",
        "",
        f"Documentation: [tools/MazesTest/README.md]({REPO_URL}/blob/main/tools/MazesTest/README.md).",
        "",
    ])


def run_pyinstaller() -> None:
    """用 maze_app.spec 打包到 dist/pyinstaller/。"""
    subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
                    "--distpath", str(PYI_DIST), "--workpath", str(WORK), str(HERE / "maze_app.spec")],
                   check=True, cwd=ROOT)


def executable() -> Path:
    """打包出的可执行文件。"""
    if sys.platform == "darwin":
        return PYI_DIST / f"{NAME}.app" / "Contents" / "MacOS" / NAME
    return PYI_DIST / NAME / (f"{NAME}.exe" if sys.platform == "win32" else NAME)


def package_zip(version: str) -> Path:
    """把 dist/pyinstaller/<NAME>/ 连同使用说明压缩为 dist/<NAME>-v<版本>-<平台>.zip。"""
    folder = f"{NAME}-v{version}"
    out = DIST / f"{folder}-{platform_tag()}.zip"
    source = PYI_DIST / NAME
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(source.rglob("*")):
            if path.is_file():
                archive.write(path, f"{folder}/{path.relative_to(source).as_posix()}")
        archive.writestr(f"{folder}/README.txt", usage_text(version, "windows").encode("utf-8-sig"))
    return out


def package_dmg(version: str) -> Path:
    """把 .app、“应用程序”快捷方式和使用说明做成 dist/<NAME>-v<版本>-<平台>.dmg。"""
    out = DIST / f"{NAME}-v{version}-{platform_tag()}.dmg"
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / "dmg"
        stage.mkdir()
        # ditto 保留框架中的符号链接和代码签名
        subprocess.run(["ditto", str(PYI_DIST / f"{NAME}.app"), str(stage / f"{NAME}.app")], check=True)
        (stage / "Applications").symlink_to("/Applications")
        (stage / "README.txt").write_text(usage_text(version, "macos"), encoding="utf-8")
        out.unlink(missing_ok=True)
        for attempt in range(3):  # hdiutil 偶尔报 “Resource busy”，重试即可
            result = subprocess.run(["hdiutil", "create", "-volname", f"Micromouse Maze Explorer {version}",
                                     "-srcfolder", str(stage), "-ov", "-format", "UDZO", str(out)])
            if result.returncode == 0:
                break
            time.sleep(5 * (attempt + 1))
        else:
            sys.exit("hdiutil create failed")
    return out


def smoke_test() -> None:
    """在临时工作区启动打包后的程序：主窗口自检（launcher.install_smoke_test），再用同一工作区做一次命令行导出。

    Raises:
        SystemExit: 任一步失败（同时打印工作区日志）。
    """
    exe = executable()
    with tempfile.TemporaryDirectory() as tmp:
        home, report, figures = Path(tmp) / "home", Path(tmp) / "report.txt", Path(tmp) / "figures"
        env = {**os.environ, "QT_QPA_PLATFORM": "offscreen", "MAZE_EXPLORER_HOME": str(home)}

        def fail(message: str) -> None:
            for log in sorted((home / "logs").glob("*.log")) if (home / "logs").is_dir() else []:
                print(f"--- {log.name}\n{log.read_text(encoding='utf-8', errors='replace')}")
            sys.exit(f"smoke test failed: {message}")

        started = time.perf_counter()
        result = subprocess.run([str(exe)], env={**env, "MAZE_EXPLORER_SMOKE_TEST": str(report)}, timeout=600)
        text = report.read_text(encoding="utf-8") if report.is_file() else "(no report)"
        print(f"[smoke] GUI check, exit {result.returncode}, {time.perf_counter() - started:.1f}s\n{text}")
        if result.returncode != 0 or not text.startswith("OK"):
            fail("GUI self-check")

        maze = home / "mazes" / "classic" / "external_uk2011f.json"
        result = subprocess.run([str(exe), "--export", str(maze), "--strategy", "flood_fill", "-o", str(figures)],
                                env=env, timeout=600)
        pngs = sorted(p.name for p in figures.glob("*.png"))
        print(f"[smoke] CLI export, exit {result.returncode}: {pngs}")
        if result.returncode != 0 or not pngs:
            fail("CLI export")


def main(argv: list[str] | None = None) -> int:
    """命令行入口。"""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--smoke-test", action="store_true", help="打包后启动一次并自检")
    parser.add_argument("--check-tag", metavar="TAG", help="只检查发布标签是否等于 app-v<版本号>")
    parser.add_argument("--release-notes", action="store_true", help="只写出 dist/release-notes.md")
    args = parser.parse_args(argv)
    version = read_version()

    if args.check_tag is not None:
        expected = f"app-v{version}"
        if args.check_tag != expected:
            sys.exit(f"tag {args.check_tag!r} does not match version in tools/MazesTest/app/__init__.py "
                     f"(expected {expected!r})")
        print(f"tag ok: {expected}")
        return 0
    DIST.mkdir(parents=True, exist_ok=True)
    if args.release_notes:
        path = DIST / "release-notes.md"
        path.write_text(release_notes(version), encoding="utf-8")
        print(path)
        return 0

    print(f"building {NAME} v{version} for {platform_tag()} with Python {platform.python_version()}")
    shutil.rmtree(PYI_DIST, ignore_errors=True)
    run_pyinstaller()
    if args.smoke_test:
        smoke_test()
    package = package_dmg(version) if sys.platform == "darwin" else package_zip(version)
    print(f"package: {package} ({package.stat().st_size / 2 ** 20:.1f} MiB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
