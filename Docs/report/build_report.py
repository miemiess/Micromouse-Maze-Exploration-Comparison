"""生成最终报告的图文版：在报告正文中插入实验统计图、算法路线图与上位机截图，输出 Markdown 与 PDF。

三个版本（EDITIONS）：
    zh：Docs/Result.md            → Docs/report/Result_with_figures.md / .pdf（文末另附实验结果表格截图）
    en：Docs/Final_report.md      → Docs/report/Final_report_with_figures.md / .pdf
    en_text：Docs/Final_report.md → Docs/Final_report.pdf（不插图，只把英文定稿排版为 PDF）

正文文字与原文相同（只把指向其他文档的相对链接改到本目录），图片与图注按各版本的 INSERTS 插入，图号按出现顺序自动编排。
原文改动后重新运行即可；插图位置由锚点文字决定，锚点文字被改掉时脚本会报错并指出是哪一处。

    python Docs/report/build_report.py figures         # 重新生成 figures/ 中的路线图、上位机截图与表格截图（约 1 分钟）
    python Docs/report/build_report.py                 # 生成全部版本的 Markdown 与 PDF
    python Docs/report/build_report.py --lang en       # 只生成英文版
    python Docs/report/build_report.py --no-pdf        # 只生成 Markdown

依赖：figures 需要 PySide6（requirements.txt）与 Chrome；PDF 需要 Chrome（也可用 Edge / Chromium，环境变量 CHROME
指定路径），并联网从 CDN 加载 markdown-it 渲染 Markdown。路线图在生成时与 results/ 中的正式运行记录逐项核对。
"""

import argparse
import csv
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent            # Docs/report
ROOT = HERE.parents[1]
SOURCE = ROOT / "Docs" / "Result.md"            # 中文版原文（英文版见 EDITIONS）
FIGURES = HERE / "figures"
WORK = ROOT / "build" / "report"                  # 中间文件（HTML），不提交
MAZES = ROOT / "mazes" / "classic"
REPO_URL = "https://github.com/miemiess/Micromouse-Maze-Exploration-Comparison"
MARKDOWN_IT = ["https://cdn.jsdelivr.net/npm/markdown-it@14.1.0/dist/markdown-it.min.js",
               "https://unpkg.com/markdown-it@14.1.0/dist/markdown-it.min.js"]


# ====================================================================== 插图位置

@dataclass
class Fig:
    """一张图。src 相对 Docs/report/；caption 为 Markdown，可用 {fig:key} 引用其他图。"""
    key: str
    src: str
    caption: str


@dataclass
class Insert:
    """在原文中插入的内容。

    Attributes:
        anchor: 原文中只出现一次的文字；None 表示文末。
        items: Fig 或 Markdown 段落（可用 {fig:key}、{count}、{source}、{date}）。
        before: True 时插在锚点所在行之前，否则插在锚点所在的段落 / 表格 / 列表之后。
        replace: (原文, 新文字)：在锚点所在行中替换，新文字可用 {fig:key}。
    """
    anchor: str | None
    items: list = field(default_factory=list)
    before: bool = False
    replace: tuple[str, str] | None = None


BASIC_FIGS = "../../results/basic/main/figures"
EXT_FIGS = "../../results/ext/analysis"

