import sys, os
from PyQt5.QtWidgets import (
    QWidget, QApplication, QFileDialog, QMessageBox, QLineEdit,
    QPushButton, QVBoxLayout, QLabel, QTextBrowser, QDialog
)
from multiprocessing import Queue
from datetime import datetime

class HTMLConverter(QWidget):
    def __init__(self, queue):
        super().__init__()
        self.queue = queue
        self.file_path = None
        self.output_file = None

        self.setWindowTitle("Upload Text to HTML")
        self.setGeometry(300, 300, 500, 300)

        self.label = QLabel("Select a file to convert or preview:")
        self.path_line_edit = QLineEdit()
        self.browse_btn = QPushButton("Browse")
        self.upload_btn = QPushButton("Upload & Convert")
        self.send_btn = QPushButton("Send to C program")
        self.preview_btn = QPushButton("Preview HTML")

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.path_line_edit)
        layout.addWidget(self.browse_btn)
        layout.addWidget(self.upload_btn)
        layout.addWidget(self.send_btn)
        layout.addWidget(self.preview_btn)
        self.setLayout(layout)

        self.browse_btn.clicked.connect(self.browse)
        self.upload_btn.clicked.connect(self.upload_file)
        self.send_btn.clicked.connect(self.send_to_c)
        self.preview_btn.clicked.connect(self.preview_html)

    def browse(self):
        options = QFileDialog.Options()
        options |= QFileDialog.DontUseNativeDialog
        file, _ = QFileDialog.getOpenFileName(
            self,
            "Select file",
            "",
            "Text Files (*.txt);;HTML Files (*.html)",
            options=options
        )
        if file:
            self.file_path = file
            self.path_line_edit.setText(file)
            if file.lower().endswith(".html"):
                self.output_file = file
            else:
                self.output_file = None

    def text_to_html(self, file_path, output_path):
        with open(file_path, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]
        if not lines:
            return False
        html = "<html><body>\n"
        html += f"<h1>{lines[0]}</h1>\n"
        for line in lines[1:]:
            html += f"<p>{line}</p>\n"
        html += "</body></html>"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)
        return True

    def upload_file(self):
        if not self.file_path or not os.path.exists(self.file_path):
            QMessageBox.warning(self, "Error", "Fisierul nu exista")
            return
        if not self.file_path.lower().endswith(".txt"):
            QMessageBox.warning(self, "Error", "Selecteaza un fisier text (.txt) pentru conversie!")
            return
        output_file = f"output_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        if self.text_to_html(self.file_path, output_file):
            self.output_file = output_file
            QMessageBox.information(self, "Success", f"Fisier HTML creat: {output_file}")
            self.path_line_edit.clear()
        else:
            QMessageBox.warning(self, "Error", "Fisierul este gol")

    def send_to_c(self):
        if not self.output_file or not os.path.exists(self.output_file):
            QMessageBox.warning(self, "Error", "Nu exista fisier HTML de trimis")
            return
        self.queue.put(self.output_file)
        QMessageBox.information(self, "Sent", f"Fisierul {self.output_file} a fost trimis catre C program")

    def preview_html(self):
        if self.output_file and os.path.exists(self.output_file):
            with open(self.output_file, "r", encoding="utf-8") as f:
                html_content = f.read()
            dialog = QDialog(self)
            dialog.setWindowTitle(f"Preview: {os.path.basename(self.output_file)}")
            dialog.resize(600, 400)
            text_browser = QTextBrowser(dialog)
            text_browser.setHtml(html_content)
            layout = QVBoxLayout()
            layout.addWidget(text_browser)
            dialog.setLayout(layout)
            dialog.exec_()
        else:
            QMessageBox.warning(self, "Error", "Nu exista fisier HTML de previzualizat")

if __name__ == "__main__":
    q = Queue()
    app = QApplication(sys.argv)
    window = HTMLConverter(q)
    window.show()
    app.exec_()

    if not q.empty():
        print("Fisier trimis in coada:", q.get())