import sys, os
from PyQt5.QtWidgets import QWidget, QApplication, QFileDialog, QMessageBox, QLineEdit, QPushButton, QVBoxLayout, QLabel
from PyQt5.uic import loadUi
from multiprocessing import Queue
from datetime import datetime

class HTMLConverter(QWidget):
    ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

    def __init__(self, queue):
        super().__init__()
        self.queue = queue
        self.file_path = None

        self.setWindowTitle("Upload Text to HTML")
        self.setGeometry(300, 300, 500, 150)

        self.label = QLabel("Select a text file to convert:")
        self.path_line_edit = QLineEdit()
        self.browse_btn = QPushButton("Browse")
        self.upload_btn = QPushButton("Upload & Convert")

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.path_line_edit)
        layout.addWidget(self.browse_btn)
        layout.addWidget(self.upload_btn)
        self.setLayout(layout)

        self.browse_btn.clicked.connect(self.browse)
        self.upload_btn.clicked.connect(self.upload_file)

    def browse(self):
        options = QFileDialog.Options()
        options |= QFileDialog.DontUseNativeDialog
        file, _ = QFileDialog.getOpenFileName(
            self,
            caption='Select file',
            directory='',
            filter="Text Files (*.txt)",
            options=options
        )
        if file:
            self.file_path = file
            self.path_line_edit.setText(file)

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
            QMessageBox.warning(self, "Error", "Fisierul nu exista!")
            return
        output_file = f"output_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        if self.text_to_html(self.file_path, output_file):
            QMessageBox.information(self, "Success", f"Fisier HTML creat: {output_file}")
            self.path_line_edit.clear()
        else:
            QMessageBox.warning(self, "Error", "Fisierul este gol!")

if __name__ == '__main__':
    q = Queue()
    app = QApplication(sys.argv)
    window = HTMLConverter(q)
    window.show()
    app.exec_()

    if not q.empty():
        print("Fisier trimis in coada:", q.get())