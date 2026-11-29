"""电脑鼠迷宫探索桌面应用（PySide6）的启动入口，也支持不打开窗口的批量导出。

打开应用：
    python tools/MazesTest/maze_app.py                                   # 打开 地图库中的第一张地图
    python tools/MazesTest/maze_app.py mazes/classic/external_uk2011f.json
    python tools/MazesTest/maze_app.py --version                         # 显示版本号

批量导出（不显示窗口，默认输出到 results/local/figures/，不提交）：
    python tools/MazesTest/maze_app.py --export "mazes/classic/*.json"                       # 每张地图一张 PNG
    python tools/MazesTest/maze_app.py --export "mazes/classic/*.json" --strategy flood_fill  # 运行到结束后的画面
    python tools/MazesTest/maze_app.py --export mazes/classic/external_uk2011f.json --strategy dfs --gif

批量生成地图到地图库 mazes/classic/（同名文件跳过；实验计划的生成地图集即由此产生）：
    python tools/MazesTest/maze_app.py --generate backtracker wilson prim kruskal --loops 0 10 30 --seeds 1 10
"""

import argparse
import glob
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPalette
from PySide6.QtWidgets import QApplication

from simulation import ROOT, Maze, Runner, discover_algorithms  # 先导入：把 src/ 加入路径

from app import APP_NAME, __version__
from core.rules import parse_rule  # noqa: E402

ICON = Path(__file__).resolve().parent / "app" / "icon.png"


