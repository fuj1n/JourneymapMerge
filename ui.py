import os
import sys

import journeymap_merge

from PySide2 import QtCore, QtGui, QtWidgets

class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        layout = QtWidgets.QVBoxLayout()
        widget = QtWidgets.QWidget()
        widget.setLayout(layout)
        self.setCentralWidget(widget)

        self.setWindowTitle("JourneyMap Merge Tool")
        self.setFixedSize(800, 650)

        instruction = QtWidgets.QLabel("Drag the original folder into the left, drag either a folder or a zip into the right.\nWarning: The contents of the original folder will be overwritten.")
        layout.addWidget(instruction)

        horizontal = QtWidgets.QHBoxLayout()
        layout.addLayout(horizontal)

        self.original_drop = DropWidget("Original Folder", accept_files=False)
        self.overlay_drop = DropWidget("Overlay Folder/Zip", accept_files=".zip")
        horizontal.addWidget(self.original_drop)
        horizontal.addWidget(self.overlay_drop)
        self.original_drop.setFixedSize(350, 500)
        self.overlay_drop.setFixedSize(350, 500)

        self.merge_waypoints = QtWidgets.QCheckBox("Merge waypoints")
        self.merge_waypoints.setChecked(True)
        layout.addWidget(self.merge_waypoints)

        submit = QtWidgets.QPushButton("Merge")
        submit.clicked.connect(self.merge)
        layout.addWidget(submit)

        layout.addStretch()

    def merge(self):
        if not self.original_drop.path or not os.path.isdir(self.original_drop.path):
            QtWidgets.QMessageBox.error(self, "Error", "The original folder does not exist.")
            return

        if not self.overlay_drop.path or (not os.path.isdir(self.overlay_drop.path) and (not os.path.isfile(self.overlay_drop.path) and not self.overlay_drop.path.endswith(".zip"))):
            QtWidgets.QMessageBox.error(self, "Error", "The overlay folder/zip does not exist.")
            return

        try:
            journeymap_merge.merge(self.original_drop.path, self.overlay_drop.path, do_waypoints=self.merge_waypoints.isChecked())
            QtWidgets.QMessageBox.information(self, "Success", "Merge completed successfully.")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"An error occurred during merging:\n{str(e)}")


class DropWidget(QtWidgets.QWidget):
    def __init__(self, title, accept_files):
        super().__init__()

        palette = QtGui.QPalette()
        palette.setColor(QtGui.QPalette.Window, QtGui.QColor(30, 30, 30))
        self.setAutoFillBackground(True)
        self.setPalette(palette)

        self.accept_files = accept_files

        layout = QtWidgets.QVBoxLayout()
        layout.addStretch()
        self.setLayout(layout)

        title = QtWidgets.QLabel(title)
        layout.addWidget(title)
        title.setAlignment(QtCore.Qt.AlignCenter)

        self.label = QtWidgets.QLabel("Drop here")
        self.label.setAlignment(QtCore.Qt.AlignCenter)
        self.label.setWordWrap(True)
        layout.addWidget(self.label)
        layout.addStretch()

        self.path = None

        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls:
            local_file = event.mimeData().urls()[0].toLocalFile()
            if os.path.isdir(local_file) or (self.accept_files and local_file.endswith(self.accept_files)):
                event.accept()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            self.label.setText(path)
            self.path = path
            event.accept()

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    app.setStyle(QtWidgets.QStyleFactory.create("Fusion"))
    palette = QtGui.QPalette()
    palette.setColor(QtGui.QPalette.Window, QtGui.QColor(53, 53, 53))
    palette.setColor(QtGui.QPalette.Button, QtGui.QColor(53, 53, 53))
    palette.setColor(QtGui.QPalette.Highlight, QtGui.QColor(142, 45, 197))
    palette.setColor(QtGui.QPalette.ButtonText, QtGui.QColor(255, 255, 255))
    palette.setColor(QtGui.QPalette.WindowText, QtGui.QColor(255, 255, 255))
    app.setPalette(palette)

    window = MainWindow()
    window.show()
    sys.exit(app.exec_())