ZH_INSERTS = [
    Insert("> **文档状态**", [
        "> **图文版**　本文件由 `Docs/report/build_report.py` 从 `Docs/Result.md`（{source}）生成，{date}。"
        "正文与 Result.md 相同，另插入 {count} 张图：实验统计图来自 `results/`，算法路线图与上位机截图由上位机在无窗口模式下"
        "实际运行生成（与正式运行记录逐项核对），附录为实验输出的原始汇总表截图。"]),
    Insert("> **竞争比（本文称“步数 / 最短路”）**", [
        Fig("gui_fog", "figures/gui_run_fog.png",
            "在线问题的直观形式（上位机“Live Run”页，迷雾模式 Fog Mode）。Flood-Fill 在外部迷宫 allamerica2013 上走到第 40 步："
            "只显示电脑鼠已观测到的墙，未到过的格子变暗；格子数字是乐观地图上到目标的距离，紫色虚线是当前计划路线。"
            "红色粗线是这一步刚发现的墙：它挡住了原计划，算法随即按新的距离改道。")]),
    Insert("图表见 `results/basic/main/figures/`：", [
        Fig("ratio", f"{BASIC_FIGS}/ratio_by_group.png",
            "各地图组上探索算法的“步数 / 最短路”（成功运行的均值，对数坐标，虚线为最优 1）。external 为外部迷宫库，"
            "其余为 4 种生成器 × 3 档环路比例；没有柱子表示该组没有成功的运行。"),
        Fig("success", f"{BASIC_FIGS}/success_by_group.png",
            "各地图组的成功率（预算内到达目标）。沿墙法在有环路的地图上大多失败，随机游走受步数预算截断。"),
        Fig("compute", f"{BASIC_FIGS}/compute_time.png",
            "每次运行的算法计算时间中位数（全部地图，对数坐标）。Flood-Fill 每步全量重算距离，明显慢于只在被挡住时重规划的重复 A*。")],
        replace=("图表见 `results/basic/main/figures/`：", "图表见{fig:ratio}～{fig:compute}，文件在 `results/basic/main/figures/`：")),
    Insert("**发现 1：迷宫结构决定算法的优劣", [
        Fig("routes", "figures/routes_allamerica2013.png",
            "同一张外部迷宫（allamerica2013，最短路 50 步）上 6 种算法的实际路线（蓝线为走过的路线；黑墙为已观测，灰墙为未观测）。"
            "沿墙法绕着外圈走了 93 步后判定陷入循环；DFS 按固定方向遍历，走了 418 步；贪心 DFS 176 步；乐观规划的 Flood-Fill "
            "与重复 A* 分别为 90 和 70 步；最后一幅为已知地图上的 BFS 最短路。")]),
    Insert("移动的细节也是同样的排序", [
        Fig("repeat", f"{BASIC_FIGS}/repeat_visits_by_group.png",
            "各地图组上探索算法每局的平均重复访问次数（成功运行，symlog 坐标：0～1 线性、其上对数）。"
            "没有柱子表示该组没有成功的运行，或均值为 0（递归回溯无环图上的乐观规划恰好走最短路）。"),
        Fig("turns", f"{BASIC_FIGS}/turns_by_group.png",
            "各地图组上探索算法每局的平均 90° 转向次数（成功运行，symlog 坐标）。DFS 按固定方向遍历，转向最多。")]),
    Insert("这些数字依赖 Python 版本和对象开销", [
        Fig("memory", "../../results/basic/memory/figures/peak_memory.png",
            "补充测量：每局峰值 Python 内存的中位数（全部 514 张地图，tracemalloc，含环境记录的轨迹）。"
            "所有算法都在 0.7 MiB 以内，排序主要反映步数多少。")]),
    Insert("**发现 5：启发式的效果取决于地图结构。**", [
        Fig("expanded", f"{BASIC_FIGS}/expanded_nodes.png",
            "已知地图参照算法的平均扩展节点数（两者找到的最短路长度相同）。外部迷宫库上 A* 只比 BFS 少扩展约 10%，"
            "环路越多的生成图上节省越大。")]),
    Insert("递归回溯生成的迷宫走廊长、死胡同少", [
        Fig("generators", "figures/routes_generators.png",
            "四种生成器的无环迷宫（种子 1）上 Flood-Fill 的路线。递归回溯迷宫走廊长、分支少，Flood-Fill 恰好走最短路（123 步）；"
            "同样无环的 Wilson 迷宫最短路只有 14 步，Flood-Fill 却被乐观假设引进死胡同，走了 208 步（14.9 倍）；"
            "随机 Prim 与随机 Kruskal 分别为 2.9 倍与 1.1 倍。")]),
    Insert("λ 曲线见 `results/ext/analysis/lambda_curve.png`。", [
        Fig("lambda", f"{EXT_FIGS}/lambda_curve.png",
            "X1：各算法的平均“规则代价 / 已知地图规则最优”随转弯代价 λ 的变化（测试集 435 张）。"
            "乐观重规划类算法（重复 A*、加权朝向 A*、Flood-Fill、D* Lite 等）挤在最下方，DFS、沿墙法与前沿探索始终最差。")],
        replace=("λ 曲线见 `results/ext/analysis/lambda_curve.png`", "λ 曲线见{fig:lambda}")),
    Insert("噪声曲线见 `results/ext/analysis/noise_curve.png`。", [
        Fig("noise", f"{EXT_FIGS}/noise_curve.png",
            "X2：步数比（左）与每局撞墙次数（右）随传感器噪声档位的变化。置信度融合（belief_astar）与只信最近读数"
            "（belief_astar_naive）几乎重合，噪声档位本身的影响大得多。")],
        replace=("噪声曲线见 `results/ext/analysis/noise_curve.png`", "噪声曲线见{fig:noise}")),
    Insert("ε 曲线见 `results/ext/analysis/epsilon_curve.png`。", [
        Fig("epsilon", f"{EXT_FIGS}/epsilon_curve.png",
            "X3：有界提前停止的平均成绩随 ε 的变化（越低越好；上方为 λ = 2 转弯代价，下方为步数代价）。"
            "虚线为到达即停的重复 A*；探索折算 1/30 时 ε = 0 最好。")],
        replace=("ε 曲线见 `results/ext/analysis/epsilon_curve.png`", "ε 曲线见{fig:epsilon}")),
    Insert("**发现 7：在未知地图上，按规则代价规划没有带来可测的好处。**", [
        Fig("turn", "figures/routes_turn_cost.png",
            "转弯代价 λ = 2 下的一个示例（外部迷宫 m93i，已知地图上的规则最优代价为 89）：重复 A* 与朝向 A* 都走了 87 步，"
            "转弯分别为 63 次和 53 次，规则代价 213 对 193；圆环标出转弯点，双环为掉头。朝向 A* 在起点附近选了更直的路线。"
            "这是挑选出的示例，用来说明朝向 A* 的作用方式；"
            "在全部 435 张测试图上两者逐图胜负接近，没有显著差异。")]),
    Insert("**发现 14：单一结构特征解释不了乐观算法的表现", [
        Fig("adversarial", "figures/routes_adversarial.png",
            "针对重复 A* 用模拟退火生成的对抗迷宫（最短路 14 步）。重复 A* 走了 346 步（24.7 倍），"
            "同样采用乐观假设的 Flood-Fill 恰好走最短路：陷阱利用的是重复 A* 在同代价路线之间的选路顺序。")]),
    Insert("| 完整版 | 2.397（2.160）", [
        Fig("ablation", f"{BASIC_FIGS}/ablation_prior_astar.png",
            "先验增强重复 A* 的消融：各地图组的“步数 / 最短路”均值（基线为重复 A*，虚线为最优 1）。"
            "未知边惩罚在随机 Prim 无环图等生成图上有效，在外部迷宫库（external）上变差。")]),
    Insert("- **未知边惩罚是“用典型情况换最坏情况”。**", [
        Fig("sunkai", "figures/routes_sunkai.png",
            "未知边惩罚降低最坏情况的例子：外部迷宫 sunkai 的最短路只有 14 步，重复 A* 被乐观假设反复误导，走了 394 步"
            "（28.1 倍）；先验增强重复 A* 偏向已确认的通路，只走了 98 步（7.0 倍）。")]),
    Insert("## 7. 小组成员与分工贡献", before=True, items=[
        "### 上位机界面（Python 概念验证）",
        "上位机（`tools/MazesTest/`，PySide6）与批量实验共用同一套环境、算法接口和统计代码，界面上的数字就是实验记录的数字。"
        "下面的截图由 `python Docs/report/build_report.py figures` 在无窗口模式下实际运行生成；免安装版本见仓库的 Releases。",
        Fig("gui_compare", "figures/gui_compare.png",
            "“Compare”页（同屏对比）：4 种探索算法在同一张迷宫（allamerica2013）上同步运行，下方表格对比步数、转向、重复访问与计算时间，"
            "成功且步数最少的一行标绿。"),
        Fig("gui_rule", "figures/gui_rule_turn.png",
            "扩展规则：顶部规则面板（Active Rules）叠加转弯代价（Turn Cost，λ = 2）后，“Live Run”页显示规则公式、规则代价与已知地图上的规则最优代价，"
            "画布用圆环标出转弯点（朝向 A*，外部迷宫 m93i）。"),
        Fig("gui_batch", "figures/gui_batch.png",
            "“Batch Experiments”页（批量实验）：勾选 3 张核心迷宫与 6 个算法运行后自动导出 runs.csv、summary.csv、metadata.json 与图表，"
            "并显示汇总表；选择“Formal Plan”（正式计划）时运行与命令行 `--plan` 完全相同的正式实验。"),
        Fig("gui_editor", "figures/gui_editor.png",
            "“Map Editor”页（地图编辑）：按尺寸、生成算法（此处为 Wilson）、种子与环路比例随机生成地图，参数写入地图文件的 metadata，"
            "基础实验的 120 张生成迷宫即由此产生。")]),
    Insert(None, [
        "## 附录　实验结果截图",
        "以下是实验脚本输出的原始汇总文件截图，正文表 1～8 中的数字均取自这些文件（完整文件见 `results/`）。",
        Fig("table_basic", "figures/table_basic_summary.png",
            "基础实验 1 的原始汇总（`results/basic/main/summary.md` 中全部 514 张地图的 ALL 组），对应表 1、表 2 与表 3。"),
        Fig("table_x1", "figures/table_ext_x1.png",
            "X1 的配对检验输出（`results/ext/analysis/report.md` 的 Q1、Q3），对应表 5。"),
        Fig("table_x2", "figures/table_ext_x2.png",
            "X2 的配对检验与均值（`results/ext/analysis/report.md` 的 Q5、Q6），对应表 6。"),
        Fig("table_x3", "figures/table_ext_x3.png",
            "X3 的均值与误差界核对（`results/ext/analysis/report.md`），对应表 7。")]),
]


