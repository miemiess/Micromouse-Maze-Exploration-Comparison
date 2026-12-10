# 可视化工具

桌面应用（PySide6），用于实时运行算法、多算法同屏对比、编辑地图，以及导出报告用的 PNG 和 GIF。应用不自己运行算法：发现、驱动和统计全部来自 `src/core/algorithm_api.py`（与批量实验共用），由它驱动 `src/core/environment.py` 的 `MazeEnvironment` 和 `src/` 中的真实算法，界面上的步数、转向、重复访问等统计就是环境实际记录的结果，与实验规则一致。

当前版本 **v1.1.0**（英文界面；窗口标题、“Help → About”和 `--version` 都会显示）。

## 免安装版本（不需要 Python）

到仓库的 [Releases](https://github.com/miemiess/Micromouse-Maze-Exploration-Comparison/releases) 页面下载最新的 `上位机 v…`：

| 系统 | 文件 | 运行 |
| --- | --- | --- |
| Windows 10 / 11（64 位） | `MicromouseMazeExplorer-v<版本>-windows-x64.zip` | 先完整解压，再双击 `MicromouseMazeExplorer.exe` |
| macOS 26 及以上（Apple 芯片） | `MicromouseMazeExplorer-v<版本>-macos-arm64.dmg` | 打开后把应用拖进“应用程序” |

> macOS 版**需要 macOS 26 及以上**：打包使用的 PySide6 6.12.0 按 macOS 26 编译，更早的系统无法打开。

- 程序没有代码签名。Windows 出现“Windows 已保护你的电脑”时点“更多信息 → 仍要运行”；macOS 提示“无法验证开发者”或“已损坏”时，在“系统设置 → 隐私与安全性”中点“仍要打开”，或执行 `xattr -dr com.apple.quarantine /Applications/MicromouseMazeExplorer.app`。
- **数据目录**：打包版把 `src/`、`tools/MazesTest/`、`mazes/` 以源码形式附带，首次启动时复制到数据目录（Windows `%LOCALAPPDATA%\MicromouseMazeExplorer`，macOS `~/Library/Application Support/MicromouseMazeExplorer`，环境变量 `MAZE_EXPLORER_HOME` 可改），然后从那里运行。地图库、导出图片、实验结果 `results/` 都写在这里，菜单“帮助 → 打开数据目录”可直接打开；功能与源码运行完全相同，在其中的 `src/ext/algorithms/` 放入新算法文件，重启后即出现。
- **升级**：新版本启动时只更新程序文件。自己的地图和实验结果不会被覆盖；改过的程序文件如果新版本也改了，会先备份为 `<文件名>.bak-<时间>` 再更新。
- 运行日志与启动错误记录在数据目录的 `logs/` 中。

## 准备

```
python -m venv .venv
.venv\Scripts\activate          # macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## 启动

```
python tools/MazesTest/maze_app.py                                  # 打开 mazes/classic/ 中的第一张地图
python tools/MazesTest/maze_app.py mazes/classic/external_uk2011f.json
```

**地图库**：上位机默认读取项目的地图目录 `mazes/classic/`（全部地图统一放在这里，共 394 张外部迷宫库地图与 120 张计划生成地图），实验也使用这里，来源说明见 [mazes/README.md](../../mazes/README.md)。工具栏左侧的下拉框列出其中所有地图。
- **导入地图**（Ctrl+O）：选择任意位置的 JSON 文件，先完整验证再复制进 `mazes/classic/`，保存为 `<地图 ID>.json`。
  - 拒绝导入的情况：不是 JSON，或缺字段、类型错误、坐标越界、墙两端不相邻、重复墙、没有目标。会弹窗说明原因。
  - 合法但有提醒的情况（如目标不可达）：询问后可以导入。
  - 地图库中已有同名地图时，会询问是否覆盖。
- **导出地图**（Ctrl+Shift+S）：把当前地图另存一份到任意位置，不改变当前打开的文件。
- **保存到地图库**（Ctrl+S）：保存为 `mazes/classic/<地图 ID>.json`。
  - 地图 ID 没改：原地保存。改了 ID：另存为新文件，原文件保留。
  - 从地图库外打开的文件：在地图库中另存一份，原文件不变。
  - **外部迷宫只读**：`external_*.json` 是整理好的外部迷宫库地图，永远不会被覆盖。修改后保存会自动另存为新地图，去掉前缀、加 `_edit` 后缀，重名时依次编号，例如 `external_uk2011f` → `uk2011f_edit`、`uk2011f_edit2`。`metadata.derived_from` 记录原地图，编辑页"来源"一栏显示 🔒 标记。自己的地图不要使用 `external_` 前缀。

**实时运行**可以调整速度、种子和动作预算。顶部规则面板按四个维度（代价模型、观测模型、撞墙处理、比赛流程）叠加规则层，参数可直接修改（见 [`Docs/ext/design.md`](../../Docs/ext/design.md) 第 3 节）。选择算法后点击「单步」或「运行」。
- 黑色墙是电脑鼠已观测到的墙，灰色是还没观测到的墙。勾选"迷雾模式"后只显示已观测的部分，未到过的格子会变暗，相当于电脑鼠自己的视角。
- 红色粗线是这一步刚发现的墙，紫色虚线是策略当前打算走的路线。Flood-Fill 被新发现的墙挡住时会改道，事件日志里记为"路线重新规划"。
- 格子数字：Flood-Fill 显示到目标的距离，DFS 显示首次访问的顺序。DFS 当前的分支（回溯栈）用紫色底色标出。
- "导出"区域：可以把当前画面存为 PNG，或按当前设置从头录制完整过程的 GIF。

**同屏对比**：勾选 2~4 个探索算法，在同一地图、同一种子下同步推进。下方表格对比统计，成功且步数最少的一行标绿。可以把所有画面拼成一张对比图导出。

**已知地图规划**：BFS 等一开始就拿到完整地图的算法单独成页（README 规定与探索算法分开比较），不会出现在前两页。运行时显示全部墙和整条规划路径，统计中多一项“扩展节点”。用法和导出功能与实时运行页相同。

**地图编辑**：
- 墙工具：点击格子边缘加墙或拆墙。起点 / 目标工具：点击格子设置。
- 可以新建空白地图，也可以按尺寸、**生成算法**、种子、环路比例随机生成，参数都会写入 `metadata`，方便复现。生成算法有四种：递归回溯（长走廊、分支少，有偏）、Wilson（均匀随机生成树，无偏）、随机 Prim（分支多、短死胡同多）、随机 Kruskal（短死胡同分布均匀）。只用一种生成器得到的实验结论可能有偏差（见 `Docs/Result.md` 发现 6）。
- **批量生成到地图库**：按当前参数、从当前种子开始连续生成多张（例如种子 1、数量 10 → 种子 1～10），存入地图库；同名文件跳过，不覆盖。
- "检查"区域显示地图是否有效、目标是否可达。目标不可达的地图仍可保存，用于无路测试。
- "保存到地图库"、"导出…"的规则同上。保存的文件就是项目 JSON 格式，可以直接用于实验。外部迷宫库地图受只读保护；自己的地图修改后会原地覆盖，正式实验前请在结果中记录所用地图文件和提交号。编辑后切到运行页或对比页，会自动用新地图重新开始。

**批量实验**：自选实验与正式实验计划共用这一页，顶部“实验来源”二选一。
- **自选实验**：勾选多张地图（筛选框，以及“外部迷宫库 / 生成迷宫 / 核心 3 张”快捷按钮）和多个算法，设置种子、重复次数、预算，点“运行并导出”。规则跟随顶部规则面板。结果写入 `results/local/batch-<时间>/`；停止时已完成的部分照常导出。
- **正式计划**：选择 `--plan basic`、`ext_turn`、`ext_noise`、`ext_two_phase` 等已注册的计划。地图、算法、种子、重复次数与规则全部由计划决定，表单只读显示；子实验列表显示每个子实验的规则、组合数和已有结果。点“运行计划”后按子实验依次运行，每个子实验完成即导出到 `results/<计划目录>/<子实验>/`（与命令行 `python src/run_experiments.py --plan <名称>` 完全相同），覆盖已有结果前会确认。正式计划使用计划自带的规则，切换顶部规则面板不影响它；**中途停止时未完成的子实验不会写入**，已完成的保留，因此正式结果目录里总是完整的结果。运行中关闭窗口会先确认。
- 两种来源都分批运行、界面保持响应，进度条显示全部子实验的总进度，状态栏显示当前子实验；每个子实验导出后在下方显示汇总表（`runs.csv`、`summary.csv`、`summary.md`、`metadata.json`、`figures/`）。上位机导出包含动作与碰撞统计，命令行自选实验可加 `--collision-stats` 使用相同字段。正式计划的规则见[基础实验](../../Docs/basic/experiment-plan.md)和[扩展实验](../../Docs/ext/experiment-plan.md)。

**新算法**：在 `src/ext/algorithms/` 中新建文件（基础层 `src/basic/algorithms/` 已冻结），按 `src/core/algorithm_api.py` 的接口写一个类（说明见 `src/README.md`“公共接口”一节），扩展算法在列表说明中带 `[EXT]` 标记，重启应用后会按类别自动出现在对应页面，不需要改动上位机。

## 命令行：批量生成地图

```
python tools/MazesTest/maze_app.py --generate backtracker wilson prim kruskal --loops 0 10 30 --seeds 1 10
```

按 生成算法 × 环路比例（百分比）× 种子范围 生成地图并存入地图库（紧凑 JSON，同名跳过）；`--maze-size W H` 指定尺寸（默认 16 16）。实验计划的 120 张生成地图就是这条命令生成的。

## 命令行批量导出

不打开窗口，默认输出到 `results/local/figures/`：

```
python tools/MazesTest/maze_app.py --export "mazes/classic/*.json"                       # 每张地图一张 PNG
python tools/MazesTest/maze_app.py --export "mazes/classic/*.json" --strategy flood_fill  # 运行到结束后的画面
python tools/MazesTest/maze_app.py --export mazes/classic/external_uk2011f.json --strategy dfs --gif
```

可选参数：`-o 目录`、`--seed`、`--size 宽度像素`。导出的图片和界面画法完全一致；图片标题使用英文，可以直接放进报告。

## 版本号与打包发布

版本号只在 `app/__init__.py` 的 `__version__` 中维护（语义化版本：修 bug 改第三位，新增功能改第二位）。

**发布新版本**（Windows 版必须在 Windows 上打包，因此交给 GitHub Actions）：

```bash
# 1. 修改 tools/MazesTest/app/__init__.py 中的 __version__（以及本文开头的“当前版本”），提交并推送
# 2. 打与版本号一致的标签并推送
git tag -a app-v1.0.1 -m "上位机 v1.0.1"
git push origin app-v1.0.1
```

推送标签后 `.github/workflows/release-app.yml` 在 Windows 与 macOS 上分别打包、启动自检（主窗口、全部算法跑一张图并导出图表、命令行导出 PNG），全部通过后创建 Release 并上传两个安装包。标签与 `__version__` 不一致时直接失败。也可以在 Actions 页面手动运行该工作流，只打包不发布，安装包在运行页的 Artifacts 中。

**本机打包**（只能打包当前平台）：

```bash
python -m venv .venv-build
# Windows：.venv-build\Scripts\activate    macOS：source .venv-build/bin/activate
python -m pip install -r tools/MazesTest/packaging/requirements-build.txt   # 国内可加 -i https://pypi.tuna.tsinghua.edu.cn/simple
python tools/MazesTest/packaging/build.py --smoke-test
```

产物在 `dist/`（Windows 为 `.zip`，macOS 为 `.dmg`），`build/` 与 `dist/` 不提交。正式发布以 GitHub Actions 的产物为准。macOS 版能运行的最低系统版本取决于打进包的二进制文件，`maze_app.spec` 会自动计算并写入 `Info.plist`：目前 PySide6 6.12.0 要求 macOS 26；用 Homebrew 的 Python 打包时，也不会低于本机的系统版本。

| 文件 | 职责 |
| --- | --- |
| `packaging/launcher.py` | 打包版入口：同步数据目录、记录日志与启动错误、`MAZE_EXPLORER_SMOKE_TEST` 自检 |
| `packaging/maze_app.spec` | PyInstaller 配置：收集依赖、附带源码与地图、生成文件清单、Windows 版本信息与 macOS Info.plist |
| `packaging/build.py` | 打包、压缩为 zip / dmg、冒烟测试、检查发布标签、生成 Release 说明 |
| `packaging/requirements-build.txt` | 固定版本的构建依赖 |
| `packaging/make_icon.py` | 生成图标 `app/icon.png` |

## 显示策略内部状态（可选）

策略可以额外实现 `debug_view()`，返回下面的字典（键都可以省略），应用会把它叠加显示：

```python
def debug_view(self) -> dict:
    return {
        "known_walls": [[[x1, y1], [x2, y2]], ...],  # 策略认为存在的墙
        "cell_text":   [[x, y, "12"], ...],          # 格子文字，如距离值
        "cell_color":  [[x, y, "#ffcc00"], ...],     # 格子底色
        "plan":        [[x, y], ...],                # 从下一格开始、打算走的路线
    }
```

- 该方法在每次 `choose_direction` 之后调用，不计入策略计算时间；不实现也能正常运行，只是不显示这些内容。
- 它目前是可视化工具的可选扩展，还不是 `src/README.md` 中的公共接口；需要成为正式约定时，先在 Issue 中讨论。
- 写法可以参考 `src/basic/algorithms/dfs.py` 和 `src/basic/algorithms/flood_fill.py`。

## 文件结构

| 文件 | 职责 |
| --- | --- |
| `simulation.py` | 与 `src/core/algorithm_api.py` 的连接层：转出算法发现、`Runner`、`Snapshot` 等，另提供画墙用的几何函数 |
| `maze_document.py` | 地图编辑模型与地图库（不依赖界面库）：改墙、设起点和目标、检查、随机生成、读写 JSON；`MapLibrary` 负责导入验证、存入地图库和外部迷宫只读保护 |
| `app/maze_view.py` | 迷宫画布：用 QPainter 绘制地图和运行状态，编辑模式下响应点击 |
| `app/tabs.py` | 三个功能页，以及共用的运行控制器、控制面板、显示选项 |
| `app/main_window.py` | 主窗口：地图下拉框、导入 / 导出 / 保存、菜单、未保存修改提示，并在功能页之间同步地图 |
| `app/export.py` | 把画布渲染为 PNG / GIF，以及对比图拼接 |
| `app/batch_tab.py` | 批量实验页：选择地图与算法、分批运行、导出结果（调用 `src/run_experiments.py`） |
| `maze_app.py` | 启动入口和命令行批量导出 |
| `app/__init__.py` | 版本号 `__version__`（唯一来源）、应用名称 |
| `packaging/` | 打包为免安装版本，见上文“版本号与打包发布” |

## 说明

- `simulation.maze_walls()` 是上位机中唯一读取 `Maze` 私有墙壁字段的地方，只在环境之外用于显示和统计，不会交给策略。以后 `Maze` 提供公开属性时，只需修改这一处。
- 导出 GIF 时会先完整运行一次统计步数，自动抽帧，使总帧数不超过 150。
