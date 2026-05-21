import sys
import os
from PyQt6.QtWidgets import QApplication

from ui.main_window import CalculatorWindow
from database.db_handler import init_db  # Import the new database script


def check_installation():
    # Only enforce this registry check when compiled as a packaged binary (PyInstaller EXE)
    # This allows you to run, test, and debug the raw code locally in VSCode/PyCharm without any issues!
    if not getattr(sys, 'frozen', False):
        return True

    import winreg
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\PremiumCalculator", 0, winreg.KEY_READ)
        value, _ = winreg.QueryValueEx(key, "Installed")
        winreg.CloseKey(key)
        if value == "1":
            return True
    except Exception:
        pass
    return False


def main():
    # 1. Initialize the SQLite Database
    init_db()

    # 2. Start the App
    app = QApplication(sys.argv)

    # 3. Check for official installation lock
    if not check_installation():
        from PyQt6.QtWidgets import QMessageBox
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setWindowTitle("Verification Failed")
        msg.setText("Unauthorized Execution Detected")
        msg.setInformativeText("This application must be installed using the official installer.\nDirect execution of copied files is not permitted.")
        msg.exec()
        sys.exit(1)

    # Load the CSS/QSS styling file
    style_path = os.path.join(os.path.dirname(__file__), "ui", "style.qss")
    try:
        with open(style_path, "r") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        print("Warning: style.qss not found. Running without custom styles.")

    window = CalculatorWindow()
    
    # Support launching the app minimized to system tray (e.g. on Windows startup)
    if "--minimized" not in sys.argv and "-m" not in sys.argv:
        window.show()
    else:
        print("Premium Calculator: Initialized in background system tray.")

    sys.exit(app.exec())


if __name__ == "__main__":
    main()