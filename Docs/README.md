# 项目文档

最终报告、演示说明与开发日志放在本目录顶层；其余按“课程材料 / 基础规则 / 扩展”分区。

| 位置 | 内容 |
| --- | --- |
| [`Result.md`](Result.md) | **最终报告**中文定稿（全员共同撰写）：第 1、2、4 章为基础规则，第 3 章为扩展，第 6 章为复现命令，第 7 章为成员分工 |
| [`Final_report.md`](Final_report.md) / [`.pdf`](Final_report.pdf) | **最终报告**英文定稿（由 Result.md 翻译，正文无插图；PDF 由 `report/build_report.py --lang en_text` 排版） |
| [`report/`](report/) | 最终报告的**图文版**：英文 [`Final_report_with_figures.md`](report/Final_report_with_figures.md) / `.pdf`（21 张图）与中文 [`Result_with_figures.md`](report/Result_with_figures.md) / `.pdf`（25 张图，另附结果表格截图）。由 `report/build_report.py` 从 Final_report.md / Result.md 生成，插入实验统计图、算法路线图与上位机截图，正文与原文相同。原文改动后运行 `python Docs/report/build_report.py` 重新生成全部版本（`--lang en` / `zh` / `en_text` 只生成一个；图片用 `… figures` 重新生成） |
| [`demo-guide.md`](demo-guide.md) | 常用命令、复现方式与答辩演示步骤（基础规则 + 扩展） |
| [`log.txt`](log.txt) | 开发日志（开发者 日期 内容），也是贡献记录的依据 |
| `course/Project_Brief.pdf` | 课程原始要求（最终以此为准）；`Project_Brief(翻译结果).pdf` 为中文译本 |
| `course/Micromouse_Project_Proposal.pdf` | 讨论阶段的方案概要，不代表教师已批准 |
| [`basic/experiment-plan.md`](basic/experiment-plan.md) | 基础规则实验计划（D1）：问题、地图、开发 / 测试划分、预算、指标、变更记录 |
| [`basic/algorithm-methods.md`](basic/algorithm-methods.md) | 基础规则全部算法的登记（B1）：信息假设、规则、复杂度、对照关系、源码阅读记录 |
| [`basic/algorithm-design.md`](basic/algorithm-design.md) | 本组新方案“先验增强重复 A*”的设计、证明与调参（C1/C2） |
| [`ext/experiment-plan.md`](ext/experiment-plan.md) | 扩展实验计划（冻结）：问题 Q1～Q8、地图划分、实验 X1～X4、指标、结论标准 |
| [`ext/design.md`](ext/design.md) | 扩展阶段设计：完成情况、规则层设计与接入约定、上位机规则面板、实验约定、与现实的对应 |
