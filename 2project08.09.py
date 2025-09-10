import sys
import os
import subprocess
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QTextEdit,
    QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox
)

class FileEditor(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Файловый редактор")
        self.setFixedSize(500, 400)
        self.initUI()

    def initUI(self):
        self.filename_input = QLineEdit()
        self.filename_input.setPlaceholderText("Введите название файла (например, note.txt)")

        self.directory_input = QLineEdit()
        self.directory_input.setPlaceholderText("Введите путь к директории")

        self.content_input = QTextEdit()
        self.content_input.setPlaceholderText("Введите содержимое файла")

        self.run_button = QPushButton("Запустить скрипт")
        self.run_button.clicked.connect(self.on_button_click)

        open_btn = QPushButton("Открыть файл")
        save_btn = QPushButton("Сохранить файл")
        clear_btn = QPushButton("Удалить всё")

        open_btn.clicked.connect(self.open_file)
        save_btn.clicked.connect(self.save_file)
        clear_btn.clicked.connect(self.clear_fields)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Название файла:"))
        layout.addWidget(self.filename_input)
        layout.addWidget(QLabel("Директория:"))
        layout.addWidget(self.directory_input)
        layout.addWidget(QLabel("Содержимое файла:"))
        layout.addWidget(self.content_input)
        layout.addWidget(self.run_button)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(open_btn)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(clear_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def get_full_path(self):
        filename = self.filename_input.text().strip()
        directory = self.directory_input.text().strip()
        return os.path.join(directory, filename)

    def on_button_click(self):
        filename = self.filename_input.text().strip()
        directory = self.directory_input.text().strip()
        script_path = os.path.join(directory, filename)

        if not os.path.isfile(script_path):
            QMessageBox.warning(self, "Ошибка", f"Файл не найден:\n{script_path}")
            return
        command = ["python", script_path]
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            QMessageBox.information(self, "Результат", result.stdout)
        except subprocess.CalledProcessError as e:
            QMessageBox.critical(self, "Ошибка", f"Команда завершилась с ошибкой:\n{e.stderr}")



    def open_file(self):
        path = self.get_full_path()
        if not os.path.isfile(path):
            QMessageBox.warning(self, "Ошибка", "Файл не найден.")
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
                self.content_input.setPlainText(content)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть файл:\n{str(e)}")

    def save_file(self):
        path = self.get_full_path()
        content = self.content_input.toPlainText()
        if not path:
            QMessageBox.warning(self, "Ошибка", "Укажите путь к файлу.")
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            QMessageBox.information(self, "Успех", "Файл успешно сохранён.")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл:\n{str(e)}")

    def clear_fields(self):
        self.filename_input.clear()
        self.directory_input.clear()
        self.content_input.clear()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FileEditor()
    window.show()
    sys.exit(app.exec_())
