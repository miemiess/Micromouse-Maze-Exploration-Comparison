"""主窗口：地图库（项目的 mazes/classic/ 目录）的选择、导入、导出与保存，三个功能页，菜单与"未保存修改"处理。

主窗口持有唯一的当前地图（MazeDocument）。编辑页直接修改它；切换到运行页或对比页时，
若地图有改动，就验证后转换为 Maze 交给这两页重新开始，保证运行的总是最新地图。

地图下拉框列出地图库 mazes/classic/ 中的全部地图（上位机与实验共用）。
"""

import platform
import sys
from pathlib import Path

from PySide6 import __version__ as PYSIDE_VERSION
from PySide6.QtCore import QUrl, qVersion
from PySide6.QtGui import QAction, QDesktopServices, QKeySequence
from PySide6.QtWidgets import (QComboBox, QFileDialog, QLabel, QMainWindow,
                               QMessageBox, QTabWidget, QToolBar, QVBoxLayout, QWidget)

from simulation import EXPLORE, KNOWN_MAP, ROOT, discover_algorithms  # 先导入：把 src/ 加入路径
from maze_document import MapLibrary, MazeDocument, generate

from core.rules import BASIC, Ruleset, parse_rule  # noqa: E402

from . import APP_NAME, REPO_URL, __version__
from .batch_tab import BatchTab
from .i18n import rule_title
from .rule_bar import RulePanel, chip_style
from .tabs import CompareTab, EditorTab, RunTab

MAZE_DIR = ROOT / "mazes" / "classic"  # Project maze library directory

HELP_TEXT = """<h3>Micromouse Maze Explorer</h3>
<p><b>Maps</b>: The dropdown lists all maps in the library (mazes/classic/).
<b>Import</b> validates an external JSON file before copying it into the library;
<b>Export</b> saves a copy of the current map anywhere;
<b>Save to Library</b> writes edits back to the library.</p>
<p><b>Read-only External Mazes</b>: external_*.json files are curated competition mazes and are never overwritten.
Saving edits automatically creates a new map (e.g., external_uk2011f → uk2011f_edit) and records derived_from in metadata.</p>
<p><b>Live Run</b>: Choose an algorithm and click Run or Step. The app shares the exact same environment
(src/core/environment.py) as batch experiments, so all displayed statistics match formal evaluation rules.</p>
<ul>
<li>Black walls: observed by the mouse; Gray walls: unobserved (hidden in Fog Mode);</li>
<li>Thick red lines: walls newly discovered on this step; Purple dashed line: current planned route;</li>
<li>When Flood-Fill encounters a new wall and changes route, the event log records "Route replanned".</li>
</ul>
<p><b>Side-by-Side Compare</b>: Check 2–4 exploration algorithms to run them simultaneously on the same map.
The successful row with the best score is highlighted in green.</p>
<p><b>Known-Map Planning</b>: Full-map reference planners (such as BFS and A*) live on a separate tab
and are not mixed with unknown-map exploration algorithms.</p>
<p><b>Batch Experiments</b>: Select maps and algorithms (or a registered formal plan) to run headlessly
and export runs.csv, summary.csv, summary.md, metadata.json, and figures.</p>
<p><b>Map Editor</b>: Click cell edges to toggle walls, switch tools to set Start and Goal cells,
or create/generate new mazes with reproducible seeds.</p>
<p><b>Custom Algorithms</b>: Add a new file under src/ext/algorithms/ implementing the interface in
src/core/algorithm_api.py and restart the app. Optional debug_view() enables overlays for distances and plans.</p>"""


def about_text() -> str:
    """About dialog content: version, runtime mode, data directory, and environment."""
    mode = "Standalone Package (No Python required)" if getattr(sys, "frozen", False) else "Running from Source"
    return (f"<h3>{APP_NAME} v{__version__}</h3>"
            f"<p>{mode}</p>"
            f"<p><b>Data Directory</b>: {ROOT}<br>The map library (mazes/), exported figures and results (results/), "
            f"and algorithm source code (src/) are stored here (Help → Open Data Folder).</p>"
            f"<p>Python {platform.python_version()} · Qt {qVersion()} · PySide6 {PYSIDE_VERSION}"
            f" · {platform.system()} {platform.machine()}</p>"
            f'<p>Project Home &amp; Releases: <a href="{REPO_URL}">{REPO_URL}</a></p>')


