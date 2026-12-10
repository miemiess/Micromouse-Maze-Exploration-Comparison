"""打包版上位机的启动入口：PyInstaller 冻结后执行的脚本（源码运行时不使用）。

上位机运行时扫描 src/ 中的算法与规则层，读写 mazes/ 与 results/，这些路径都由源码文件位置推出项目根目录
（simulation.ROOT 等）。因此打包时不把这些源码编进程序，而是把 src/、tools/MazesTest/、mazes/ 原样放进
安装包的 project/ 目录（maze_app.spec），启动时：

    1. 把 project/ 同步到可写的数据目录（工作区）；
    2. 把工作区的 src/ 与 tools/MazesTest/ 加入导入路径，运行 maze_app.main()。

于是算法发现、规则层、实验计划都与源码运行完全相同；在工作区的 src/ext/algorithms/ 放入新算法文件，
重启后即出现在列表中；地图库、导出图片和实验结果都写在工作区，升级版本时不会丢失。

工作区位置（环境变量 MAZE_EXPLORER_HOME 可覆盖）：
    Windows  %LOCALAPPDATA%\\MicromouseMazeExplorer
    macOS    ~/Library/Application Support/MicromouseMazeExplorer
    其他     $XDG_DATA_HOME/MicromouseMazeExplorer（默认 ~/.local/share/MicromouseMazeExplorer）

同步规则见 sync_workspace()。环境变量 MAZE_EXPLORER_SMOKE_TEST=<报告文件> 时启动后自检并自动退出（build.py --smoke-test）。
"""

import hashlib
import json
import os
import shutil
import sys
import tempfile
import traceback
from collections import Counter
from datetime import datetime
from pathlib import Path

APP_ID = "MicromouseMazeExplorer"
MANIFEST = "bundle.json"      # 安装包 project/ 中的文件清单（maze_app.spec 生成）：版本、构建标识、{相对路径: sha256}
INSTALLED = ".bundle.json"    # 工作区中记录的“上次同步的清单”，用来判断文件是否被用户改过
CODE_DIRS = ("src/", "tools/")  # 程序文件；其余（mazes/）是数据文件
HOME_ENV = "MAZE_EXPLORER_HOME"
SMOKE_ENV = "MAZE_EXPLORER_SMOKE_TEST"
LOG_LIMIT = 1_000_000         # 日志超过该字节数时轮换一次


def default_workspace() -> Path:
    """工作区目录：环境变量 MAZE_EXPLORER_HOME 优先，否则为各平台的用户数据目录。"""
    override = os.environ.get(HOME_ENV)
    if override:
        return Path(override).expanduser()
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    return base / APP_ID


def file_hash(path: Path) -> str:
    """文件内容的 sha256（十六进制）。"""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _backup(path: Path) -> Path:
    """把 path 复制为同目录下不重名的 <文件名>.bak-<时间>（.bak 后缀不会被当作算法模块导入）。"""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = path.with_name(f"{path.name}.bak-{stamp}")
    index = 2
    while backup.exists():
        backup = path.with_name(f"{path.name}.bak-{stamp}-{index}")
        index += 1
    shutil.copyfile(path, backup)
    return backup


