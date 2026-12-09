import sys
from PySide6.QtWidgets import QApplication
from app.application import create_window
from app.config import APP_NAME, APP_VERSION, STYLE

def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLE)
    window = create_window()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
