import sys, os
from PyQt5.QtWidgets import QWidget, QApplication, QFileDialog, QMessageBox, QLineEdit, QPushButton, QVBoxLayout, QLabel
from multiprocessing import Queue
from datetime import datetime

class HTMLConverter(QWidget):
    ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

    def __init__(self, queue):
        super().__init__()
        self.queue = queue
        self.file_path = None
        self.output_file = None  # va stoca fișierul HTML generat

        self.setWindowTitle("Upload Text to HTML")
        self.setGeometry(300, 300, 500, 200)

        self.label = QLabel("Select a text file to convert:")
        self.path_line_edit = QLineEdit()
        self.browse_btn = QPushButton("Browse")
        self.upload_btn = QPushButton("Upload & Convert")
        self.send_btn = QPushButton("Send to C program")

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.path_line_edit)
        layout.addWidget(self.browse_btn)
        layout.addWidget(self.upload_btn)
        layout.addWidget(self.send_btn)
        self.setLayout(layout)

        self.browse_btn.clicked.connect(self.browse)
        self.upload_btn.clicked.connect(self.upload_file)
        self.send_btn.clicked.connect(self.send_to_c)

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
            self.output_file = output_file  # salvăm fișierul pentru trimitere
            QMessageBox.information(self, "Success", f"Fisier HTML creat: {output_file}")
            self.path_line_edit.clear()
        else:
            QMessageBox.warning(self, "Error", "Fisierul este gol!")

    def send_to_c(self):
        if not self.output_file or not os.path.exists(self.output_file):
            QMessageBox.warning(self, "Error", "Nu exista fisier HTML de trimis!")
            return

        self.queue.put(self.output_file)
        QMessageBox.information(self, "Sent", f"Fisierul {self.output_file} a fost trimis catre C program.")

if __name__ == '__main__':
    q = Queue()
    app = QApplication(sys.argv)
    window = HTMLConverter(q)
    window.show()
    app.exec_()

    if not q.empty():
        print("Fisier trimis in coada:", q.get())