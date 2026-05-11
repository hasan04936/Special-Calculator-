from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QScrollArea, QWidget, QFrame
from PyQt6.QtCore import Qt
from datetime import datetime

# Notice we are importing the new daily history function
from database.db_handler import get_daily_history


class HistoryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Today's History")
        self.setFixedSize(350, 500)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("Today's Tally")
        title.setObjectName("PopupTitle")
        layout.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")

        self.content_widget = QWidget()
        self.content_widget.setStyleSheet("background: transparent;")
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.content_layout.setContentsMargins(0, 0, 10, 0)

        scroll.setWidget(self.content_widget)
        layout.addWidget(scroll)

        self.load_history()

    def load_history(self):
        # Fetch ONLY today's data!
        today = datetime.now().strftime("%Y-%m-%d")
        history_data = get_daily_history(today)

        if not history_data:
            empty = QLabel("No calculations today.")
            empty.setStyleSheet("color: rgba(26,26,34,0.4); font-size: 15px; margin-top: 30px;")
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