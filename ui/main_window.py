import os
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QGridLayout, QLabel, QPushButton, QSizePolicy, QFrame, QMenu)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon, QAction

from core.engine import CalculatorEngine
from core.calendar_utils import get_current_dates
from database.db_handler import save_calculation, get_setting, set_setting

# Import all of our custom pop-up windows
from ui.history_window import HistoryDialog
from ui.dialogs import TaxDialog, AboutDialog, FullHistoryDialog


class CalculatorWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Premium Calculator")
        self.setFixedSize(410, 750)

        self.engine = CalculatorEngine()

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

    def setup_top_bar(self):
        top_bar_layout = QHBoxLayout()
        top_bar_layout.setSpacing(12)

        # Menu Button
        self.menu_btn = QPushButton("≡")
        self.menu_btn.setObjectName("MenuBtn")
        self.menu_btn.setFixedSize(50, 50)
        self.menu_btn.clicked.connect(self.show_menu)

        # Central Date Badge
        date_badge = QFrame()
        date_badge.setObjectName("DateBadge")
        date_layout = QVBoxLayout(date_badge)
        date_layout.setContentsMargins(5, 8, 5, 8)
        date_layout.setSpacing(2)

        hijri_date, greg_date = get_current_dates()

        self.hijri_label = QLabel(hijri_date.replace('\n', ' · '))
        self.hijri_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hijri_label.setObjectName("HijriText")

        self.greg_label = QLabel(greg_date)
        self.greg_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.greg_label.setObjectName("GregText")

        date_layout.addWidget(self.hijri_label)
        date_layout.addWidget(self.greg_label)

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
            ('1', 3, 0, 1, 1), ('2', 3, 1, 1, 1), ('3', 3, 2, 1, 1), ('+', 3, 3, 2, 1),
            ('%', 4, 0, 1, 1), ('0', 4, 1, 1, 1), ('00', 4, 2, 1, 1),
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
            elif text in ['+TAX', '+OUT']:
                btn.setObjectName("GoldBtn")
            elif text in ['÷', 'x', '-', '+', '=']:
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

        about_action = QAction("ℹ️ About", self)
        about_action.triggered.connect(self.open_about)
        menu.addAction(about_action)

        # Display the menu directly under the button
        menu.exec(self.menu_btn.mapToGlobal(self.menu_btn.rect().bottomLeft()))

    def show_daily_history(self):
        """Opens the History Window pop-up for TODAY only."""
        dialog = HistoryDialog(self)
        dialog.exec()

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

        else:
            sub, main = self.engine.add_input(text)

        self.sub_display.setText(sub)
        self.main_display.setText(main)