EN_INSERTS = [
    Insert("> **Document Status**", [
        "> **Illustrated edition** — Generated by `Docs/report/build_report.py` from `Docs/Final_report.md` ({source}), "
        "{date}. The text is identical to Final_report.md, with {count} figures added: experiment charts come from "
        "`results/`; route maps and GUI screenshots were produced by actually running the GUI in headless mode "
        "(route maps are cross-checked against the formal run records)."]),
    Insert("> **Competitive Ratio (referred to as", [
        Fig("gui_fog", "figures/gui_run_fog.png",
            "The online problem at a glance (GUI \"Live Run\" tab, Fog Mode). Flood-Fill at step 40 on the external maze "
            "allamerica2013: only walls the mouse has observed are shown and unvisited cells are dimmed; cell numbers are "
            "distances to the goal on the optimistic map, and the dashed purple line is the current plan. The thick red "
            "line is a wall discovered at this step: it blocks the plan, and the algorithm reroutes by the new distances.")]),
    Insert("Charts are archived in `results/basic/main/figures/`:", [
        Fig("ratio", f"{BASIC_FIGS}/ratio_by_group.png",
            "Steps / shortest path of the exploration algorithms per maze group (mean over successful runs, log scale; "
            "dashed line = optimal 1). \"external\" is the external maze library; the rest are 4 generators × 3 loop "
            "ratios. A missing bar means the group has no successful run."),
        Fig("success", f"{BASIC_FIGS}/success_by_group.png",
            "Success rate per maze group (goal reached within budget). Wall followers mostly fail on mazes with loops; "
            "Random Walk is cut off by the step budget."),
        Fig("compute", f"{BASIC_FIGS}/compute_time.png",
            "Median algorithm compute time per run (all mazes, log scale). Flood-Fill recomputes all distances every "
            "step and is clearly slower than Repeated A*, which replans only when its path is blocked.")],
        replace=("Charts are archived in `results/basic/main/figures/`:",
                 "Charts are shown in {fig:ratio}–{fig:compute} and archived in `results/basic/main/figures/`:")),
    Insert("**Finding 1 — Maze topology governs", [
        Fig("routes", "figures/routes_allamerica2013_en.png",
            "Actual routes of 6 algorithms on the same external maze (allamerica2013, shortest path 50 steps; blue = "
            "route taken; black walls observed, gray walls unobserved). The wall follower circles the outer ring and "
            "detects a loop after 93 steps; DFS traverses in a fixed direction order and takes 418 steps; Greedy DFS "
            "176; the optimistic planners Flood-Fill and Repeated A* take 90 and 70; the last panel is the BFS "
            "shortest path on the known map.")]),
    Insert("Movement details follow the same ordering", [
        Fig("repeat", f"{BASIC_FIGS}/repeat_visits_by_group.png",
            "Mean repeat visits per run of the exploration algorithms per maze group (successful runs; symlog scale: "
            "linear on 0–1, logarithmic above). A missing bar means no successful run or a mean of 0 (optimistic "
            "planners walk exactly the shortest path on loop-free recursive-backtracker mazes)."),
        Fig("turns", f"{BASIC_FIGS}/turns_by_group.png",
            "Mean 90° turns per run per maze group (successful runs, symlog scale). DFS, traversing in a fixed "
            "direction order, turns the most.")]),
    Insert("`tracemalloc` records the peak of all Python objects", [
        Fig("memory", "../../results/basic/memory/figures/peak_memory.png",
            "Supplemental measurement: median peak Python memory per run (all 514 mazes, tracemalloc, including the "
            "trajectory recorded by the environment). Every algorithm stays below 0.7 MiB; the ordering mainly "
            "reflects step counts.")]),
    Insert("**Finding 5 — Heuristic savings depend on maze structure.**", [
        Fig("expanded", f"{BASIC_FIGS}/expanded_nodes.png",
            "Mean expanded nodes of the known-map reference algorithms (both find shortest paths of equal length). On "
            "the external library A* expands only ~10% fewer nodes than BFS; the savings grow with the loop ratio of "
            "the synthetic mazes.")]),
    Insert("Recursive Backtracker produces long corridors", [
        Fig("generators", "figures/routes_generators_en.png",
            "Flood-Fill routes on the loop-free mazes of the four generators (seed 1). The recursive-backtracker maze "
            "has long corridors and few branches, and Flood-Fill walks exactly the shortest path (123 steps); the "
            "equally loop-free Wilson maze has a shortest path of only 14 steps, yet the optimistic assumption leads "
            "Flood-Fill into dead ends for 208 steps (14.9×); Randomized Prim and Randomized Kruskal give 2.9× and "
            "1.1×.")]),
    Insert("D* Lite and Repeated A* follow identical trajectories on 338/435", [
        Fig("lambda", f"{EXT_FIGS}/lambda_curve.png",
            "X1: mean rule cost / known-map rule optimal versus turn cost λ (435 test maps). The optimistic "
            "replanners (Repeated A*, Weighted Turn-Aware A*, Flood-Fill, D* Lite, ...) cluster at the bottom; DFS, the "
            "wall follower and Frontier are always worst.")],
        replace=("See `results/ext/analysis/lambda_curve.png`.",
                 "See {fig:lambda} (`results/ext/analysis/lambda_curve.png`).")),
    Insert("At the low-accuracy level, fusion takes significantly more steps", [
        Fig("noise", f"{EXT_FIGS}/noise_curve.png",
            "X2: step ratio (left) and collisions per run (right) versus sensor noise level. Belief fusion "
            "(belief_astar) and the naive latest-reading variant (belief_astar_naive) nearly coincide; the noise level "
            "itself matters far more.")]),
    Insert("- **By map source**: Under unit step cost", [
        Fig("epsilon", f"{EXT_FIGS}/epsilon_curve.png",
            "X3: mean score of bounded early stopping versus ε (lower is better; top: λ = 2 turn cost, bottom: step "
            "cost). The dashed line is Repeated A* stopping on arrival; with the exploration divisor 1/30, ε = 0 is "
            "best.")]),
    Insert("**Finding 7 — Rule-cost planning yields no measurable benefit", [
        Fig("turn", "figures/routes_turn_cost_en.png",
            "An example under turn cost λ = 2 (external maze m93i, known-map rule optimal 89): Repeated A* and "
            "Turn-Aware A* both take 87 steps with 63 and 53 turns, rule cost 213 vs. 193; rings mark turns and double "
            "rings U-turns. Turn-Aware A* picks a straighter route near the start. This example was selected to show "
            "how Turn-Aware A* works; over all 435 test maps the per-map wins and losses are close, with no "
            "significant difference.")]),
    Insert("**Finding 14 — Simple structural features", [
        Fig("adversarial", "figures/routes_adversarial_en.png",
            "Adversarial maze generated against Repeated A* by simulated annealing (shortest path 14 steps). Repeated "
            "A* takes 346 steps (24.7×), while Flood-Fill, also optimistic, walks exactly the shortest path: the trap "
            "exploits Repeated A*'s tie-breaking order among equal-cost routes.")]),
    Insert("| Full version | 2.397 (2.160)", [
        Fig("ablation", f"{BASIC_FIGS}/ablation_prior_astar.png",
            "Ablation of Prior-Enhanced Repeated A*: mean steps / shortest path per maze group (baseline Repeated A*, "
            "dashed line = optimal 1). The unknown-edge penalty helps on synthetic mazes such as loop-free Randomized "
            "Prim and hurts on the external library.")]),
    Insert("- **Unknown-edge penalties trade typical performance", [
        Fig("sunkai", "figures/routes_sunkai_en.png",
            "An unknown-edge penalty cutting the worst case: the external maze sunkai has a shortest path of only 14 "
            "steps; Repeated A*, repeatedly misled by the optimistic assumption, takes 394 steps (28.1×), while "
            "Prior-Enhanced Repeated A* prefers confirmed passages and takes 98 (7.0×).")]),
    Insert("## 7. Group Members and Contributions", before=True, items=[
        "### GUI (Python Proof of Concept)",
        "The GUI (`tools/MazesTest/`, PySide6) shares the environment, algorithm interface and statistics code with "
        "the batch experiments, so the numbers on screen are the numbers in the experiment records. The screenshots "
        "below were produced by `python Docs/report/build_report.py figures` running the GUI in headless mode; "
        "standalone builds are available on the repository's Releases page.",
        Fig("gui_compare", "figures/gui_compare.png",
            "\"Compare\" tab: 4 exploration algorithms run in lockstep on the same maze (allamerica2013); the table "
            "below compares steps, turns, repeat visits and compute time, and the successful row with the fewest steps "
            "is highlighted in green."),
        Fig("gui_rule", "figures/gui_rule_turn.png",
            "Extended rules: after adding Turn Cost (λ = 2) in the Active Rules panel at the top, the \"Live Run\" tab shows the "
            "rule formula, the rule cost and the known-map rule optimum, and the canvas marks turns with rings "
            "(Turn-Aware A*, external maze m93i)."),
        Fig("gui_batch", "figures/gui_batch.png",
            "\"Batch Experiments\" tab: after running 3 core mazes × 6 algorithms it exports runs.csv, summary.csv, "
            "metadata.json and charts and shows the summary table; choosing a \"Formal Plan\" runs exactly the same "
            "formal experiment as the command-line `--plan`."),
        Fig("gui_editor", "figures/gui_editor.png",
            "\"Map Editor\" tab: generates a random maze by size, generator (here Wilson), seed and loop ratio and "
            "writes the parameters into the map file's metadata; the 120 synthetic mazes of the basic experiment were "
            "produced this way.")]),
]


