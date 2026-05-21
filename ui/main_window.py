import os
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QGridLayout, QLabel, QPushButton, QSizePolicy, QFrame, QMenu, QSystemTrayIcon)
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QIcon, QAction

from core.engine import CalculatorEngine
from core.calendar_utils import get_current_dates
from database.db_handler import (save_calculation, get_setting, set_setting,
                                 get_pending_reminders, mark_reminder_fired)

# Import all of our custom pop-up windows
from ui.history_window import HistoryDialog
from ui.dialogs import TaxDialog, AboutDialog, FullHistoryDialog
from ui.reminders_window import RemindersDialog, ReminderAlertWindow


class CalculatorWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Premium Calculator")
        self.setFixedSize(410, 750)

        self.engine = CalculatorEngine()
        self.really_quit = False

        # Main App Background
        self.central_widget = QWidget()
        self.central_widget.setObjectName("AppBackground")
        self.setCentralWidget(self.central_widget)

        # Inner "Phone Frame" layout
        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(20, 25, 20, 25)
        self.central_widget.setLayout(self.main_layout)

        self.setup_top_bar()
        self.setup_display()
        self.setup_buttons()

        # Initialize System Tray Icon
        self.setup_tray_icon()

        # Background Reminder Checker QTimer (5 seconds)
        self.reminder_timer = QTimer(self)
        self.reminder_timer.timeout.connect(self.check_reminders)
        self.reminder_timer.start(5000)
        # Check instantly on startup
        self.check_reminders()

    def setup_top_bar(self):
        top_bar_layout = QHBoxLayout()
        top_bar_layout.setSpacing(12)

        # Menu Button
        self.menu_btn = QPushButton("≡")
        self.menu_btn.setObjectName("MenuBtn")
        self.menu_btn.setFixedSize(50, 50)
        self.menu_btn.clicked.connect(self.show_menu)

        # Central Date Badge Capsule
        date_badge = QFrame()
        date_badge.setObjectName("DateBadge")
        badge_h_layout = QHBoxLayout(date_badge)
        badge_h_layout.setContentsMargins(12, 6, 12, 6)
        badge_h_layout.setSpacing(8)

        # Moon Icon Container
        moon_icon = QLabel("🌙")
        moon_icon.setObjectName("MoonIcon")
        moon_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Date Text Container
        date_v_layout = QVBoxLayout()
        date_v_layout.setContentsMargins(0, 0, 0, 0)
        date_v_layout.setSpacing(1)

        hijri_date, greg_date = get_current_dates()

        hijri_parts = hijri_date.split('\n')
        if len(hijri_parts) == 2:
            hijri_display = f"{hijri_parts[0]} · {hijri_parts[1].title()}"
        else:
            hijri_display = hijri_date.replace('\n', ' · ').title()

        self.hijri_label = QLabel(hijri_display)
        self.hijri_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.hijri_label.setObjectName("HijriText")

        self.greg_label = QLabel(greg_date.title())
        self.greg_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.greg_label.setObjectName("GregText")

        date_v_layout.addWidget(self.hijri_label)
        date_v_layout.addWidget(self.greg_label)

        badge_h_layout.addWidget(moon_icon)
        badge_h_layout.addLayout(date_v_layout)

        # Bell Button for Reminders
        self.bell_btn = QPushButton("🔔")
        self.bell_btn.setObjectName("BellBtn")
        self.bell_btn.setFixedSize(50, 50)
        self.bell_btn.clicked.connect(self.show_reminders)

        # Tiny red dot overlay badge
        self.bell_badge = QLabel("●", self.bell_btn)
        self.bell_badge.setObjectName("BellBadge")
        self.bell_badge.move(34, 4)
        self.bell_badge.hide()

        # History Button with SVG Icon
        self.history_btn = QPushButton("")
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        icon_path = os.path.join(base_dir, "assets", "icons", "history.svg")
        self.history_btn.setIcon(QIcon(icon_path))
        self.history_btn.setIconSize(QSize(24, 24))
        self.history_btn.setObjectName("HistoryBtn")
        self.history_btn.setFixedSize(50, 50)

        # Connect to Today's History
        self.history_btn.clicked.connect(self.show_daily_history)

        top_bar_layout.addWidget(self.menu_btn)
        top_bar_layout.addWidget(date_badge, stretch=1)
        top_bar_layout.addWidget(self.bell_btn)
        top_bar_layout.addWidget(self.history_btn)

        self.main_layout.addLayout(top_bar_layout)

    def setup_display(self):
        self.sub_display = QLabel("")
        self.sub_display.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom)
        self.sub_display.setObjectName("SubDisplay")
        self.sub_display.setWordWrap(True)

        self.main_display = QLabel("0")
        self.main_display.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom)
        self.main_display.setObjectName("MainDisplay")

        display_container = QWidget()
        display_container.setObjectName("DisplayContainer")
        display_layout = QVBoxLayout(display_container)
        display_layout.setContentsMargins(15, 20, 15, 20)
        display_layout.setSpacing(5)

        display_layout.addWidget(self.sub_display)
        display_layout.addWidget(self.main_display)

        self.main_layout.addWidget(display_container, stretch=1)

    def setup_buttons(self):
        grid_layout = QGridLayout()
        grid_layout.setSpacing(12)

        button_config = [
            ('AC', 0, 0, 1, 1), ('⌫', 0, 1, 1, 1), ('+TAX', 0, 2, 1, 1), ('÷', 0, 3, 1, 1),
            ('7', 1, 0, 1, 1), ('8', 1, 1, 1, 1), ('9', 1, 2, 1, 1), ('x', 1, 3, 1, 1),
            ('4', 2, 0, 1, 1), ('5', 2, 1, 1, 1), ('6', 2, 2, 1, 1), ('-', 2, 3, 1, 1),
            ('1', 3, 0, 1, 1), ('2', 3, 1, 1, 1), ('3', 3, 2, 1, 1), ('+', 3, 3, 1, 1),
            ('%', 4, 0, 1, 1), ('0', 4, 1, 1, 1), ('00', 4, 2, 1, 1), ('- RTN', 4, 3, 1, 1),
            ('+OUT', 5, 0, 1, 1), ('.', 5, 1, 1, 1), ('=', 5, 2, 1, 2)
        ]

        for text, row, col, r_span, c_span in button_config:
            btn = QPushButton(text)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            btn.setMinimumSize(70, 75)

            if text == 'AC':
                btn.setObjectName("AcBtn")
            elif text == '⌫':
                btn.setObjectName("DelBtn")
            elif text == '+TAX':
                btn.setObjectName("TaxBtn")
            elif text == '+OUT':
                btn.setObjectName("OutBtn")
            elif text == '- RTN':
                btn.setObjectName("RtnBtn")
            elif text == '=':
                btn.setObjectName("EqualBtn")
            elif text == '+':
                btn.setObjectName("PlusBtn")
            elif text == 'x':
                btn.setObjectName("GreenHighlightBtn")
            elif text in ['÷', '-']:
                btn.setObjectName("GreenBtn")
            else:
                btn.setObjectName("WhiteBtn")

            btn.clicked.connect(lambda checked, t=text: self.on_button_click(t))
            grid_layout.addWidget(btn, row, col, r_span, c_span)

        self.main_layout.addLayout(grid_layout, stretch=2)

    # --- PHYSICAL KEYBOARD INTEGRATION ---
    def keyPressEvent(self, event):
        """Maps physical keyboard presses to the calculator buttons."""
        key = event.text()

        # Standard numbers and basic operators
        if key in ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '.', '+', '-']:
            self.on_button_click(key)

        # Map Asterisk to custom 'x'
        elif key == '*' or event.key() == Qt.Key.Key_Asterisk:
            self.on_button_click('x')

        # Map Slash to custom '÷'
        elif key == '/' or event.key() == Qt.Key.Key_Slash:
            self.on_button_click('÷')

        # Map Enter/Return to '='
        elif event.key() in [Qt.Key.Key_Enter, Qt.Key.Key_Return] or key == '=':
            self.on_button_click('=')

        # Map Backspace to '⌫'
        elif event.key() == Qt.Key.Key_Backspace:
            self.on_button_click('⌫')

        # Map Escape to 'AC'
        elif event.key() == Qt.Key.Key_Escape:
            self.on_button_click('AC')

        # Map Percentage
        elif key == '%':
            self.on_button_click('%')

    # --- MENU & POP-UP METHODS ---
    def show_menu(self):
        """Builds and shows the dropdown menu below the ≡ button."""
        menu = QMenu(self)

        hist_action = QAction("📁 Ledger & Export", self)
        hist_action.triggered.connect(self.show_full_history)
        menu.addAction(hist_action)

        tax_action = QAction("⚙️ Tax Settings", self)
        tax_action.triggered.connect(self.open_tax_settings)
        menu.addAction(tax_action)

        # Run on Startup Toggle
        startup_action = QAction("🚀 Run on Startup", self, checkable=True)
        is_startup = get_setting("run_on_startup", "0") == "1"
        startup_action.setChecked(is_startup)
        startup_action.triggered.connect(self.toggle_startup)
        menu.addAction(startup_action)

        about_action = QAction("ℹ️ About", self)
        about_action.triggered.connect(self.open_about)
        menu.addAction(about_action)

        # Display the menu directly under the button
        menu.exec(self.menu_btn.mapToGlobal(self.menu_btn.rect().bottomLeft()))

    def toggle_startup(self, checked):
        """Adds or removes the app from Windows Registry Startup to allow background run."""
        import sys
        import winreg
        
        # Save setting in Database
        set_setting("run_on_startup", "1" if checked else "0")
        
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        app_name = "PremiumCalculator"
        
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE)
            if checked:
                # If running as a compiled exe
                if getattr(sys, 'frozen', False):
                    exe_path = sys.executable
                    cmd = f'"{exe_path}" --minimized'
                else:
                    # Dev mode path
                    exe_path = os.path.abspath(sys.argv[0])
                    cmd = f'python "{exe_path}" --minimized'
                winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(key, app_name)
                except FileNotFoundError:
                    pass
            winreg.CloseKey(key)
        except Exception as e:
            print("Failed to modify startup registry:", e)

    def show_daily_history(self):
        """Opens the History Window pop-up for TODAY only."""
        dialog = HistoryDialog(self)
        dialog.exec()

    def show_reminders(self):
        """Opens the Reminders Window dialog."""
        dialog = RemindersDialog(self)
        dialog.exec()

    def setup_tray_icon(self):
        """Creates the system tray icon, menu actions, and bindings."""
        self.tray_icon = QSystemTrayIcon(self)
        
        # Load the application icon asset
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        icon_path = os.path.join(base_dir, "assets", "icons", "app_icon.ico")
        self.tray_icon.setIcon(QIcon(icon_path))
        
        # Create tray context menu
        tray_menu = QMenu()
        
        show_action = QAction("Show Calculator", self)
        show_action.triggered.connect(self.show_normal)
        
        reminders_action = QAction("Reminders & Alerts", self)
        reminders_action.triggered.connect(self.show_reminders)
        
        # Run on Startup Toggle
        startup_action = QAction("Run on Startup", self, checkable=True)
        is_startup = get_setting("run_on_startup", "0") == "1"
        startup_action.setChecked(is_startup)
        startup_action.triggered.connect(self.toggle_startup)
        
        exit_action = QAction("Exit App", self)
        exit_action.triggered.connect(self.quit_app)
        
        tray_menu.addAction(show_action)
        tray_menu.addAction(reminders_action)
        tray_menu.addAction(startup_action)
        tray_menu.addSeparator()
        tray_menu.addAction(exit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()
        
        # Double click standard restore binding
        self.tray_icon.activated.connect(self.tray_activated)

    def tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_normal()

    def show_normal(self):
        self.showNormal()
        self.activateWindow()

    def quit_app(self):
        self.really_quit = True
        QApplication.quit()

    def closeEvent(self, event):
        """Overrides the close button to minimize the window to system tray."""
        if not self.really_quit:
            event.ignore()
            self.hide()
            # Show a helpful system tray balloon tip
            self.tray_icon.showMessage(
                "Premium Calculator",
                "Calculator is running in the background to handle scheduled reminders.",
                QSystemTrayIcon.MessageIcon.Information,
                3000
            )
        else:
            event.accept()

    def check_reminders(self):
        """Timer callback that checks for pending reminders that are due."""
        from datetime import datetime
        now = datetime.now()
        current_date = now.strftime("%Y-%m-%d")
        current_time = now.strftime("%H:%M")

        pending = get_pending_reminders()
        
        # Dynamic bell notification badge dot
        if pending:
            self.bell_badge.show()
        else:
            self.bell_badge.hide()

        for r_id, note, r_date, r_time in pending:
            # Check if reminder date/time is due
            if r_date < current_date or (r_date == current_date and r_time <= current_time):
                # Mark as fired in DB first to prevent duplicate alerts
                mark_reminder_fired(r_id)
                
                # Proactively trigger a native Windows Toast notification balloon!
                self.tray_icon.showMessage(
                    "Reminder Alert!",
                    note,
                    QSystemTrayIcon.MessageIcon.Information,
                    8000
                )
                
                # Display standard graphical alarm alert popup window
                alert = ReminderAlertWindow(note, self)
                alert.exec()

    def show_full_history(self):
        """Opens the full Ledger & Export window."""
        dialog = FullHistoryDialog(self)
        dialog.exec()

    def open_tax_settings(self):
        """Opens the custom tax settings pop-up."""
        current_tax = get_setting("tax_rate", "15.0")
        dialog = TaxDialog(self, current_tax)
        if dialog.exec():  # If the user clicks Save
            set_setting("tax_rate", dialog.new_tax)
            self.sub_display.setText(f"Default Tax set to {dialog.new_tax}%")

    def open_about(self):
        """Opens the custom About app pop-up."""
        dialog = AboutDialog(self)
        dialog.exec()

    # --- CALCULATION ROUTING ---
    def on_button_click(self, text):
        if text == 'AC':
            sub, main = self.engine.clear()
        elif text == '⌫':
            sub, main = self.engine.backspace()
        elif text == '=':
            current_tax = float(get_setting("tax_rate", "15.0"))
            main, sub = self.engine.calculate(tax_rate=current_tax)
            save_calculation(sub, main)

        # --- THE FIX: Instantly apply tax and calculate the result! ---
        elif text == '+TAX':
            self.engine.add_input('+TAX')  # Add the tag to the history string
            current_tax = float(get_setting("tax_rate", "15.0"))
            main, sub = self.engine.calculate(tax_rate=current_tax)  # Calculate instantly
            save_calculation(sub, main)  # Save it to the database instantly

        elif text == '+OUT':
            sub, main = self.engine.add_input('+OUT')

        elif text == '- RTN':
            sub, main = self.engine.add_input('-RTN')

        else:
            sub, main = self.engine.add_input(text)

        self.sub_display.setText(sub)
        self.main_display.setText(main)