def build_parser() -> argparse.ArgumentParser:
    """定义命令行参数。"""
    parser = argparse.ArgumentParser(
        description="电脑鼠迷宫探索桌面应用",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    parser.add_argument("--version", action="version", version=f"{APP_NAME} {__version__}")
    parser.add_argument("maze", nargs="?", help="启动时打开的迷宫 JSON")
    parser.add_argument("--rule", default="basic", metavar="SPEC",
                        help="规则，默认 basic；如 turn_cost、turn_cost:weight=2、motion_time")
    parser.add_argument("--export", nargs="+", metavar="MAZE",
                        help="批量导出这些迷宫的图片后退出（可用通配符）")
    parser.add_argument("-o", "--output", default=str(ROOT / "results" / "local" / "figures"),
                        help="导出目录，默认 results/local/figures")
    parser.add_argument("--strategy", help="导出时先用该算法运行到结束，画出最终状态")
    parser.add_argument("--seed", type=int, default=None, help="传给策略的随机种子")
    parser.add_argument("--gif", action="store_true", help="同时导出完整过程 GIF（需要 --strategy）")
    parser.add_argument("--size", type=int, default=900, help="PNG 宽度（像素）")
    parser.add_argument("--generate", nargs="+", metavar="ALGORITHM",
                        help="批量生成地图：生成算法（backtracker / wilson / prim / kruskal）")
    parser.add_argument("--loops", nargs="+", type=int, default=[0], help="环路比例（百分比），可多个")
    parser.add_argument("--seeds", nargs=2, type=int, default=[1, 10], metavar=("FIRST", "LAST"),
                        help="种子范围（含两端），默认 1 10")
    parser.add_argument("--maze-size", nargs=2, type=int, default=[16, 16], metavar=("W", "H"),
                        help="生成地图的宽和高，默认 16 16")
    return parser


def batch_generate(args) -> int:
    """按 生成算法 × 环路比例 × 种子 批量生成地图，存入地图库；打印写入与跳过的数量。"""
    from app.main_window import MAZE_DIR
    from maze_document import GENERATORS, MapLibrary, generate

    unknown = [g for g in args.generate if g not in GENERATORS]
    if unknown:
        sys.exit(f"unknown generator {unknown}; available: {', '.join(GENERATORS)}")
    library = MapLibrary(MAZE_DIR)
    width, height = args.maze_size
    written = skipped = 0
    for algorithm in args.generate:
        for loop in args.loops:
            for seed in range(args.seeds[0], args.seeds[1] + 1):
                doc = generate(width, height, seed=seed, loop_fraction=loop / 100, algorithm=algorithm)
                if library.save_generated(doc):
                    written += 1
                else:
                    skipped += 1
    print(f"generated {written}, skipped {skipped} existing -> {MAZE_DIR}")
    return 0


def expand_paths(patterns: list[str]) -> list[Path]:
    """展开通配符（Windows 终端不会自动展开 *.json）。

    Raises:
        SystemExit: 某个模式没有匹配到文件。
    """
    paths = []
    for pattern in patterns:
        matches = sorted(glob.glob(pattern)) if any(c in pattern for c in "*?[") else [pattern]
        if not matches:
            sys.exit(f"no file matches: {pattern}")
        paths.extend(Path(m) for m in matches)
    return paths


def batch_export(args) -> int:
    """按命令行参数批量导出图片，打印每个输出文件的路径，返回退出码。"""
    from app.export import export_gif, render_image, save_png, snapshot_title

    if args.gif and not args.strategy:
        sys.exit("--gif requires --strategy")
    info = None
    if args.strategy:
        strategies, _ = discover_algorithms()
        if args.strategy not in strategies:
            sys.exit(f"unknown strategy {args.strategy!r}; available: {', '.join(strategies)}")
        info = strategies[args.strategy]

    try:
        rule = parse_rule(args.rule)
    except ValueError as exc:
        sys.exit(str(exc))
    out = Path(args.output)
    for path in expand_paths(args.export):
        maze = Maze.from_json(path)
        if info is None:
            print(save_png(render_image(maze, size=args.size, title=maze.maze_id),
                           out / f"{maze.maze_id}.png"))
            continue
        snap = Runner(maze, info.create(), seed=args.seed, rule=rule).run()
        print(save_png(render_image(maze, snap, size=args.size,
                                    title=snapshot_title(maze, info.name, snap, rule), rule=rule),
                       out / f"{maze.maze_id}_{info.name}.png"))
        if args.gif:
            print(export_gif(maze, info.create, out / f"{maze.maze_id}_{info.name}.gif",
                             seed=args.seed, rule=rule))
    return 0


def apply_style(app: QApplication) -> None:
    """应用名称、版本、图标，以及固定的浅色 Fusion 风格（不随系统深色模式变化；报告截图也调用这里）。"""
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(__version__)
    if ICON.is_file():
        app.setWindowIcon(QIcon(str(ICON)))
    app.setStyle("Fusion")
    hints = app.styleHints()
    if hasattr(hints, "setColorScheme"):
        hints.setColorScheme(Qt.ColorScheme.Light)
    palette = app.style().standardPalette()
    colors = {
        QPalette.Window: "#f5f6f8", QPalette.WindowText: "#222831",
        QPalette.Base: "#ffffff", QPalette.AlternateBase: "#eef0f3",
        QPalette.Text: "#222831", QPalette.Button: "#f1f2f4",
        QPalette.ButtonText: "#222831", QPalette.Highlight: "#dce1e7",
        QPalette.HighlightedText: "#17212c", QPalette.PlaceholderText: "#626a74",
        QPalette.ToolTipBase: "#ffffff", QPalette.ToolTipText: "#222831",
    }
    for role, color in colors.items():
        palette.setColor(role, QColor(color))
    for role in (QPalette.Text, QPalette.ButtonText, QPalette.WindowText):
        palette.setColor(QPalette.Disabled, role, QColor("#757c85"))
    app.setPalette(palette)


def main(argv: list[str] | None = None) -> int:
    """命令行入口：有 --export 时批量导出，否则打开主窗口并进入事件循环。"""
    args = build_parser().parse_args(argv)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    if args.export:
        return batch_export(args)
    if args.generate:
        return batch_generate(args)

    from app.main_window import MainWindow
    apply_style(app)
    window = MainWindow(Path(args.maze) if args.maze else None)
    window.select_rule(args.rule)
    window.resize(1320, 860)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