@dataclass
class Edition:
    """图文版的一个语言版本。texts 为生成说明与报错用的文字。"""
    lang: str              # HTML 的 lang 属性
    source: Path           # 原文
    output: Path | None    # 图文版 Markdown；None 表示只生成 PDF
    pdf: Path
    title: str             # PDF 页眉
    label: str             # 图号前缀
    inserts: list
    font: str
    texts: dict[str, str]


FONT = '"PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", "Source Han Sans SC", sans-serif'
EN_FONT = '"Helvetica Neue", "Segoe UI", Arial, ' + FONT

EN_TEXTS = {"commit": "commit `{}`", "dirty": ", with uncommitted changes", "unknown": "version unknown",
            "date": "generated on {}",
            "error": "Rendering failed: cannot load markdown-it from the CDN; check the network."}

EDITIONS = {
    "zh": Edition("zh-CN", SOURCE, HERE / "Result_with_figures.md", HERE / "Result_with_figures.pdf",
                  "未知迷宫中电脑鼠探索算法的比较与分析 · 图文版", "图", ZH_INSERTS, FONT,
                  {"commit": "提交 `{}`", "dirty": "，含未提交的改动", "unknown": "版本未知", "date": "生成于 {}",
                   "error": "渲染失败：无法从 CDN 加载 markdown-it，请检查网络。"}),
    "en": Edition("en", ROOT / "Docs" / "Final_report.md", HERE / "Final_report_with_figures.md",
                  HERE / "Final_report_with_figures.pdf",
                  "Micromouse Exploration Algorithms in Unknown Mazes · Illustrated Edition", "Figure", EN_INSERTS,
                  EN_FONT,
                  EN_TEXTS),
    "en_text": Edition("en", ROOT / "Docs" / "Final_report.md", None, ROOT / "Docs" / "Final_report.pdf",
                       "Micromouse Exploration Algorithms in Unknown Mazes", "Figure", [], EN_FONT, EN_TEXTS),
}


# ====================================================================== 组装 Markdown

LINK = re.compile(r"\]\((?!https?:|#|mailto:|/)([^)\s]+)\)")
CODE = re.compile(r"```.*?```|`[^`\n]*`", re.S)
LETTER_STAR = re.compile(r"(?<![A-Za-z0-9*\\])([A-Z])\*(?!\*)")   # A*、D*、L* 中的星号


def escape_letter_stars(text: str) -> str:
    """把正文中“单个大写字母 + 星号”（A*、D* Lite）的星号转义（代码除外）。

    否则 Markdown 会把它当作强调标记，例如“**发现 3　重复 A* 在……**”渲染成斜体并多出星号；转义后显示不变。
    """
    parts, last = [], 0
    for match in CODE.finditer(text):
        parts += [LETTER_STAR.sub(r"\1\\*", text[last:match.start()]), match.group(0)]
        last = match.end()
    return "".join(parts) + LETTER_STAR.sub(r"\1\\*", text[last:])


def block_end(lines: list[str], index: int) -> int:
    """锚点所在块（段落、表格、列表、引用）之后第一个空行的下标；没有空行时为末尾。"""
    end = index
    while end < len(lines) and lines[end].strip():
        end += 1
    return end


def source_note(edition: Edition) -> str:
    """原文的来源说明：最近一次提交号；有未提交改动时注明。"""
    def git(*args):
        try:
            return subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True, timeout=10).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            return ""
    path = edition.source.relative_to(ROOT).as_posix()
    commit = git("log", "-1", "--format=%h", "--", path)
    dirty = git("status", "--porcelain", "--", path)
    if not commit:
        return edition.texts["unknown"]
    return edition.texts["commit"].format(commit) + (edition.texts["dirty"] if dirty else "")


