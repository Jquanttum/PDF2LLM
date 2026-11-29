from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QFileDialog, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QMainWindow, QMessageBox, QPushButton, QProgressBar,
    QSplitter, QTextEdit, QVBoxLayout, QWidget, QFrame
)

from app.worker import BatchWorker


APP_NAME = "PDF-LLM Workbench"


class DropList(QListWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.add_files_callback = None
        self.setAcceptDrops(True)
        self.setDragDropMode(QListWidget.DragDropMode.DropOnly)
        self.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.setAlternatingRowColors(True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        paths = [
            Path(url.toLocalFile())
            for url in event.mimeData().urls()
            if url.isLocalFile() and url.toLocalFile().lower().endswith(".pdf")
        ]
        if paths:
            if self.add_files_callback:
                self.add_files_callback(paths)
            event.acceptProposedAction()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1120, 740)
        self.setMinimumSize(860, 600)

        self.files: list[Path] = []
        self.worker: BatchWorker | None = None
        self.output_dir = Path.home() / "Documents" / "PDF-LLM-Workbench-Exports"
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self._build_ui()
        self._apply_style()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(26, 22, 26, 20)
        root.setSpacing(16)

        header = QHBoxLayout()
        brand = QVBoxLayout()
        title = QLabel("PDF-LLM Workbench")
        title.setObjectName("appTitle")
        subtitle = QLabel("Prepare documents for AI. Keep your files on your machine.")
        subtitle.setObjectName("subtitle")
        brand.addWidget(title)
        brand.addWidget(subtitle)
        header.addLayout(brand)
        header.addStretch()
        self.status_label = QLabel("READY")
        self.status_label.setObjectName("statusPill")
        header.addWidget(self.status_label, alignment=Qt.AlignmentFlag.AlignTop)
        root.addLayout(header)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)

        left = QFrame()
        left.setObjectName("panel")
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(18, 18, 18, 18)
        left_layout.setSpacing(12)

        section_row = QHBoxLayout()
        section_title = QLabel("Documents")
        section_title.setObjectName("sectionTitle")
        section_row.addWidget(section_title)
        section_row.addStretch()
        self.count_label = QLabel("0 files")
        self.count_label.setObjectName("muted")
        section_row.addWidget(self.count_label)
        left_layout.addLayout(section_row)

        self.file_list = DropList()
        self.file_list.setParent(self)
        self.file_list.setMinimumWidth(360)
        self.file_list.setToolTip("Drag PDF files here, or use Add PDFs.")
        left_layout.addWidget(self.file_list, 1)

        file_actions = QHBoxLayout()
        self.add_button = QPushButton("Add PDFs")
        self.add_button.clicked.connect(self.choose_files)
        self.remove_button = QPushButton("Remove selected")
        self.remove_button.setObjectName("secondaryButton")
        self.remove_button.clicked.connect(self.remove_selected)
        file_actions.addWidget(self.add_button)
        file_actions.addWidget(self.remove_button)
        left_layout.addLayout(file_actions)

        right = QFrame()
        right.setObjectName("panel")
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(18, 18, 18, 18)
        right_layout.setSpacing(14)

        output_title = QLabel("Export settings")
        output_title.setObjectName("sectionTitle")
        right_layout.addWidget(output_title)

        fmt_label = QLabel("Output formats")
        fmt_label.setObjectName("fieldLabel")
        right_layout.addWidget(fmt_label)

        formats = QHBoxLayout()
        self.md_check = QCheckBox("Markdown")
        self.md_check.setChecked(True)
        self.txt_check = QCheckBox("TXT")
        self.txt_check.setChecked(True)
        self.json_check = QCheckBox("JSON")
        self.json_check.setChecked(True)
        for checkbox in (self.md_check, self.txt_check, self.json_check):
            formats.addWidget(checkbox)
        formats.addStretch()
        right_layout.addLayout(formats)

        dest_label = QLabel("Export location")
        dest_label.setObjectName("fieldLabel")
        right_layout.addWidget(dest_label)
        dest_row = QHBoxLayout()
        self.output_label = QLabel(str(self.output_dir))
        self.output_label.setObjectName("pathLabel")
        self.output_label.setWordWrap(True)
        self.output_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        dest_row.addWidget(self.output_label, 1)
        browse_button = QPushButton("Change")
        browse_button.setObjectName("secondaryButton")
        browse_button.clicked.connect(self.choose_output_dir)
        dest_row.addWidget(browse_button)
        right_layout.addLayout(dest_row)

        self.convert_button = QPushButton("Convert documents")
        self.convert_button.setObjectName("primaryButton")
        self.convert_button.setMinimumHeight(46)
        self.convert_button.clicked.connect(self.start_conversion)
        right_layout.addWidget(self.convert_button)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(True)
        right_layout.addWidget(self.progress)

        self.current_label = QLabel("Add PDFs to begin.")
        self.current_label.setObjectName("muted")
        self.current_label.setWordWrap(True)
        right_layout.addWidget(self.current_label)

        log_title = QLabel("Activity")
        log_title.setObjectName("sectionTitle")
        right_layout.addWidget(log_title)
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setPlaceholderText("Conversion messages and errors will appear here.")
        right_layout.addWidget(self.log, 1)

        open_folder = QPushButton("Open export folder")
        open_folder.setObjectName("secondaryButton")
        open_folder.clicked.connect(self.open_output_dir)
        right_layout.addWidget(open_folder)

        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([480, 560])
        root.addWidget(splitter, 1)

        footer = QLabel("Local processing • No document uploads • Review extracted content before relying on it")
        footer.setObjectName("footer")
        root.addWidget(footer)

        self.file_list.add_files_callback = self.add_files

    def _apply_style(self):
        self.setStyleSheet("""
            QMainWindow { background: #f5f6f8; }
            QWidget { color: #20242b; font-family: 'Segoe UI'; font-size: 10pt; }
            #appTitle { font-size: 23pt; font-weight: 650; color: #15191f; }
            #subtitle, #muted, #footer { color: #737b87; }
            #statusPill { background: #e8f2ec; color: #286044; padding: 6px 11px;
                          border-radius: 10px; font-size: 8pt; font-weight: 700; }
            #panel { background: #ffffff; border: 1px solid #e3e6eb; border-radius: 12px; }
            #sectionTitle { font-size: 12pt; font-weight: 650; }
            #fieldLabel { color: #535d69; font-weight: 600; }
            #pathLabel { background: #f6f7f9; border: 1px solid #e5e8ed;
                         border-radius: 7px; padding: 9px; color: #4c5662; }
            QListWidget, QTextEdit { background: #fbfcfd; border: 1px solid #e5e8ed;
                                     border-radius: 8px; padding: 7px; }
            QListWidget::item { padding: 10px 7px; border-bottom: 1px solid #edf0f3; }
            QListWidget::item:selected { background: #e9effa; color: #1f3d6b; }
            QPushButton { background: #edf0f4; border: 1px solid #e0e4e9;
                          border-radius: 7px; padding: 9px 13px; }
            QPushButton:hover { background: #e3e8ef; }
            QPushButton:disabled { color: #9aa1aa; background: #f1f2f4; }
            #primaryButton { background: #253b59; color: white; border: none;
                             font-weight: 650; }
            #primaryButton:hover { background: #304d72; }
            #secondaryButton { background: #ffffff; }
            QProgressBar { border: none; background: #edf0f3; border-radius: 5px;
                           height: 10px; text-align: center; color: transparent; }
            QProgressBar::chunk { background: #4e8b70; border-radius: 5px; }
            QCheckBox { spacing: 6px; }
        """)

    def add_files(self, paths):
        added = 0
        for path in paths:
            path = Path(path)
            if path.is_file() and path.suffix.lower() == ".pdf" and path not in self.files:
                self.files.append(path)
                item = QListWidgetItem(f"{path.name}\n{path.parent}")
                item.setData(Qt.ItemDataRole.UserRole, str(path))
                self.file_list.addItem(item)
                added += 1
        self._update_count()
        if added:
            self.log.append(f"Added {added} PDF file(s).")

    def choose_files(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Select PDF documents", str(Path.home()), "PDF documents (*.pdf)"
        )
        if paths:
            self.add_files(paths)

    def remove_selected(self):
        selected = self.file_list.selectedItems()
        for item in selected:
            path = Path(item.data(Qt.ItemDataRole.UserRole))
            if path in self.files:
                self.files.remove(path)
            self.file_list.takeItem(self.file_list.row(item))
        self._update_count()

    def _update_count(self):
        self.count_label.setText(f"{len(self.files)} file{'s' if len(self.files) != 1 else ''}")

    def choose_output_dir(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose export folder", str(self.output_dir))
        if folder:
            self.output_dir = Path(folder)
            self.output_dir.mkdir(parents=True, exist_ok=True)
            self.output_label.setText(str(self.output_dir))

    def start_conversion(self):
        if not self.files:
            QMessageBox.information(self, APP_NAME, "Add at least one PDF first.")
            return
        formats = []
        if self.md_check.isChecked():
            formats.append("md")
        if self.txt_check.isChecked():
            formats.append("txt")
        if self.json_check.isChecked():
            formats.append("json")
        if not formats:
            QMessageBox.warning(self, APP_NAME, "Select at least one output format.")
            return

        self.worker = BatchWorker(list(self.files), self.output_dir, formats)
        self.worker.progress.connect(self.progress.setValue)
        self.worker.status.connect(self.on_status)
        self.worker.log.connect(self.log.append)
        self.worker.finished_batch.connect(self.on_finished)
        self.set_busy(True)
        self.progress.setValue(0)
        self.log.append("Starting batch conversion…")
        self.worker.start()

    def set_busy(self, busy: bool):
        self.convert_button.setEnabled(not busy)
        self.add_button.setEnabled(not busy)
        self.remove_button.setEnabled(not busy)
        self.status_label.setText("PROCESSING" if busy else "READY")

    def on_status(self, message: str):
        self.current_label.setText(message)

    def on_finished(self, success_count: int, error_count: int):
        self.set_busy(False)
        self.current_label.setText(
            f"Finished: {success_count} successful, {error_count} failed."
        )
        self.log.append(f"Batch complete — {success_count} successful, {error_count} failed.")
        if error_count:
            self.status_label.setText("REVIEW")
        else:
            self.status_label.setText("COMPLETE")

    def open_output_dir(self):
        self.output_dir.mkdir(parents=True, exist_ok=True)
        import os
        os.startfile(str(self.output_dir))

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            QMessageBox.warning(self, APP_NAME, "A conversion is still running. Wait for it to finish.")
            event.ignore()
            return
        event.accept()


def run():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    window = MainWindow()
    window.show()
    return app.exec()
