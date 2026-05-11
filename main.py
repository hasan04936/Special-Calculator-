import sys
import os
from PyQt6.QtWidgets import QApplication

from ui.main_window import CalculatorWindow
from database.db_handler import init_db  # Import the new database script


def main():
    # 1. Initialize the SQLite Database
    init_db()

    # 2. Start the App
    app = QApplication(sys.argv)

    # Load the CSS/QSS styling file
    style_path = os.path.join(os.path.dirname(__file__), "ui", "style.qss")
    try:
        with open(style_path, "r") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        print("Warning: style.qss not found. Running without custom styles.")

    window = CalculatorWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()