def assemble(text: str, link_base: str, edition: Edition | None = None) -> tuple[str, list[Fig]]:
    """把 edition.inserts 插入原文，返回（图文版 Markdown，按出现顺序排列的图）。

    Args:
        text: 原文（edition.source）的内容。
        link_base: 原文中相对链接（相对 Docs/）的新前缀，如 "../" 或 GitHub 地址。
        edition: 版本，默认中文版。

    Raises:
        SystemExit: 某个锚点没有出现或出现多次。
    """
    lines = LINK.sub(lambda m: f"]({link_base}{m.group(1)})", text).splitlines()
    placements = []
    edition = edition or EDITIONS["zh"]
    name = edition.source.name
    for order, insert in enumerate(edition.inserts):
        if insert.anchor is None:
            placements.append((len(lines), order, insert, None))
            continue
        hits = [i for i, line in enumerate(lines) if insert.anchor in line]
        if len(hits) != 1:
            sys.exit(f"锚点在 {name} 中出现 {len(hits)} 次（应为 1 次），请更新 build_report.py 的 INSERTS：{insert.anchor!r}")
        position = hits[0] if insert.before else block_end(lines, hits[0])
        placements.append((position, order, insert, hits[0]))
    placements.sort(key=lambda p: (p[0], p[1]))

    figures = [item for *_, insert, _ in placements for item in insert.items if isinstance(item, Fig)]
    numbers = {fig.key: n for n, fig in enumerate(figures, 1)}
    values = {"count": str(len(figures)), "source": source_note(edition),
              "date": edition.texts["date"].format(date.today().isoformat())}
    label = edition.label
    gap = "　" if label == "图" else " "

    def fill(s: str) -> str:
        s = re.sub(r"\{fig:(\w+)\}", lambda m: f"{label} {numbers[m.group(1)]}", s)
        return re.sub(r"\{(count|source|date)\}", lambda m: values[m.group(1)], s)

    for position, _order, insert, anchor_index in sorted(placements, key=lambda p: (p[0], p[1]), reverse=True):
        block = [""]
        for item in insert.items:
            if isinstance(item, Fig):
                n = numbers[item.key]
                block += [f"![{label} {n}]({item.src})", "", f"**{label} {n}**{gap}{fill(item.caption)}", ""]
            else:
                block += [fill(item), ""]
        lines[position:position] = block
        if insert.replace:
            old, new = insert.replace
            if old not in lines[anchor_index]:
                sys.exit(f"要替换的文字不在锚点所在行：{old!r}")
            lines[anchor_index] = lines[anchor_index].replace(old, fill(new))
    return escape_letter_stars(re.sub(r"\n{3,}", "\n\n", "\n".join(lines))).strip() + "\n", figures


# ====================================================================== HTML 与 Chrome

CSS = """
@page { size: A4; margin: 20mm 18mm 18mm;
  @top-right { content: "%(title)s"; font: 8pt %(font)s; color: #9aa1a9; }
  @bottom-center { content: counter(page) " / " counter(pages); font: 8.5pt %(font)s; color: #7a828c; } }
@page :first { @top-right { content: none; } }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: %(font)s; font-size: 10.2pt; line-height: 1.72; color: #1f2328; margin: 0; }
main { max-width: 174mm; margin: 0 auto; }
h1 { font-size: 20pt; line-height: 1.35; margin: 0 0 6mm; }
h2 { font-size: 15pt; margin: 0 0 4mm; padding-bottom: 1.5mm; border-bottom: 1.5px solid #d0d7de; break-before: page; }
h2.no-break { break-before: auto; margin-top: 8mm; }
h3 { font-size: 12pt; margin: 6mm 0 2.5mm; }
h2, h3 { break-after: avoid; }
p { margin: 0 0 2.6mm; text-align: justify; }
a { color: #0b5cad; text-decoration: none; }
hr { display: none; }
blockquote { margin: 0 0 3mm; padding: 2mm 4mm; border-left: 3px solid #c6ccd3; background: #f6f8fa; color: #39414a; }
blockquote p { margin: 0 0 1mm; }
code { font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 0.86em; background: #eff1f3;
  padding: 0.1em 0.35em; border-radius: 3px; word-break: break-all; }   /* 长路径可断行，避免两端对齐时字距被拉大 */
pre { background: #f6f8fa; padding: 3mm 4mm; border-radius: 4px; font-size: 7.8pt; line-height: 1.5;
  white-space: pre-wrap; word-break: break-all; break-inside: avoid; }
pre code { background: none; padding: 0; font-size: inherit; }
ul, ol { margin: 0 0 2.6mm; padding-left: 6mm; }
li { margin: 0.6mm 0; }
table { border-collapse: collapse; width: 100%%; margin: 2mm 0 4mm; font-size: 8.4pt; line-height: 1.45; }
th, td { border: 1px solid #d0d7de; padding: 1.2mm 1.8mm; vertical-align: top; }
th { background: #f0f2f5; font-weight: 600; }
tr { break-inside: avoid; }
figure { margin: 3mm 0 5mm; text-align: center; break-inside: avoid; }
figure img { max-width: 100%%; max-height: 150mm; }
figcaption { font-size: 8.8pt; line-height: 1.55; color: #444c56; text-align: justify; margin-top: 2mm; }
figcaption strong { color: #1f2328; }
.screenshot-head { font: 13px "SF Mono", Menlo, Consolas, monospace; color: #57606a; background: #f6f8fa;
  border: 1px solid #d0d7de; border-bottom: none; padding: 8px 14px; border-radius: 6px 6px 0 0; }
.screenshot-body { border: 1px solid #d0d7de; padding: 14px 18px 6px; border-radius: 0 0 6px 6px; }
.screenshot-body h3 { font-size: 15px; margin: 6px 0 8px; }
.screenshot-body table { font-size: 13px; }
#error { color: #b42318; font-size: 14pt; }
"""

SCRIPT = """
const md = window.markdownit({html: true, linkify: false});
const doc = document.getElementById('doc');
doc.innerHTML = md.render(JSON.parse(document.getElementById('source').textContent));
for (const p of [...doc.querySelectorAll('p')]) {          // 单独成段的图片 + 紧随的“图 N”段落 → figure
  if (p.childElementCount === 1 && p.firstElementChild.tagName === 'IMG' && !p.textContent.trim()) {
    const figure = document.createElement('figure');
    figure.append(p.firstElementChild);
    const next = p.nextElementSibling;
    if (next && next.tagName === 'P' && /^(图|Figure)\\s*\\d+/.test(next.textContent)) {
      const caption = document.createElement('figcaption');
      caption.innerHTML = next.innerHTML;
      figure.append(caption);
      next.remove();
    }
    p.replaceWith(figure);
  }
}
const widths = JSON.parse(document.getElementById('widths').textContent);
for (const img of doc.querySelectorAll('figure img')) {      // 原图较窄（如方形统计图）时按比例缩小显示
  const width = widths[img.getAttribute('src')];
  if (width) img.style.width = width + '%';
}
const first = doc.querySelector('h2');
if (first) first.classList.add('no-break');                 // 摘要紧跟标题，其余各章另起一页
document.body.dataset.ready = 'yes';
"""


def image_widths(figures: list[Fig]) -> dict[str, int]:
    """每张图在 PDF 中的显示宽度（版心宽度的百分比）：原图宽 1600 像素及以上占满版心，更窄的按比例缩小。"""
    widths = {}
    for fig in figures:
        with (HERE / fig.src).open("rb") as f:
            head = f.read(24)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            widths[fig.src] = min(100, round(int.from_bytes(head[16:20], "big") / 16))
    return widths


