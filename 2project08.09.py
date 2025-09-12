import sys
import os
import subprocess
import re
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QTextEdit,
    QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox,
    QFileDialog, QToolBar, QAction
)
from PyQt5.QtCore import Qt, QSettings
from PyQt5.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QFont

class PythonHighlighter(QSyntaxHighlighter):
    def __init__(self, parent=None):
        super(PythonHighlighter, self).__init__(parent)
        self.highlighting_rules = []

        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("#FF9800"))
        keyword_format.setFontWeight(QFont.Bold)
        keywords = [
            "import", "from", "class", "def", "return", "if", "else", "elif",
            "while", "for", "in", "try", "except", "with", "as", "pass", "break",
            "continue", "print", "True", "False", "None"
        ]
        for word in keywords:
            pattern = re.compile(r"\b" + word + r"\b")
            self.highlighting_rules.append((pattern, keyword_format))

        string_format = QTextCharFormat()
        string_format.setForeground(QColor("#80cbc4"))
        self.highlighting_rules.append((re.compile(r'"[^"]*"'), string_format))
        self.highlighting_rules.append((re.compile(r"'[^']*'"), string_format))

        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#757575"))
        comment_format.setFontItalic(True)
        self.highlighting_rules.append((re.compile(r"#.*"), comment_format))

    def highlightBlock(self, text):
        for pattern, fmt in self.highlighting_rules:
            for match in pattern.finditer(text):
                start, end = match.span()
                self.setFormat(start, end - start, fmt)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Файловый редактор")
        self.setFixedSize(800, 650)
        self.settings = QSettings("MyCompany", "FileEditor")
        self.current_path = None
        self.initUI()
        self.load_recent_files()

    def initUI(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #121212;
                color: #e0e0e0;
                font-family: 'Segoe UI';
                font-size: 14px;
            }
            QLabel {
                color: #bbbbbb;
                font-weight: bold;
            }
            QTextEdit {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #333333;
                border-radius: 6px;
                padding: 6px;
            }
            QPushButton {
                background-color: #2e2e2e;
                color: #ffffff;
                border: 1px solid #444444;
                border-radius: 6px;
                padding: 6px 12px;
            }
            QPushButton:hover {
                background-color: #3a3a3a;
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        self.content_input = QTextEdit()
        self.content_input.setPlaceholderText("Содержимое файла")
        self.content_input.setMinimumHeight(300)
        self.highlighter = PythonHighlighter(self.content_input.document())

        self.console_output = QTextEdit()
        self.console_output.setReadOnly(True)
        self.console_output.setPlaceholderText("Здесь будет вывод скрипта...")

        self.recent_files_layout = QHBoxLayout()
        self.recent_files_widget = QWidget()
        self.recent_files_widget.setLayout(self.recent_files_layout)

        toolbar = QToolBar("Инструменты")
        self.addToolBar(toolbar)

        open_action = QAction("📂 Открыть", self)
        open_action.triggered.connect(self.open_file_dialog)
        toolbar.addAction(open_action)

        save_action = QAction("💾 Сохранить", self)
        save_action.triggered.connect(self.save_file)
        toolbar.addAction(save_action)

        run_action = QAction("▶ Запустить", self)
        run_action.triggered.connect(self.run_script)
        toolbar.addAction(run_action)

        clear_action = QAction("🧹 Очистить", self)
        clear_action.triggered.connect(self.clear_fields)
        toolbar.addAction(clear_action)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Последние файлы:"))
        layout.addWidget(self.recent_files_widget)
        layout.addWidget(QLabel("Редактирование:"))
        layout.addWidget(self.content_input)
        layout.addWidget(QLabel("Консольный вывод:"))
        layout.addWidget(self.console_output)

        central_widget.setLayout(layout)

    def open_file_dialog(self):
        path, _ = QFileDialog.getOpenFileName(self, "Открыть файл", "", "Python Files (*.py);;All Files (*)")
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    self.content_input.setPlainText(f.read())
                self.current_path = path
                self.add_to_recent(path)
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{str(e)}")

    def add_to_recent(self, path):
        if not os.path.isfile(path):
            return
        existing = [self.recent_files_layout.itemAt(i).widget().text() for i in range(self.recent_files_layout.count())]
        if path not in existing:
            btn = QPushButton(path)
            btn.clicked.connect(lambda _, p=path: self.load_recent_file(p))
            self.recent_files_layout.addWidget(btn)
            self.save_recent_files()

    def save_recent_files(self):
        paths = [self.recent_files_layout.itemAt(i).widget().text() for i in range(self.recent_files_layout.count())]
        self.settings.setValue("recent_files", paths)

    def load_recent_files(self):
        paths = self.settings.value("recent_files", [])
        if paths:
            for path in paths:
                if os.path.isfile(path):
                    btn = QPushButton(path)
                    btn.clicked.connect(lambda _, p=path: self.load_recent_file(p))
                    self.recent_files_layout.addWidget(btn)

    def load_recent_file(self, path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                self.content_input.setPlainText(f.read())
            self.current_path = path
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{str(e)}")

    def save_file(self):
        if not self.current_path:
            QMessageBox.warning(self, "Ошибка", "Сначала откройте файл.")
            return
        content = self.content_input.toPlainText()
        try:
            with open(self.current_path, "w", encoding="utf-8") as f:
                f.write(content)
            QMessageBox.information(self, "Успех", "Файл сохранён.")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл:\n{str(e)}")

    def run_script(self):
        if not self.current_path or not os.path.isfile(self.current_path):
            QMessageBox.warning(self, "Ошибка", "Файл не найден.")
            return
        command = ["python", self.current_path]
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            self.console_output.setPlainText(result.stdout)
        except subprocess.CalledProcessError as e:
            self.console_output.setPlainText(f"Ошибка выполнения:\n{e.stderr}")

    def clear_fields(self):
        self.content_input.clear()
        self.console_output.clear()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