class MainWindow(QMainWindow):
    """应用主窗口。"""

    def __init__(self, initial: Path | None = None, *, map_dir: Path = MAZE_DIR):
        """发现算法、创建四个功能页，并打开初始地图。

        Args:
            initial: 启动时打开的迷宫文件；None 时打开 地图库中的第一张，没有则随机生成一张。
            map_dir: 地图库文件夹，默认项目的 mazes/classic/（测试时可换成临时目录）。
        """
        super().__init__()
        self.rule = BASIC
        self.library = MapLibrary(map_dir)
        self.algorithms, errors = discover_algorithms()
        explorers = {n: i for n, i in self.algorithms.items() if i.mode == EXPLORE}
        planners = {n: i for n, i in self.algorithms.items() if i.mode == KNOWN_MAP}
        self.document: MazeDocument | None = None
        self._synced = None  # 上次交给运行页的 (文档 id, 修改版本)

        self.run_tab = RunTab(explorers)
        self.compare_tab = CompareTab(explorers)
        self.known_tab = RunTab(planners, known_map=True)
        self.batch_tab = BatchTab(self.library, self.algorithms)
        self.editor_tab = EditorTab()
        self.editor_tab.confirm_discard = self.confirm_discard
        self.editor_tab.documentEdited.connect(self._update_title)
        self.editor_tab.documentReplaced.connect(self.set_document)
        self.editor_tab.saveRequested.connect(self.save_to_library)
        self.editor_tab.exportRequested.connect(self.export_dialog)
        self.editor_tab.batchGenerated.connect(self.save_generated_batch)

        self.tabs = QTabWidget()
        self.tabs.addTab(self.run_tab, "▶ Live Run")
        self.tabs.addTab(self.compare_tab, "⚖ Compare")
        self.tabs.addTab(self.known_tab, "◎ Known-Map Planning")
        self.tabs.addTab(self.batch_tab, "▦ Batch Experiments")
        self.tabs.addTab(self.editor_tab, "✎ Map Editor")
        self.tabs.currentChanged.connect(self._on_tab_changed)

        # Rule panel spans the top and stays visible; tab border color follows the active rule.
        self.rule_panel = RulePanel()
        self.rule_panel.ruleRequested.connect(self.select_rule)
        central = QWidget()
        column = QVBoxLayout(central)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(0)
        column.addWidget(self.rule_panel)
        column.addWidget(self.tabs, 1)
        self.setCentralWidget(central)

        self._build_toolbar_and_menu()
        if errors:
            self.statusBar().showMessage("Failed to import algorithm files: " + "; ".join(errors))
        elif not self.algorithms:
            self.statusBar().showMessage("No compatible algorithms found in src/basic/algorithms/ or src/ext/algorithms/")
        else:
            self.statusBar().showMessage(
                f"Exploration: {', '.join(explorers) or 'None'} | Known-map: {', '.join(planners) or 'None'}")

        candidates = self.library.maps()
        if initial is not None:
            self.open_path(Path(initial))
        elif candidates:
            self.open_path(candidates[0])
        else:
            self.set_document(generate(16, 16, seed=1))

    # -- 界面 -------------------------------------------------------------
    def _build_toolbar_and_menu(self) -> None:
        """创建地图工具栏（下拉框、导入、导出、保存）和菜单。"""
        toolbar = QToolBar("Map")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        toolbar.addWidget(QLabel(" Map: "))
        self.map_combo = QComboBox()
        self.map_combo.setMinimumWidth(300)
        self.map_combo.activated.connect(self._on_map_chosen)
        toolbar.addWidget(self.map_combo)
        self.rule_status = QLabel()
        self.statusBar().addPermanentWidget(self.rule_status)
        self._apply_rule_style()

        import_action = QAction("Import Map...", self, shortcut=QKeySequence.Open)
        import_action.setToolTip("Validate an external maze JSON file and copy it into mazes/classic/")
        import_action.triggered.connect(self.import_dialog)
        export_action = QAction("Export Map...", self, shortcut=QKeySequence.SaveAs)
        export_action.setToolTip("Save a copy of the current map to any location")
        export_action.triggered.connect(self.export_dialog)
        save_action = QAction("Save to Library", self, shortcut=QKeySequence.Save)
        save_action.triggered.connect(self.save_to_library)
        quit_action = QAction("Quit", self, shortcut=QKeySequence.Quit)
        quit_action.triggered.connect(self.close)
        help_action = QAction("User Guide", self, shortcut=QKeySequence.HelpContents)
        help_action.triggered.connect(lambda: QMessageBox.information(self, "User Guide", HELP_TEXT))
        folder_action = QAction("Open Data Folder", self)
        folder_action.setToolTip("Open the directory containing the map library, exported results, and algorithm source code")
        folder_action.triggered.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(ROOT))))
        about_action = QAction("About", self)
        about_action.setMenuRole(QAction.AboutRole)  # Placed in application menu on macOS
        about_action.triggered.connect(lambda: QMessageBox.about(self, f"About {APP_NAME}", about_text()))

        toolbar.addActions([import_action, export_action, save_action])
        file_menu = self.menuBar().addMenu("File")
        file_menu.addActions([import_action, export_action, save_action])
        file_menu.addSeparator()
        file_menu.addAction(quit_action)
        self.menuBar().addMenu("Help").addActions([help_action, folder_action, about_action])

    # -- 规则 -------------------------------------------------------------
    def select_rule(self, rule: Ruleset | str) -> bool:
        """切换到规则 rule（Ruleset 或命令行写法，如 "turn_cost:weight=2"），返回是否切换。

        有正在进行或未完成的运行时先确认；确认后所有页从起点重新运行，批量实验导出已完成部分。
        地图与未保存的修改不受影响，当前所在的页也不变。
        """
        if isinstance(rule, str):
            rule = parse_rule(rule)
        if rule == self.rule:
            self.rule_panel.set_rule(rule)
            return True
        run_tabs = (self.run_tab, self.compare_tab, self.known_tab)
        # 正式计划使用计划自带的规则，切换规则不影响正在运行的计划
        timers = [tab.controller.timer for tab in run_tabs] \
            + ([self.batch_tab.timer] if self.batch_tab.follows_rule_panel else [])
        active = [timer for timer in timers if timer.isActive()]
        partial = any(r.snapshot().decision and not r.finished
                      for tab in run_tabs for r in tab.controller.runners)
        if active or partial:
            for timer in active:
                timer.stop()
            answer = QMessageBox.question(
                self, "Switch Rules",
                f"Switching to \"{rule_title(rule)}\" will restart all run tabs from the start; "
                "custom batch runs will export completed results first. Continue?")
            for timer in active:
                timer.start()
            if answer != QMessageBox.Yes:
                self.rule_panel.set_rule(self.rule)
                return False
            if self.batch_tab.follows_rule_panel:
                self.batch_tab.stop()
        self.rule = rule
        self.rule_panel.set_rule(rule)
        for tab in (*run_tabs, self.batch_tab):
            tab.set_rule(rule)
        self._apply_rule_style()
        self._update_title()
        self._sync_maze(force=True)
        self.statusBar().showMessage(f"Switched to \"{rule_title(rule)}\". All tabs restarted.", 5000)
        return True

    def _apply_rule_style(self) -> None:
        """Apply the active rule's color to tab borders, selected tab, and status bar chip."""
        rule, color = self.rule, self.rule.color
        width = 2 if rule.is_basic else 4
        self.tabs.setStyleSheet(
            f"QTabWidget::pane {{ border:{width}px solid {color}; }}"
            f"QTabBar::tab:selected {{ border-bottom:{width}px solid {color}; font-weight:bold; }}")
        self.rule_status.setText(rule_title(rule))
        self.rule_status.setToolTip(f"CLI spec: --rule {rule.spec}")
        self.rule_status.setStyleSheet(chip_style(color, filled=not rule.is_basic))

    def _populate_maps(self) -> None:
        """刷新地图下拉框：地图库中的地图，以及不在 地图库中的当前地图（外部文件或未保存）。"""
        self.map_combo.blockSignals(True)
        self.map_combo.clear()
        for path in self.library.maps():
            self.map_combo.addItem(path.stem, str(path.resolve()))

        doc = self.document
        current = doc.path.resolve() if doc and doc.path else None
        index = self.map_combo.findData(str(current)) if current else -1
        if index < 0 and doc:
            label = f"{current.name} (External)" if current else f"{doc.maze_id} (Unsaved)"
            if self.map_combo.count():
                self.map_combo.insertSeparator(self.map_combo.count())
            self.map_combo.addItem(label, str(current) if current else None)
            index = self.map_combo.count() - 1
        self.map_combo.setCurrentIndex(index)
        self.map_combo.blockSignals(False)

    def _on_tab_changed(self, _index: int) -> None:
        """Switch tab: sync map to run tabs, or refresh map library when entering Batch Experiments."""
        if self.tabs.currentWidget() is self.batch_tab:
            if not self.batch_tab.timer.isActive():
                self.batch_tab.reload_maps()
        else:
            self._sync_maze()

    def _update_title(self) -> None:
        """Show version, map ID, dirty marker (*), and active rule in the window title."""
        doc = self.document
        mark = " *" if doc and doc.dirty else ""
        self.setWindowTitle(f"{APP_NAME} v{__version__} — {doc.maze_id if doc else ''}{mark}"
                            f" [{rule_title(self.rule)}]")

    # -- 当前地图 ---------------------------------------------------------
    def set_document(self, doc: MazeDocument) -> None:
        """把 doc 设为当前地图，刷新所有页面。"""
        self.document = doc
        self.editor_tab.set_document(doc)
        self._populate_maps()
        self._update_title()
        self._sync_maze(force=True)

    def open_path(self, path: Path) -> bool:
        """打开已存在的地图文件（下拉框中的地图）；失败时提示并返回 False。"""
        try:
            doc, _ = self.library.validate_file(path)
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self, "Unable to Open Map", f"{path}\n{exc}")
            return False
        self.set_document(doc)
        return True

    def _on_map_chosen(self, index: int) -> None:
        """在下拉框中选择了另一张地图。"""
        data = self.map_combo.itemData(index)
        current = self.document.path.resolve() if self.document and self.document.path else None
        if data is None or (current and Path(data) == current):
            return
        if not self.confirm_discard() or not self.open_path(Path(data)):
            self._populate_maps()  # 取消或失败：恢复原来的选择

    def _sync_maze(self, force: bool = False) -> None:
        """地图有改动时，验证并交给运行页和对比页（它们会从头开始）。"""
        doc = self.document
        if doc is None:
            return
        key = (id(doc), doc.revision)
        if key == self._synced and not force:
            return
        self._synced = key
        errors, warnings = doc.check()
        if errors:
            maze, message = None, "Current map is invalid. Please fix in Map Editor: " + "; ".join(errors)
        else:
            maze, message = doc.to_maze(), ""
        for tab in (self.run_tab, self.compare_tab, self.known_tab):
            tab.set_maze(maze, message)
        if warnings:
            self.statusBar().showMessage("Map warning: " + "; ".join(warnings))

    # -- Map library: import, export, save --------------------------------
    def import_path(self, path: Path) -> bool:
        """Validate an external map file, copy it into the library, and open it."""
        try:
            doc, warnings = self.library.validate_file(path)
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self, "Import Failed", f"{Path(path).name} is not a valid maze file.\n\n{exc}")
            return False
        if warnings and QMessageBox.question(
                self, "Import Warning", "The map is valid, with the following warnings:\n" + "\n".join(warnings)
                + "\n\nImport anyway?") != QMessageBox.Yes:
            return False
        doc.path = None
        if not self._save_into_library(doc):
            return False
        self.set_document(doc)
        self.statusBar().showMessage(f"Imported: {doc.path}", 8000)
        return True

    def import_dialog(self) -> None:
        """Choose an external file to import."""
        if not self.confirm_discard():
            return
        path, _ = QFileDialog.getOpenFileName(self, "Import Map", str(Path.home()),
                                              "Maze JSON (*.json)")
        if path:
            self.import_path(Path(path))

    def export_dialog(self) -> None:
        """Save a copy of the current map to any location."""
        doc = self.document
        if doc is None or not self._check_savable(doc):
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export Map",
                                              str(Path.home() / f"{doc.maze_id}.json"),
                                              "Maze JSON (*.json)")
        if not path:
            return
        try:
            self.statusBar().showMessage(f"Exported: {doc.export(Path(path))}", 8000)
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self, "Export Failed", str(exc))

    def save_to_library(self) -> bool:
        """Save the current map to the library; returns True on success."""
        doc = self.document
        if doc is None or not self._check_savable(doc):
            return False
        if not doc.dirty and self.library.contains(doc.path):
            self.statusBar().showMessage("No changes to save.", 5000)
            return True
        original_id = doc.maze_id
        if not self._save_into_library(doc):
            return False
        self.editor_tab.refresh()
        self._populate_maps()
        self._update_title()
        if doc.maze_id != original_id and doc.metadata.get("derived_from") == original_id:
            message = f"{original_id} is a read-only external maze; saved edits as new map: {doc.path.name}"
        else:
            message = f"Saved: {doc.path}"
        self.statusBar().showMessage(message, 10000)
        return True

    def save_generated_batch(self, docs: list[MazeDocument]) -> list:
        """Save batch-generated maps to the library, skipping existing filenames."""
        written = []
        for doc in docs:
            try:
                path = self.library.save_generated(doc)
            except (OSError, ValueError) as exc:
                QMessageBox.warning(self, "Batch Generation Failed", f"{doc.maze_id}: {exc}")
                break
            if path is not None:
                written.append(path)
        self._populate_maps()
        skipped = len(docs) - len(written)
        message = f"Generated {len(written)} map(s) into the library"
        self.statusBar().showMessage(message + (f", skipped {skipped} existing" if skipped else ""), 10000)
        return written

    def _check_savable(self, doc: MazeDocument) -> bool:
        """Warn and return False if the map has validation errors."""
        errors, _ = doc.check()
        if errors:
            QMessageBox.warning(self, "Invalid Map", "Please fix the following errors first:\n" + "\n".join(errors))
        return not errors

    def _save_into_library(self, doc: MazeDocument) -> bool:
        """Write to the map library, confirming before overwriting an existing file."""
        try:
            self.library.save(doc)
            return True
        except FileExistsError:
            target = self.library.path_for(doc.maze_id)
            if QMessageBox.question(self, "Map Already Exists",
                                    f"{target.name} already exists in the library. Overwrite?") != QMessageBox.Yes:
                return False
            self.library.save(doc, overwrite=True)
            return True
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self, "Save Failed", str(exc))
            return False

    def confirm_discard(self) -> bool:
        """Prompt to save, discard, or cancel if the current map has unsaved changes."""
        if not (self.document and self.document.dirty):
            return True
        answer = QMessageBox.question(
            self, "Unsaved Changes", f"Map {self.document.maze_id} has unsaved changes. Save to library?",
            QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel)
        if answer == QMessageBox.Save:
            return self.save_to_library()
        return answer == QMessageBox.Discard

    def closeEvent(self, event) -> None:
        """Confirm before closing if a batch experiment is running or map edits are unsaved."""
        if self.batch_tab.running:
            answer = QMessageBox.question(
                self, "Batch Experiment Running",
                "Closing the window will stop the running experiment: completed sub-experiments are already "
                "exported, and unfinished ones will not be written to formal results. Close anyway?")
            if answer != QMessageBox.Yes:
                event.ignore()
                return
            self.batch_tab.stop()
        if self.confirm_discard():
            event.accept()
        else:
            event.ignore()