def html_page(markdown: str, *, base: Path, title: str, header: str | None = None, width: str | None = None,
              widths: dict[str, int] | None = None, edition: Edition | None = None) -> str:
    """把 Markdown 包装成用 markdown-it 渲染的 HTML 页面。header 不为空时渲染为“文件截图”样式。"""
    edition = edition or EDITIONS["zh"]
    loaders = f'<script src="{MARKDOWN_IT[0]}"></script>\n' + "".join(
        f"<script>window.markdownit || document.write('<script src=\"{url}\"><\\/script>')</script>\n"
        for url in MARKDOWN_IT[1:])
    source = json.dumps(markdown, ensure_ascii=False).replace("</", "<\\/")
    width_data = json.dumps(widths or {}, ensure_ascii=False)
    if header is None:
        body = f'<main id="doc"><p id="error">{edition.texts["error"]}</p></main>'
        extra = ""
    else:
        body = (f'<div style="padding:24px;width:{width}"><div class="screenshot-head">{html.escape(header)}</div>'
                f'<div class="screenshot-body" id="doc"><p id="error">渲染失败</p></div></div>')
        extra = "h2, h3 { break-before: auto !important; } body { font-size: 15px; }"
    css = CSS % {"title": edition.title, "font": edition.font}
    return (f'<!doctype html>\n<html lang="{edition.lang}"><head><meta charset="utf-8">\n'
            f'<base href="{base.as_uri()}/">\n<title>{html.escape(title)}</title>\n'
            f"<style>{css}{extra}</style>\n{loaders}</head>\n<body>{body}\n"
            f'<script id="source" type="application/json">{source}</script>\n'
            f'<script id="widths" type="application/json">{width_data}</script>\n<script>{SCRIPT}</script>\n'
            f"</body></html>\n")


def chrome_path() -> str:
    """Chrome / Edge / Chromium 的可执行文件；找不到时退出并说明。"""
    candidates = [os.environ.get("CHROME", ""),
                  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                  r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                  r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                  r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                  *(shutil.which(n) or "" for n in ("google-chrome", "chromium", "chromium-browser", "msedge"))]
    for path in candidates:
        if path and Path(path).is_file():
            return path
    sys.exit("找不到 Chrome / Edge / Chromium；请安装，或用环境变量 CHROME 指定可执行文件路径")


