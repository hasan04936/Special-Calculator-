from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea, QWidget, QFrame, QComboBox
from PyQt6.QtCore import Qt
from datetime import datetime

# Notice we are importing the new daily history and all dates
from database.db_handler import get_daily_history, get_all_dates


class HistoryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Daily Tally")
        self.setFixedSize(360, 520)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        # Header with title and Date Combo Box
        header = QHBoxLayout()
        title = QLabel("Daily Tally")
        title.setObjectName("PopupTitle")
        
        self.date_combo = QComboBox()
        self.date_combo.setObjectName("DateCombo")
        
        # Populate dates: prepend today's date if not in the DB yet
        today_str = datetime.now().strftime("%Y-%m-%d")
        all_dates = get_all_dates()
        if today_str not in all_dates:
            all_dates.insert(0, today_str)
        self.date_combo.addItems(all_dates)
        self.date_combo.setCurrentText(today_str)
        self.date_combo.currentTextChanged.connect(self.load_history)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.date_combo)
        layout.addLayout(header)

        # Place two total cards side-by-side outside the scroll area, permanently pinned to the top!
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

        # Scroll Area for calculation list
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")

        self.content_widget = QWidget()
        self.content_widget.setStyleSheet("background: transparent;")
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.content_layout.setContentsMargins(0, 0, 10, 0)
        self.content_layout.setSpacing(10)

        scroll.setWidget(self.content_widget)
        layout.addWidget(scroll)

        self.load_history()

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

    def load_history(self):
        # Clear existing layout children
        for i in reversed(range(self.content_layout.count())):
            widget = self.content_layout.itemAt(i).widget()
            if widget is not None:
                widget.setParent(None)

        selected_date = self.date_combo.currentText()
        if not selected_date:
            return

        history_data = get_daily_history(selected_date)

        # Calculate totals
        total_out = 0.0
        total_rtn = 0.0
        if history_data:
            for expr, res, ts in history_data:
                total_out += self.extract_out_sum(expr)
                total_rtn += self.extract_rtn_sum(expr)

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

        if not history_data:
            empty = QLabel("No calculations today.")
            empty.setObjectName("EmptyHistoryLabel")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.content_layout.addWidget(empty)
            return

        for expr, res, ts in history_data:
            item_frame = QFrame()
            item_frame.setObjectName("HistoryItem")
            item_layout = QVBoxLayout(item_frame)
            item_layout.setSpacing(2)

            time_label = QLabel(ts)
            time_label.setObjectName("TimeTxt")

            expr_label = QLabel(expr)
            expr_label.setObjectName("Expr")
            expr_label.setWordWrap(True)

            res_label = QLabel(res)
            res_label.setObjectName("Res")
            res_label.setAlignment(Qt.AlignmentFlag.AlignRight)

            item_layout.addWidget(time_label)
            item_layout.addWidget(expr_label)
            item_layout.addWidget(res_label)

            self.content_layout.addWidget(item_frame)