def sync_workspace(bundle: Path, workspace: Path) -> Counter | None:
    """把安装包的 project/（bundle）同步到工作区，返回各类操作的计数；已是最新时返回 None。

    清单相同且程序文件齐全时直接跳过（日常启动只读两个小 JSON）。否则逐个文件比较：
        - 工作区没有 / 内容已相同：复制 / 跳过；
        - 用户没改过（与上次同步的清单一致）：用新版本覆盖；
        - 用户改过、且新版本没有改动这个文件：保留用户的版本；
        - 用户改过、且新版本也改了：程序文件（src/、tools/）先备份为 *.bak-<时间> 再覆盖，
          保证程序与安装包一致；数据文件（mazes/）保留用户的版本；
        - 旧版本有、新版本删除的文件：用户没改过就删除，改过就保留。
    用户自己新增的文件（新算法、新地图、实验结果）从不改动。中途失败时下次启动会重新同步。
    """
    new = json.loads((bundle / MANIFEST).read_text(encoding="utf-8"))
    marker = workspace / INSTALLED
    try:
        old = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    old_files = old.get("files", {})
    if old.get("id") == new["id"] and all(
            (workspace / rel).is_file() for rel in new["files"] if rel.startswith(CODE_DIRS)):
        return None

    counts = Counter()
    for rel, digest in new["files"].items():
        target = workspace / rel
        if target.is_file():
            current = file_hash(target)
            if current == digest:
                continue
            if current != old_files.get(rel):        # 用户改过（或不是上次同步写入的文件）
                if old_files.get(rel) == digest or not rel.startswith(CODE_DIRS):
                    counts["kept"] += 1
                    continue
                _backup(target)
                counts["backed_up"] += 1
            counts["updated"] += 1
        else:
            counts["added"] += 1
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(bundle / rel, target)  # 不保留时间戳：让 __pycache__ 按新的修改时间失效
    for rel, digest in old_files.items():
        target = workspace / rel
        if rel not in new["files"] and target.is_file() and file_hash(target) == digest:
            target.unlink()
            counts["removed"] += 1

    tmp = marker.with_name(marker.name + ".tmp")
    tmp.write_text(json.dumps({key: new[key] for key in ("id", "version", "files")}, ensure_ascii=False),
                   encoding="utf-8")
    tmp.replace(marker)
    return counts


def redirect_output(workspace: Path) -> Path:
    """无控制台（Windows 窗口程序）时把 stdout / stderr 写入工作区 logs/app.log，返回日志路径。"""
    log_dir = workspace / "logs"
    log = log_dir / "app.log"
    if sys.stdout is not None and sys.stderr is not None:
        return log
    log_dir.mkdir(parents=True, exist_ok=True)
    if log.is_file() and log.stat().st_size > LOG_LIMIT:
        log.replace(log_dir / "app.old.log")
    stream = open(log, "a", encoding="utf-8", buffering=1)  # noqa: SIM115  进程结束时关闭
    sys.stdout = sys.stdout or stream
    sys.stderr = sys.stderr or stream
    return log


def report_crash(workspace: Path | None) -> Path | None:
    """记录当前异常到 logs/crash.log；非自检模式下再弹窗说明。返回日志路径（写入失败时为 None）。"""
    text = f"{datetime.now():%Y-%m-%d %H:%M:%S}\n{traceback.format_exc()}"
    log = None
    for folder in ([workspace / "logs"] if workspace else []) + [Path(tempfile.gettempdir())]:
        try:
            folder.mkdir(parents=True, exist_ok=True)
            log = folder / "crash.log"
            log.write_text(text, encoding="utf-8")
            break
        except OSError:
            log = None
    if sys.stderr is not None:
        print(text, file=sys.stderr)
    if not os.environ.get(SMOKE_ENV):
        try:
            from PySide6.QtWidgets import QApplication, QMessageBox
            app = QApplication.instance() or QApplication(sys.argv[:1])  # noqa: F841  弹窗前需要
            tail = "\n".join(text.strip().splitlines()[-6:])
            QMessageBox.critical(None, "Micromouse Maze Explorer: Startup Failed",
                                 f"An error occurred while starting the application. Details have been written to:\n{log}\n\n{tail}")
        except Exception:  # noqa: BLE001  弹窗失败时只保留日志
            pass
    return log


