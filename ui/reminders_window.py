import sys
import winsound
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QLineEdit, QDateEdit, QTimeEdit, QScrollArea, QWidget, QFrame)
from PyQt6.QtCore import Qt, QDate, QTime
from database.db_handler import get_all_reminders, add_reminder, delete_reminder


class RemindersDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Reminders & Alerts")
        self.setFixedSize(380, 550)

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(15)

        # Header Title
        title_layout = QHBoxLayout()
        title = QLabel("Reminders")
        title.setObjectName("PopupTitle")
        title_layout.addWidget(title)
        
        title_layout.addStretch()
        self.layout.addLayout(title_layout)

        # Scroll Area for reminders list
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("background: transparent;")

        self.content_widget = QWidget()
        self.content_widget.setStyleSheet("background: transparent;")
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.content_layout.setContentsMargins(0, 0, 5, 0)
        self.content_layout.setSpacing(10)

        self.scroll.setWidget(self.content_widget)
        self.layout.addWidget(self.scroll)

        # Bottom Add Button
        add_btn = QPushButton("+ Add Reminder")
        add_btn.setObjectName("GoldBtn")
        add_btn.setFixedHeight(50)
        add_btn.clicked.connect(self.open_add_dialog)
        self.layout.addWidget(add_btn)

        self.load_reminders()

    def load_reminders(self):
        # Clear existing layout children
        for i in reversed(range(self.content_layout.count())):
            widget = self.content_layout.itemAt(i).widget()
            if widget is not None:
                widget.setParent(None)

        reminders = get_all_reminders()

        if not reminders:
            empty = QLabel("No reminders set.\nClick below to add a reminder!")
            empty.setObjectName("PopupDesc")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet("color: rgba(26, 26, 34, 0.5); font-size: 15px; margin-top: 50px; line-height: 22px;")
            self.content_layout.addWidget(empty)
            return

        for r_id, note, r_date, r_time, status in reminders:
            card = QFrame()
            card.setObjectName("ReminderItem")
            card_layout = QHBoxLayout(card)
            card_layout.setContentsMargins(12, 12, 12, 12)
            card_layout.setSpacing(10)

            # Left side containing text details
            text_layout = QVBoxLayout()
            text_layout.setSpacing(3)

            # Format Date and Time for elegant display
            try:
                qdate = QDate.fromString(r_date, "yyyy-MM-dd")
                formatted_date = qdate.toString("MMM d, yyyy")
            except Exception:
                formatted_date = r_date

            try:
                qtime = QTime.fromString(r_time, "HH:mm")
                formatted_time = qtime.toString("h:mm AP")
            except Exception:
                formatted_time = r_time

            note_lbl = QLabel(note)
            note_lbl.setObjectName("ReminderNoteText")
            note_lbl.setWordWrap(True)

            datetime_lbl = QLabel(f"📅 {formatted_date}  ·  ⏰ {formatted_time}")
            datetime_lbl.setObjectName("ReminderDateTimeText")

            text_layout.addWidget(note_lbl)
            text_layout.addWidget(datetime_lbl)

            card_layout.addLayout(text_layout, stretch=1)

            # Right side containing Status Badge & Delete button
            right_layout = QVBoxLayout()
            right_layout.setSpacing(8)
            right_layout.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

            badge = QLabel(status.upper())
            if status == "pending":
                badge.setObjectName("StatusBadgePending")
            else:
                badge.setObjectName("StatusBadgeFired")
            badge.setAlignment(Qt.AlignmentFlag.AlignCenter)

            del_btn = QPushButton("🗑️")
            del_btn.setObjectName("ReminderDeleteBtn")
            del_btn.setFixedSize(30, 30)
            del_btn.clicked.connect(lambda checked, rid=r_id: self.delete_clicked(rid))

            right_layout.addWidget(badge)
            right_layout.addWidget(del_btn)

            card_layout.addLayout(right_layout)
            self.content_layout.addWidget(card)

    def open_add_dialog(self):
        dialog = AddReminderDialog(self)
        if dialog.exec():
            self.load_reminders()
            # If main window is running a check, it will fetch new reminders immediately
            if self.parent() and hasattr(self.parent(), "check_reminders"):
                self.parent().check_reminders()

    def delete_clicked(self, reminder_id):
        delete_reminder(reminder_id)
        self.load_reminders()


class AddReminderDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Reminder")
        self.setFixedSize(360, 480)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        title = QLabel("New Reminder")
        title.setObjectName("PopupTitle")
        layout.addWidget(title)

        # Note Memo Input
        layout.addWidget(QLabel("Note / Reminder Message:"))
        self.note_input = QLineEdit()
        self.note_input.setObjectName("ReminderInput")
        self.note_input.setPlaceholderText("Enter note...")
        layout.addWidget(self.note_input)

        # Date Input
        layout.addWidget(QLabel("Select Date:"))
        self.date_input = QDateEdit()
        self.date_input.setObjectName("ReminderDateTimeEdit")
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        layout.addWidget(self.date_input)

        # Time Input
        layout.addWidget(QLabel("Select Time:"))
        self.time_input = QTimeEdit()
        self.time_input.setObjectName("ReminderDateTimeEdit")
        self.time_input.setTime(QTime.currentTime().addSecs(60))  # Default 1 minute in the future
        layout.addWidget(self.time_input)

        # Button Layout
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.setContentsMargins(0, 10, 0, 0)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("PopupCancelBtn")
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Save")
        save_btn.setObjectName("PopupBtn")
        save_btn.clicked.connect(self.save_reminder)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def save_reminder(self):
        note = self.note_input.text().strip()
        if not note:
            self.note_input.setPlaceholderText("Note cannot be empty!")
            return

        date_str = self.date_input.date().toString("yyyy-MM-dd")
        time_str = self.time_input.time().toString("HH:mm")

        add_reminder(note, date_str, time_str)
        self.accept()


class ReminderAlertWindow(QDialog):
    """An elegant visual alarm popup that rings and displays the reminder note."""
    def __init__(self, note, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Reminder Alert!")
        self.setFixedSize(360, 280)
        # Keeps popup on top of all windows
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Dialog)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Alarm icon and header
        icon_lbl = QLabel("🔔")
        icon_lbl.setStyleSheet("font-size: 38px; margin-bottom: 2px;")
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_lbl)

        header = QLabel("REMINDER ALERT")
        header.setObjectName("AlertHeaderText")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)

        # The message note
        self.note_lbl = QLabel(note)
        self.note_lbl.setObjectName("AlertNoteText")
        self.note_lbl.setWordWrap(True)
        self.note_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.note_lbl)

        # OK / Dismiss Button
        ok_btn = QPushButton("Got It")
        ok_btn.setObjectName("PopupBtn")
        ok_btn.setFixedHeight(45)
        ok_btn.clicked.connect(self.accept)
        layout.addWidget(ok_btn)

        # Sound notification: triggers a premium arpeggio chime asynchronously on a background thread
        try:
            import threading
            import time
            def play_sound():
                try:
                    # Look for premium native Windows chimes first!
                    wav_paths = [
                        r"C:\Windows\Media\Windows Notification.wav",
                        r"C:\Windows\Media\notify.wav",
                        r"C:\Windows\Media\chimes.wav",
                    ]
                    for path in wav_paths:
                        if os.path.exists(path):
                            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
                            return
                    
                    # Fallback to an elegant C-Major melodic chime arpeggio using winsound.Beep
                    winsound.Beep(523, 100) # C5
                    time.sleep(0.03)
                    winsound.Beep(659, 100) # E5
                    time.sleep(0.03)
                    winsound.Beep(784, 100) # G5
                    time.sleep(0.03)
                    winsound.Beep(1047, 250) # C6
                except Exception as ex:
                    # Fallback to standard alias
                    winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC)
            
            threading.Thread(target=play_sound, daemon=True).start()
        except Exception as e:
            print("Audio error:", e)
