"""电脑鼠迷宫探索桌面应用（PySide6）。启动入口见 tools/MazesTest/maze_app.py。"""

# 上位机版本号的唯一来源：窗口标题、“关于”、--version 和打包脚本（packaging/）都读取这里。
# 发布新版本：改这里 → 提交 → 打标签 app-v<版本号> 并推送，GitHub Actions 自动打包并发布（见 tools/MazesTest/README.md）。
__version__ = "1.0.0"
APP_NAME = "Micromouse Maze Explorer"
REPO_URL = "https://github.com/miemiess/Micromouse-Maze-Exploration-Comparison"