def _smoke_checks(app) -> list[str]:
    """主窗口显示后的自检：版本号、算法与地图、每个算法跑一张图并导出结果和图表、画布导出 PNG。

    Raises:
        AssertionError: 任意一项不满足。
    """
    from app import __version__
    from app.export import render_image, save_png
    from app.main_window import MainWindow
    from core.experiments import ExperimentRun, write_outputs
    from core.rules import BASIC
    from simulation import ROOT, Maze

    windows = [w for w in app.topLevelWidgets() if isinstance(w, MainWindow)]
    assert windows and windows[0].isVisible(), "Main window is not visible"
    window = windows[0]
    assert f"v{__version__}" in window.windowTitle(), f"Version missing from window title: {window.windowTitle()}"
    status = window.statusBar().currentMessage()
    assert "Failed to import" not in status, status
    names = [name for name, info in window.algorithms.items() if BASIC.supports(info)]
    maps = window.library.maps()
    assert names and maps, f"Found {len(names)} algorithms and {len(maps)} maps"
    lines = [f"version {__version__}", f"root {ROOT}", f"algorithms {len(window.algorithms)}",
             f"maps {len(maps)}"]

    maze_path = ROOT / "mazes" / "classic" / "external_uk2011f.json"
    run = ExperimentRun([maze_path if maze_path.is_file() else maps[0]], names, experiment="smoke")
    rows = run.run_all()
    assert len(rows) == len(names), f"Ran {len(rows)} times, expected {len(names)}"
    with tempfile.TemporaryDirectory() as tmp:
        out = write_outputs(run, Path(tmp) / "smoke")
        figures = sorted(p.name for p in (out / "figures").glob("*.png"))
        assert figures, "No summary figures were generated"
        png = save_png(render_image(Maze.from_json(run.maze_paths[0]), size=300, title="smoke"),
                       Path(tmp) / "canvas.png")
        assert png.stat().st_size > 0, "Exported canvas PNG is empty"
    statuses = Counter(row["status"] for row in rows)
    lines.append(f"runs {len(rows)}: " + ", ".join(f"{k} {v}" for k, v in sorted(statuses.items())))
    lines.append(f"figures {len(figures)}")
    return lines


def install_smoke_test(report: Path) -> None:
    """事件循环开始后运行自检，把结果写入 report（首行 OK / FAIL），并以 0 / 1 退出。"""
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication(sys.argv[:1])  # maze_app.main() 会复用这个实例

    def check() -> None:
        try:
            lines, ok = _smoke_checks(app), True
        except Exception:  # noqa: BLE001  自检失败也要写报告并退出
            lines, ok = [traceback.format_exc()], False
        report.write_text(("OK" if ok else "FAIL") + "\n" + "\n".join(lines) + "\n", encoding="utf-8")
        app.exit(0 if ok else 1)

    QTimer.singleShot(0, check)


def main() -> int:
    """同步工作区，再从工作区导入并运行上位机；启动失败时记录日志并弹窗。"""
    if not getattr(sys, "frozen", False):
        sys.exit("launcher.py is for packaged builds only; run from source with: python tools/MazesTest/maze_app.py")
    import multiprocessing
    multiprocessing.freeze_support()

    workspace = None
    try:
        workspace = default_workspace()
        counts = sync_workspace(Path(sys._MEIPASS) / "project", workspace)
        redirect_output(workspace)
        if counts:
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} Workspace synced: {workspace} {dict(counts)}", file=sys.stderr)
        # PyInstaller 默认每次启动用临时 matplotlib 配置目录（每次重建字体缓存）；改为工作区内的固定目录。
        os.environ["MPLCONFIGDIR"] = str(workspace / ".cache" / "matplotlib")
        sys.path[:0] = [str(workspace / "tools" / "MazesTest"), str(workspace / "src")]
        report = os.environ.get(SMOKE_ENV)
        if report:
            install_smoke_test(Path(report))
        import maze_app
        return maze_app.main()
    except SystemExit:
        raise
    except BaseException:  # noqa: BLE001  窗口程序没有控制台，必须把错误留下来
        report_crash(workspace)
        return 1


if __name__ == "__main__":
    sys.exit(main())
