from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QLineEdit, QComboBox, QScrollArea, QWidget, QFrame, QFileDialog)
from PyQt6.QtCore import Qt
from database.db_handler import get_all_dates, get_daily_history, export_history_to_csv


class TaxDialog(QDialog):
    def __init__(self, parent=None, current_tax="15.0"):
        super().__init__(parent)
        self.setWindowTitle("Tax Settings")
        self.setFixedSize(300, 200)
        self.new_tax = current_tax

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)

        title = QLabel("Set Default Tax (%)")
        title.setObjectName("PopupTitle")

        self.input_field = QLineEdit(str(current_tax))
        self.input_field.setObjectName("TaxInput")
        self.input_field.setAlignment(Qt.AlignmentFlag.AlignCenter)

        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.setObjectName("PopupBtn")
        save_btn.clicked.connect(self.save_and_close)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("PopupCancelBtn")
        cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)

        layout.addWidget(title)
        layout.addWidget(self.input_field)
        layout.addLayout(btn_layout)

    def save_and_close(self):
        try:
            self.new_tax = float(self.input_field.text())
            self.accept()
        except ValueError:
            self.input_field.setText("Invalid Number")


class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("About")
        self.setFixedSize(320, 220)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Premium Calculator")
        title.setObjectName("PopupTitle")

        desc = QLabel(
            "Version 1.0\n\nA Customized Calculator with multiple options by KK GROUP LTD ")
        desc.setWordWrap(True)
        desc.setObjectName("PopupDesc")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)

        close_btn = QPushButton("Close")
        close_btn.setObjectName("PopupBtn")
        close_btn.clicked.connect(self.accept)

        layout.addWidget(title)
        layout.addWidget(desc)
        layout.addWidget(close_btn)


class FullHistoryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Ledger & Export")
        self.setFixedSize(380, 550)

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # Top Bar
        header = QHBoxLayout()
        title = QLabel("Ledger Data")
        title.setObjectName("PopupTitle")

        self.date_combo = QComboBox()
        self.date_combo.setObjectName("DateCombo")
        self.date_combo.addItems(get_all_dates())
        self.date_combo.currentTextChanged.connect(self.load_data)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.date_combo)
        layout.addLayout(header)

        # Place double total cards side-by-side outside the scroll area, permanently pinned to the top!
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(10)

        # 1. +OUT Card (Orange Gold)
        self.total_card = QFrame()
        self.total_card.setObjectName("DailyTotalCard")
        total_layout = QVBoxLayout(self.total_card)
        total_layout.setContentsMargins(12, 10, 12, 10)
        total_layout.setSpacing(2)

        self.total_lbl = QLabel("DAILY +OUT")
        self.total_lbl.setObjectName("DailyTotalLabel")
        self.total_val = QLabel("0")
        self.total_val.setObjectName("DailyTotalVal")
        self.total_val.setAlignment(Qt.AlignmentFlag.AlignRight)

        total_layout.addWidget(self.total_lbl)
        total_layout.addWidget(self.total_val)

        # 2. -RTN Card (Crimson Red)
        self.rtn_card = QFrame()
        self.rtn_card.setObjectName("DailyRtnCard")
        rtn_layout = QVBoxLayout(self.rtn_card)
        rtn_layout.setContentsMargins(12, 10, 12, 10)
        rtn_layout.setSpacing(2)

        self.rtn_lbl = QLabel("DAILY -RTN")
        self.rtn_lbl.setObjectName("DailyRtnLabel")
        self.rtn_val = QLabel("0")
        self.rtn_val.setObjectName("DailyRtnVal")
        self.rtn_val.setAlignment(Qt.AlignmentFlag.AlignRight)

        rtn_layout.addWidget(self.rtn_lbl)
        rtn_layout.addWidget(self.rtn_val)

        stats_layout.addWidget(self.total_card, stretch=1)
        stats_layout.addWidget(self.rtn_card, stretch=1)
        layout.addLayout(stats_layout)

        # Scroll Area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("background: transparent;")
        self.content_widget = QWidget()
        self.content_widget.setStyleSheet("background: transparent;")
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.content_layout.setSpacing(10)
        self.scroll.setWidget(self.content_widget)
        layout.addWidget(self.scroll)

        # Export Button
        export_btn = QPushButton("Export All to CSV / Excel")
        export_btn.setObjectName("PopupBtn")
        export_btn.setFixedHeight(50)
        export_btn.clicked.connect(self.export_data)
        layout.addWidget(export_btn)

        self.load_data()

    def extract_out_sum(self, history_str):
        """Helper to parse the total out amount from the history expression string."""
        import re
        match = re.search(r'([0-9.,]+)\s*\'Out\'', history_str)
        if match:
            val_str = match.group(1).replace(',', '')
            try:
                return float(val_str)
            except ValueError:
                return 0.0
        return 0.0

    def extract_rtn_sum(self, history_str):
        """Helper to parse the total rtn amount from the history expression string."""
        import re
        match = re.search(r'([0-9.,]+)\s*\'RTN\'', history_str)
        if match:
            val_str = match.group(1).replace(',', '')
            try:
                return float(val_str)
            except ValueError:
                return 0.0
        return 0.0

    def load_data(self):
        # Clear existing
        for i in reversed(range(self.content_layout.count())):
            widget = self.content_layout.itemAt(i).widget()
            if widget is not None:
                widget.setParent(None)

        selected_date = self.date_combo.currentText()
        if not selected_date: return

        # Calculate totals for selected date
        history_data = get_daily_history(selected_date)
        total_out = sum(self.extract_out_sum(expr) for expr, res, ts in history_data)
        total_rtn = sum(self.extract_rtn_sum(expr) for expr, res, ts in history_data)

        # Update the pinned total card at the top
        if total_out.is_integer():
            total_val_str = f"{int(total_out):,}"
        else:
            total_val_str = f"{total_out:,.2f}".rstrip('0').rstrip('.')

        if total_rtn.is_integer():
            rtn_val_str = f"{int(total_rtn):,}"
        else:
            rtn_val_str = f"{total_rtn:,.2f}".rstrip('0').rstrip('.')

        self.total_val.setText(total_val_str)
        self.rtn_val.setText(rtn_val_str)

        for expr, res, ts in history_data:
            frame = QFrame()
            frame.setObjectName("HistoryItem")
            l = QVBoxLayout(frame)
            time_lbl = QLabel(ts)
            time_lbl.setObjectName("TimeTxt")
            exp_lbl = QLabel(expr)
            exp_lbl.setObjectName("Expr")
            res_lbl = QLabel(res)
            res_lbl.setObjectName("Res")
            res_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
            l.addWidget(time_lbl)
            l.addWidget(exp_lbl)
            l.addWidget(res_lbl)
            self.content_layout.addWidget(frame)

    def export_data(self):
        filepath, _ = QFileDialog.getSaveFileName(self, "Save Ledger", "", "CSV Files (*.csv)")
        if filepath:
            export_history_to_csv(filepath)
            self.accept()