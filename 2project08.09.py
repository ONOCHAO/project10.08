import sys
import os
import subprocess
import re
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QTextEdit,
    QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox
)
from PyQt5.QtCore import Qt, QSettings
from PyQt5.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QFont

class PythonHighlighter(QSyntaxHighlighter):
    def __init__(self, parent=None):
        super(PythonHighlighter, self).__init__(parent)
        self.highlighting_rules = []

        # Ключевые слова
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

        # Строки
        string_format = QTextCharFormat()
        string_format.setForeground(QColor("#80cbc4"))
        self.highlighting_rules.append((re.compile(r'"[^"]*"'), string_format))
        self.highlighting_rules.append((re.compile(r"'[^']*'"), string_format))

        # Комментарии
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#757575"))
        comment_format.setFontItalic(True)
        self.highlighting_rules.append((re.compile(r"#.*"), comment_format))

    def highlightBlock(self, text):
        for pattern, fmt in self.highlighting_rules:
            for match in pattern.finditer(text):
                start, end = match.span()
                self.setFormat(start, end - start, fmt)

class FileEditor(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Файловый редактор")
        self.setFixedSize(800, 650)
        self.settings = QSettings("MyCompany", "FileEditor")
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
            QLineEdit, QTextEdit {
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
        self.initUI()
        self.load_recent_files()

    def initUI(self):
        self.filename_input = QLineEdit()
        self.filename_input.setPlaceholderText("Название файла (например, script.py)")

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

        open_btn = QPushButton("📂 Открыть")
        save_btn = QPushButton("💾 Сохранить")
        run_btn = QPushButton("▶ Запустить")
        clear_btn = QPushButton("🧹 Очистить")

        open_btn.clicked.connect(self.open_file)
        save_btn.clicked.connect(self.save_file)
        run_btn.clicked.connect(self.run_script)
        clear_btn.clicked.connect(self.clear_fields)

        top_buttons = QHBoxLayout()
        top_buttons.addWidget(open_btn)
        top_buttons.addWidget(save_btn)
        top_buttons.addWidget(run_btn)
        top_buttons.addWidget(clear_btn)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Файл:"))
        layout.addWidget(self.filename_input)
        layout.addLayout(top_buttons)
        layout.addWidget(QLabel("Последние файлы:"))
        layout.addWidget(self.recent_files_widget)
        layout.addWidget(QLabel("Редактирование:"))
        layout.addWidget(self.content_input)
        layout.addWidget(QLabel("Консольный вывод:"))
        layout.addWidget(self.console_output)

        self.setLayout(layout)

    def get_full_path(self):
        filename = self.filename_input.text().strip()
        return os.path.join(os.getcwd(), filename)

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
                self.filename_input.setText(os.path.basename(path))
                self.content_input.setPlainText(f.read())
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{str(e)}")

    def open_file(self):
        path = self.get_full_path()
        if not os.path.isfile(path):
            QMessageBox.warning(self, "Ошибка", "Файл не найден.")
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                self.content_input.setPlainText(f.read())
            self.add_to_recent(path)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{str(e)}")

    def save_file(self):
        path = self.get_full_path()
        content = self.content_input.toPlainText()
        if not path:
            QMessageBox.warning(self, "Ошибка", "Укажите название файла.")
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            QMessageBox.information(self, "Успех", "Файл сохранён.")
            self.add_to_recent(path)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл:\n{str(e)}")

    def run_script(self):
        script_path = self.get_full_path()
        if not os.path.isfile(script_path):
            QMessageBox.warning(self, "Ошибка", f"Файл не найден:\n{script_path}")
            return
        command = ["python", script_path]
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            self.console_output.setPlainText(result.stdout)
        except subprocess.CalledProcessError as e:
            self.console_output.setPlainText(f"Ошибка выполнения:\n{e.stderr}")

    def clear_fields(self):
        self.filename_input.clear()
        self.content_input.clear()
        self.console_output.clear()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FileEditor()
    window.show()
    sys.exit(app.exec_())
