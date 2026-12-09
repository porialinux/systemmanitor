APP_NAME = "systemmanitor"
APP_VERSION = "0.2.0"
GITHUB_REPO = "porialinux/systemmanitor"
REFRESH_INTERVAL_MS = 2000

STYLE = """
QWidget { background: #080e16; color: #dce9f5; font-family: "Noto Sans", sans-serif; font-size: 12px; }
QMainWindow { background: #080e16; }
QTabWidget::pane { border: 1px solid #193345; border-radius: 12px; background: #0a131e; }
QTabBar::tab { background: #0c1723; color: #86a5ba; padding: 13px 17px; margin-right: 4px; border-top-left-radius: 8px; border-top-right-radius: 8px; }
QTabBar::tab:selected { background: #10372f; color: #45f4c1; border-bottom: 2px solid #00e6ae; }
QFrame#card { background: #0c1723; border: 1px solid #1a3548; border-radius: 14px; }
QLabel#brand { color: #35f2bc; font-size: 24px; font-weight: 800; }
QLabel#heading { color: #eff9ff; font-size: 23px; font-weight: 800; }
QLabel#section { color: #81dff1; font-size: 14px; font-weight: 700; }
QLabel#metric { color: #38f0bd; font-size: 27px; font-weight: 800; }
QLabel#muted, QLabel#status { color: #7797ac; }
QProgressBar { background: #1b2b3a; border: none; border-radius: 5px; min-height: 9px; max-height: 9px; }
QProgressBar::chunk { background: #18dbaa; border-radius: 5px; }
QPushButton { background: #10352f; color: #49f4c2; border: 1px solid #1b5a4a; border-radius: 8px; padding: 9px 14px; }
QPushButton:hover { background: #174b40; }
QLineEdit { background: #0c1723; border: 1px solid #244256; border-radius: 8px; padding: 9px; selection-background-color: #167d68; }
QTableWidget { background: #0b1520; alternate-background-color: #0e1c29; gridline-color: #1a3040; border: 1px solid #1a3548; border-radius: 8px; selection-background-color: #16483e; }
QHeaderView::section { background: #102332; color: #7edccf; padding: 9px; border: none; }
QScrollArea { border: none; }
"""
