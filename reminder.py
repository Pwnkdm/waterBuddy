import os
from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtCore import QUrl
import settings

class ReminderManager(QObject):
    show_popup_signal = Signal()

    def __init__(self):
        super().__init__()
        self.config = settings.load_settings()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.on_timeout)
        
        # Setup sound
        self.sound = QSoundEffect(self)
        sound_path = os.path.join(os.path.dirname(__file__), "assets", "notification.wav")
        if os.path.exists(sound_path):
            self.sound.setSource(QUrl.fromLocalFile(sound_path))

    def start(self):
        if not self.config.get("is_paused", False):
            self.schedule_next(self.config.get("reminder_interval_min", 30))

    def schedule_next(self, minutes):
        self.timer.stop()
        msecs = minutes * 60 * 1000
        # Check if pause state is active
        self.config = settings.load_settings()
        if not self.config.get("is_paused", False):
            self.timer.start(msecs)

    def on_timeout(self):
        self.timer.stop()
        if not self.config.get("is_paused", False):
            if self.sound.source().isValid():
                self.sound.play()
            self.show_popup_signal.emit()

    def handle_yes(self):
        interval = self.config.get("reminder_interval_min", 30)
        self.schedule_next(interval)

    def handle_skip(self):
        interval = self.config.get("skip_interval_min", 5)
        self.schedule_next(interval)

    def set_interval(self, minutes):
        self.config["reminder_interval_min"] = minutes
        settings.save_settings(self.config)
        self.schedule_next(minutes)

    def toggle_pause(self, paused):
        self.config["is_paused"] = paused
        settings.save_settings(self.config)
        if paused:
            self.timer.stop()
        else:
            self.schedule_next(self.config.get("reminder_interval_min", 30))