def run_chrome(page: Path, *args: str) -> str:
    """无界面运行 Chrome 打开 page（独立的临时用户目录，不影响正在使用的浏览器），返回标准输出。"""
    with tempfile.TemporaryDirectory() as profile:
        result = subprocess.run(
            [chrome_path(), "--headless", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
             "--hide-scrollbars", f"--user-data-dir={profile}", "--virtual-time-budget=30000", *args, page.as_uri()],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    if result.returncode != 0:
        sys.exit(f"Chrome 运行失败（{result.returncode}）：{result.stderr[-2000:]}")
    return result.stdout


def build_pdf(markdown: str, figures: list[Fig], edition: Edition) -> Path:
    """用 Chrome 把图文版渲染为 PDF（A4、页码、书签）；先确认 markdown-it 已加载并渲染完成。"""
    WORK.mkdir(parents=True, exist_ok=True)
    page = WORK / f"{edition.pdf.stem}.html"
    page.write_text(html_page(markdown, base=HERE, title=edition.title, widths=image_widths(figures),
                              edition=edition), encoding="utf-8")
    if 'data-ready="yes"' not in run_chrome(page, "--dump-dom"):
        sys.exit(f"页面没有渲染完成（多半是无法从 CDN 加载 markdown-it）：{page}")
    pdf = edition.pdf
    pdf.unlink(missing_ok=True)
    run_chrome(page, f"--print-to-pdf={pdf}", "--no-pdf-header-footer", "--print-to-pdf-no-header",
               "--generate-pdf-document-outline")
    if not pdf.is_file():
        sys.exit("Chrome 没有生成 PDF")
    return pdf


# ====================================================================== 生成图片（figures 子命令）

# 路线图标题的文字（每张路线图生成中文版 name.png 与英文版 name_en.png）
ALGORITHM_NAMES = {
    "zh": {"wall_follower_left": "沿墙法（左手）", "dfs": "DFS", "greedy_dfs": "贪心 DFS", "flood_fill": "Flood-Fill",
           "repeated_astar": "重复 A*", "bfs": "BFS（已知地图）", "prior_astar": "先验增强重复 A*",
           "turn_aware_astar": "朝向 A*"},
    "en": {"wall_follower_left": "Left Wall Follower", "dfs": "DFS", "greedy_dfs": "Greedy DFS",
           "flood_fill": "Flood-Fill", "repeated_astar": "Repeated A*", "bfs": "BFS (Known Map)",
           "prior_astar": "Prior-Enhanced Repeated A*", "turn_aware_astar": "Turn-Aware A*"}}
STATUS_NAMES = {
    "zh": {"loop_detected": "判定陷入循环", "no_path": "声明无路", "budget_exceeded": "超出步数预算",
           "timeout": "超时", "collision_limit": "撞墙次数超限"},
    "en": {"loop_detected": "loop detected", "no_path": "no path declared", "budget_exceeded": "budget exceeded",
           "timeout": "timed out", "collision_limit": "collision limit reached"}}


@dataclass
class Panel:
    """路线图中的一幅：maze 为 mazes/classic/ 中的地图 ID，或相对项目根目录的 JSON 路径。"""
    maze: str
    algorithm: str
    labels: dict[str, str] = field(default_factory=dict)   # 标题前缀，按语言


@dataclass
class RouteFigure:
    """一张路线图：若干幅按 columns 列拼接；check 为核对用的正式运行记录（runs.csv）。"""
    name: str
    panels: list[Panel]
    columns: int
    size: int
    rule: str = "basic"
    check: str | None = None


GENERATORS = [("backtracker", "递归回溯", "Recursive Backtracker"), ("wilson", "Wilson", "Wilson"),
              ("prim", "随机 Prim", "Randomized Prim"), ("kruskal", "随机 Kruskal", "Randomized Kruskal")]
ROUTE_FIGURES = [
    RouteFigure("routes_allamerica2013.png",
                [Panel("external_allamerica2013", a) for a in
                 ("wall_follower_left", "dfs", "greedy_dfs", "flood_fill", "repeated_astar", "bfs")],
                columns=3, size=560, check="results/basic/main/runs.csv"),
    RouteFigure("routes_generators.png",
                [Panel(f"gen_{g}_16x16_s1", "flood_fill", {"zh": f"{zh}：", "en": f"{en}: "})
                 for g, zh, en in GENERATORS],
                columns=4, size=520, check="results/basic/main/runs.csv"),
    RouteFigure("routes_turn_cost.png", [Panel("external_m93i", a) for a in ("repeated_astar", "turn_aware_astar")],
                columns=2, size=640, rule="turn_cost:weight=2", check="results/ext/turn/lambda_2/runs.csv"),
    RouteFigure("routes_adversarial.png",
                [Panel("results/ext/difficulty/adversarial_repeated_astar.json", a)
                 for a in ("repeated_astar", "flood_fill")], columns=2, size=640),
    RouteFigure("routes_sunkai.png", [Panel("external_sunkai", a) for a in ("repeated_astar", "prior_astar")],
                columns=2, size=640, check="results/basic/main/runs.csv"),
]
TABLE_SHOTS = [  # (输出文件, 源文件, 截取的标题（空 = 只保留 ALL 行）, 截图标题)
    ("table_basic_summary.png", "results/basic/main/summary.md", None, "全部 514 张地图（地图组 ALL）"),
    ("table_ext_x1.png", "results/ext/analysis/report.md", ["### Q1", "### Q3"], "X1：Q1、Q3"),
    ("table_ext_x2.png", "results/ext/analysis/report.md", ["### Q5", "### Q6"], "X2：Q5、Q6"),
    ("table_ext_x3.png", "results/ext/analysis/report.md", ["### 均值（成功运行）", "### 理论保证核对"], "X3：均值与误差界核对"),
]


def load_runs(path: str) -> dict[tuple[str, str], dict]:
    """正式运行记录：{(地图 ID, 算法): 行}（只用种子 0 的行）。"""
    with (ROOT / path).open(encoding="utf-8") as f:
        return {(r["maze_id"], r["algorithm"]): r for r in csv.DictReader(f) if r.get("seed", "0") in ("0", "")}


def route_title(lang: str, panel: Panel, status: str, stats: dict, shortest: int, cost_layer: bool) -> str:
    """路线图一幅的标题（lang 为 "zh" 或 "en"）。"""
    name = panel.labels.get(lang, "") + ALGORITHM_NAMES[lang].get(panel.algorithm, panel.algorithm)
    steps = stats["steps"]
    if lang == "zh":
        if cost_layer:
            return f"{name}：{steps} 步，转弯 {stats['turns_90']} 次，代价 {stats['rule_cost']:g}"
        if panel.algorithm == "bfs":
            return f"{name}：最短路 {steps} 步"
        if status == "success":
            return f"{name}：{steps} 步（最短路的 {steps / shortest:.1f} 倍）"
        return f"{name}：{steps} 步后{STATUS_NAMES['zh'].get(status, status)}"
    if cost_layer:
        return f"{name}: {steps} steps, {stats['turns_90']} turns, cost {stats['rule_cost']:g}"
    if panel.algorithm == "bfs":
        return f"{name}: shortest path {steps} steps"
    if status == "success":
        return f"{name}: {steps} steps ({steps / shortest:.1f}× shortest)"
    return f"{name}: {STATUS_NAMES['en'].get(status, status)} after {steps} steps"


def route_figures() -> None:
    """生成路线图（中英文各一张），并与正式运行记录核对步数、状态（以及转弯次数与规则代价）。"""
    from app.export import render_image, save_png, tile_images
    from app.maze_view import ViewOptions
    from core.rules import parse_rule
    from simulation import Maze, Runner, discover_algorithms

    algorithms, errors = discover_algorithms()
    if errors:
        sys.exit("算法导入失败：" + "；".join(errors))
    for figure in ROUTE_FIGURES:
        rule = parse_rule(figure.rule)
        runs = load_runs(figure.check) if figure.check else {}
        images = {"zh": [], "en": []}
        for panel in figure.panels:
            path = MAZES / f"{panel.maze}.json" if "/" not in panel.maze else ROOT / panel.maze
            maze = Maze.from_json(path)
            snap = Runner(maze, algorithms[panel.algorithm].create(), seed=0, rule=rule).run()
            stats, steps = snap.stats, snap.stats["steps"]
            shortest = Runner(maze, algorithms["bfs"].create(), seed=0).run().stats["steps"]
            row = runs.get((maze.maze_id, panel.algorithm))
            if figure.check and (row is None or row["status"] != snap.status or int(row["steps"]) != steps
                                 or (row.get("rule_cost") and float(row["rule_cost"]) != stats.get("rule_cost"))
                                 or (row.get("turns_90") and int(row["turns_90"]) != stats["turns_90"])):
                sys.exit(f"{figure.name}：{maze.maze_id} / {panel.algorithm} 与 {figure.check} 不一致："
                         f"{snap.status} {steps} 步 vs {row and (row['status'], row['steps'])}")
            options = ViewOptions(plan=False, cell_text=False, cell_color=False, turns=bool(rule.cost_layer),
                                  rule_optimal=False)
            for lang, panels in images.items():
                title = route_title(lang, panel, snap.status, stats, shortest, bool(rule.cost_layer))
                panels.append(render_image(maze, snap, options=options, size=figure.size, title=title, rule=rule))
            print(f"  {figure.name}: {maze.maze_id} {panel.algorithm} {snap.status} {steps}")
        save_png(tile_images(images["zh"], figure.columns), FIGURES / figure.name)
        save_png(tile_images(images["en"], figure.columns), FIGURES / figure.name.replace(".png", "_en.png"))


def gui_screenshots() -> None:
    """在无窗口模式下打开上位机，操作各页面后截图（对话框自动确认，批量实验输出到临时目录）。"""
    from unittest.mock import patch

    from PySide6.QtCore import QEvent, Qt
    from PySide6.QtWidgets import QApplication, QMessageBox

    from app.batch_tab import CORE_MAPS
    from app.main_window import MainWindow

    app = QApplication.instance()
    window = MainWindow(MAZES / "external_allamerica2013.json")
    window.resize(1440, 900)
    window.show()

    def shot(name: str) -> None:
        window.statusBar().clearMessage()
        # 没有事件循环时 deleteLater 的旧控件不会被删除（对比页重建后旧标题会叠在一起），先手动处理
        app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        app.processEvents()
        path = FIGURES / name
        if not window.grab().save(str(path)):
            sys.exit(f"cannot write {path}")
        print(f"  {name}")

    def choose(combo, name: str) -> None:
        index = combo.findData(name)
        if index < 0:
            sys.exit(f"列表中没有 {name}")
        combo.setCurrentIndex(index)

    answers = {"question": QMessageBox.Yes, "warning": QMessageBox.Ok, "information": QMessageBox.Ok}
    # 截图中显示的输出路径尽量短（Windows 上用项目所在盘的根目录，不显示含用户名的临时目录）
    short_tmp = ROOT.anchor if sys.platform == "win32" else "/tmp" if Path("/tmp").is_dir() else None
    with patch.multiple(QMessageBox, **{k: lambda *a, v=v, **kw: v for k, v in answers.items()}), \
            tempfile.TemporaryDirectory(dir=short_tmp) as tmp:
        run = window.run_tab
        window.tabs.setCurrentWidget(run)
        choose(run.algorithm, "flood_fill")
        run.display.boxes["fog"].setChecked(True)
        for _ in range(40):
            run.controller.step_once()
        shot("gui_run_fog.png")
        run.display.boxes["fog"].setChecked(False)

        compare = window.compare_tab
        window.tabs.setCurrentWidget(compare)
        wanted = ("wall_follower_left", "dfs", "flood_fill", "repeated_astar")
        items = [compare.algorithms.item(i) for i in range(compare.algorithms.count())]
        for item in items:            # 先全部取消，再勾选（对比页最多 4 个，超出的勾选会被撤销）
            item.setCheckState(Qt.Unchecked)
        for item in items:
            if item.text() in wanted:
                item.setCheckState(Qt.Checked)
        if set(compare.selected()) != set(wanted):
            sys.exit(f"对比页勾选失败：{compare.selected()}")
        compare.controller.run_to_end()
        shot("gui_compare.png")

        window.open_path(MAZES / "external_m93i.json")
        window.select_rule("turn_cost:weight=2")
        window.tabs.setCurrentWidget(run)
        choose(run.algorithm, "turn_aware_astar")
        run.controller.run_to_end()
        shot("gui_rule_turn.png")

        window.select_rule("basic")
        window.open_path(MAZES / "external_allamerica2013.json")
        batch = window.batch_tab
        window.tabs.setCurrentWidget(batch)
        batch.source.setCurrentIndex(0)
        batch._check(lambda name: name in CORE_MAPS)
        chosen = ("wall_follower_left", "dfs", "greedy_dfs", "flood_fill", "repeated_astar", "bfs")
        for i in range(batch.algorithms.count()):
            item = batch.algorithms.item(i)
            item.setCheckState(Qt.Checked if item.data(Qt.UserRole) in chosen else Qt.Unchecked)
        batch.output.setText(str(Path(tmp) / "batch"))
        if not batch.start(confirm=False):
            sys.exit("批量实验没有开始")
        batch.run_to_end()
        window.resize(1440, 1180)     # 汇总表占右栏剩余高度：拉高窗口以显示全部 6 行
        shot("gui_batch.png")
        window.resize(1440, 900)
        batch.output.clear()

        editor = window.editor_tab
        window.tabs.setCurrentWidget(editor)
        choose(editor.gen_algorithm, "wilson")
        editor.gen_seed.setValue(3)
        editor.gen_loops.setValue(10)
        editor._generate()
        shot("gui_editor.png")
        window.document.dirty = False
        window.close()


def md_section(text: str, heading: str) -> str:
    """Markdown 中以 heading 开头的一节（到下一个同级或更高级标题为止）。"""
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if line.startswith(heading)), None)
    if start is None:
        sys.exit(f"找不到标题 {heading!r}")
    level = len(heading) - len(heading.lstrip("#"))
    end = next((i for i in range(start + 1, len(lines))
                if lines[i].startswith("#") and len(lines[i]) - len(lines[i].lstrip("#")) <= level), len(lines))
    return "\n".join(lines[start:end]).strip()


def all_rows(text: str) -> str:
    """summary.md 中每节的标题、表头和地图组为 ALL 的行。"""
    out = []
    for line in text.splitlines():
        if line.startswith("#"):
            out += ["", line.replace("## ", "### "), ""]
        elif line.startswith("| 地图组") or line.startswith("| ---") or line.startswith("| ALL |"):
            out.append(line)
    return "\n".join(out).strip()


def table_screenshots() -> None:
    """把结果文件中的汇总表渲染成“文件截图”（Chrome 截图后裁掉空白）。"""
    from PySide6.QtGui import QImage

    WORK.mkdir(parents=True, exist_ok=True)
    for name, source, headings, label in TABLE_SHOTS:
        text = (ROOT / source).read_text(encoding="utf-8")
        markdown = all_rows(text) if headings is None else "\n\n".join(md_section(text, h) for h in headings)
        page = WORK / name.replace(".png", ".html")
        page.write_text(html_page(markdown, base=HERE, title=label, header=f"{source}　·　{label}", width="1320px"),
                        encoding="utf-8")
        rows = markdown.count("\n|") + 3 * markdown.count("#")
        out = FIGURES / name
        run_chrome(page, f"--screenshot={out}", f"--window-size=1400,{min(6000, 300 + 56 * rows)}",
                   "--force-device-scale-factor=2", "--default-background-color=FFFFFFFF")
        image = QImage(str(out))
        bottom, right = image.height() - 1, image.width() - 1
        white = image.pixel(image.width() - 1, image.height() - 1)
        while bottom > 0 and all(image.pixel(x, bottom) == white for x in range(0, image.width(), 4)):
            bottom -= 1
        while right > 0 and all(image.pixel(right, y) == white for y in range(0, bottom, 4)):
            right -= 1
        image.copy(0, 0, min(image.width(), right + 48), min(image.height(), bottom + 48)).save(str(out))
        print(f"  {name}")


def make_figures() -> None:
    """生成全部图片到 Docs/report/figures/。"""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ.setdefault("QT_SCALE_FACTOR", "2")   # 上位机截图按 2 倍像素输出，打印更清晰
    sys.path.insert(0, str(ROOT / "tools" / "MazesTest"))
    if sys.platform == "win32":    # 无窗口模式在 Windows 上找不到系统字体（文字显示为方框），需指明字体目录与字体
        os.environ.setdefault("QT_QPA_FONTDIR", str(Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"))
    from PySide6.QtWidgets import QApplication

    from maze_app import apply_style

    app = QApplication.instance() or QApplication(sys.argv[:1])
    apply_style(app)
    if sys.platform == "win32":
        font = app.font()
        font.setFamilies(["Segoe UI", "Microsoft YaHei UI", "Microsoft YaHei"])
        app.setFont(font)
    FIGURES.mkdir(parents=True, exist_ok=True)
    print("路线图：")
    route_figures()
    print("上位机截图：")
    gui_screenshots()
    print("结果表格截图：")
    table_screenshots()


# ====================================================================== 入口

def main(argv: list[str] | None = None) -> int:
    """命令行入口。"""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", nargs="?", choices=["build", "figures"], default="build",
                        help="build：生成图文版 Markdown 与 PDF（默认）；figures：重新生成图片")
    parser.add_argument("--no-pdf", action="store_true", help="只生成 Markdown，不生成 PDF")
    parser.add_argument("--lang", choices=["all", *EDITIONS], default="all",
                        help="生成哪个版本：zh（中文图文版）、en（英文图文版）、en_text（Docs/Final_report.pdf）或 all（默认）")
    args = parser.parse_args(argv)
    if args.command == "figures":
        make_figures()
        return 0

    for lang in EDITIONS if args.lang == "all" else [args.lang]:
        edition = EDITIONS[lang]
        text = edition.source.read_text(encoding="utf-8")
        markdown, figures = assemble(text, "../", edition)
        missing = [fig.src for fig in figures if not (HERE / fig.src).is_file()]
        if missing:
            sys.exit("缺少图片（先运行 python Docs/report/build_report.py figures）：" + "、".join(missing))
        if edition.output:
            edition.output.write_text(markdown, encoding="utf-8")
            print(f"{edition.output.relative_to(ROOT)}：{len(figures)} 张图")
        if not args.no_pdf:
            pdf_markdown, _ = assemble(text, f"{REPO_URL}/blob/main/Docs/", edition)
            pdf = build_pdf(pdf_markdown, figures, edition)
            print(f"{pdf.relative_to(ROOT)}：{pdf.stat().st_size / 2 ** 20:.1f} MiB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
