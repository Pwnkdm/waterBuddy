import os
import sys
import ctypes
import random
from ctypes.wintypes import HWND
from ctypes import c_int
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QSystemTrayIcon, QMenu, QApplication, QGraphicsDropShadowEffect, QInputDialog, QGraphicsOpacityEffect
)
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve, QRect, QTimer, QUrl, QSize
from PySide6.QtGui import QIcon, QColor, QFont, QAction, QPixmap, QMovie
from PySide6.QtMultimedia import QSoundEffect

def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

def apply_mica(hwnd):
    try:
        DWMWA_USE_IMMERSIVE_DARK_MODE = 20
        DWMWA_SYSTEMBACKDROP_TYPE = 38
        DWMSBT_MICA = 2
        
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            HWND(int(hwnd)), DWMWA_USE_IMMERSIVE_DARK_MODE,
            ctypes.byref(c_int(1)), 4
        )
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            HWND(int(hwnd)), DWMWA_SYSTEMBACKDROP_TYPE,
            ctypes.byref(c_int(DWMSBT_MICA)), 4
        )
    except Exception as e:
        pass

class ReminderWindow(QWidget):
    yes_clicked = Signal()
    skip_clicked = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint | 
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.quotes = [
            "Your brain is basically a houseplant with emotions.<br><span style='color: #94A3B8; font-size: 14px; font-weight: normal;'>Did you water it?</span>",
            "Not to be dramatic, but...<br><span style='color: #94A3B8; font-size: 14px; font-weight: normal;'>Please drink some water right now.</span>",
            "Hey there, crispy.<br><span style='color: #94A3B8; font-size: 14px; font-weight: normal;'>Have you had any water lately?</span>",
            "Error 404: Hydration not found.<br><span style='color: #94A3B8; font-size: 14px; font-weight: normal;'>Did you drink water?</span>",
            "Time for a water break!<br><span style='color: #94A3B8; font-size: 14px; font-weight: normal;'>Did you drink water?</span>"
        ]
        
        self.setup_ui()
        apply_mica(self.winId())
        self.animation = None
        self.pending_action = None

        self.footsteps_sound = QSoundEffect(self)
        footsteps_path = resource_path(os.path.join("assets", "footsteps.wav"))
        if os.path.exists(footsteps_path):
            self.footsteps_sound.setSource(QUrl.fromLocalFile(footsteps_path))
            self.footsteps_sound.setVolume(1.0)
            self.footsteps_sound.setLoopCount(-2)

    def setup_ui(self):
        self.setFixedSize(360, 420)
        
        self.container = QWidget(self)
        self.container.setObjectName("container")
        self.container.setStyleSheet("""
            #container {
                background-color: rgba(25, 25, 30, 0.55);
                border-radius: 24px;
                border: 1px solid rgba(255, 255, 255, 0.1);
            }
        """)

        layout = QVBoxLayout(self)
        # Give a small margin so the border/radius isn't cut off by the window edge
        layout.setContentsMargins(10, 10, 10, 10)
        layout.addWidget(self.container)

        # Container Layout
        container_layout = QVBoxLayout(self.container)
        container_layout.setContentsMargins(24, 24, 24, 10)
        container_layout.setSpacing(20)

        # Title
        self.title = QLabel()
        self.title.setWordWrap(True)
        self.title.setAlignment(Qt.AlignCenter)
        font = QFont("Segoe UI", 12)
        font.setStyleHint(QFont.SansSerif)
        self.title.setFont(font)
        self.title.setStyleSheet("color: #E2E8F0; font-size: 16px; font-weight: bold;")
        container_layout.addWidget(self.title)

        # Buttons Layout
        self.btn_container = QWidget()
        btn_layout = QHBoxLayout(self.btn_container)
        btn_layout.setContentsMargins(0, 0, 0, 0)
        btn_layout.setSpacing(16)

        self.btn_yes = QPushButton("Yes (Drank Water)")
        self.btn_skip = QPushButton("Skip")

        self.btn_yes.setStyleSheet("""
            QPushButton {
                color: #FFFFFF;
                border: 1px solid #1A6328;
                border-radius: 20px;
                padding: 10px 24px;
                font-size: 13px;
                font-weight: 600;
                background-color: #238636;
            }
            QPushButton:hover { background-color: #2EA043; border: 1px solid #238636; }
            QPushButton:pressed { background-color: #1A6328; }
            QPushButton:disabled { background-color: rgba(85,85,85,0.5); color: #888888; border: none; }
        """)

        self.btn_skip.setStyleSheet("""
            QPushButton {
                color: #E2E8F0;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 20px;
                padding: 10px 24px;
                font-size: 13px;
                font-weight: 600;
                background-color: rgba(255, 255, 255, 0.1);
            }
            QPushButton:hover { background-color: rgba(255, 255, 255, 0.15); }
            QPushButton:pressed { background-color: rgba(255, 255, 255, 0.05); }
            QPushButton:disabled { background-color: rgba(85,85,85,0.5); color: #888888; border: none; }
        """)
        
        self.btn_yes.clicked.connect(self.on_yes)
        self.btn_skip.clicked.connect(self.on_skip)

        btn_layout.addStretch(1)
        btn_layout.addWidget(self.btn_yes)
        btn_layout.addWidget(self.btn_skip)
        btn_layout.addStretch(1)
        
        self.btn_opacity_effect = QGraphicsOpacityEffect(self.btn_container)
        self.btn_container.setGraphicsEffect(self.btn_opacity_effect)
        
        container_layout.addWidget(self.btn_container)

        # GIF Character
        self.gif_label = QLabel()
        self.gif_label.setFixedSize(312, 220)
        self.gif_label.setAlignment(Qt.AlignCenter)
        self.gif_label.setStyleSheet("background-color: transparent;")
        
        self.movie = None
        gif_path = resource_path(os.path.join("assets", "buddy.gif"))
        if os.path.exists(gif_path):
            self.movie = QMovie(gif_path)
            
            self.movie.start()
            self.movie.setPaused(True)
            
            original_size = self.movie.currentImage().size()
            if not original_size.isValid() or original_size.width() == 0:
                original_size = self.movie.frameRect().size()
                
            orig_w, orig_h = original_size.width(), original_size.height()
            if orig_w > 0 and orig_h > 0:
                scale = min(312 / orig_w, 220 / orig_h)
                self.movie.setScaledSize(QSize(int(orig_w * scale), int(orig_h * scale)))
                
            self.movie.stop()
            self.gif_label.setMovie(self.movie)
        else:
            self.gif_label.setText("Character Animation")

        container_layout.addWidget(self.gif_label, alignment=Qt.AlignRight | Qt.AlignBottom)

        # Timers for pause/resume logic
        self.pause_timer = QTimer(self)
        self.pause_timer.setSingleShot(True)
        self.pause_timer.timeout.connect(self._pause_and_breathe)

        self.finish_timer = QTimer(self)
        self.finish_timer.setSingleShot(True)
        self.finish_timer.timeout.connect(self.slide_out)

        # Idle breathing animation timer
        self.idle_timer = QTimer(self)
        self.idle_timer.timeout.connect(self._animate_idle)
        self.idle_offset = 0
        self.idle_direction = 1

    def on_yes(self):
        self.btn_yes.setEnabled(False)
        self.btn_skip.setEnabled(False)
        self.pending_action = self.yes_clicked
        self._fade_out_buttons()
        self._trigger_resume()

    def on_skip(self):
        self.btn_yes.setEnabled(False)
        self.btn_skip.setEnabled(False)
        self.pending_action = self.skip_clicked
        self._fade_out_buttons()
        self._trigger_resume()

    def _fade_out_buttons(self):
        self.btn_anim = QPropertyAnimation(self.btn_opacity_effect, b"opacity")
        self.btn_anim.setDuration(300)
        self.btn_anim.setStartValue(1.0)
        self.btn_anim.setEndValue(0.0)
        self.btn_anim.start()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.on_skip()
        else:
            super().keyPressEvent(event)

    def _pause_and_breathe(self):
        if self.movie:
            self.movie.setPaused(True)
        self.idle_timer.start(150)
        self.footsteps_sound.stop()

    def _animate_idle(self):
        self.idle_offset += self.idle_direction
        if self.idle_offset >= 4:
            self.idle_direction = -1
        elif self.idle_offset <= 0:
            self.idle_direction = 1
        
        self.gif_label.setContentsMargins(0, self.idle_offset, 0, 0)

    def _trigger_resume(self):
        self.pause_timer.stop()
        self.idle_timer.stop()
        self.gif_label.setContentsMargins(0, 0, 0, 0)
        if self.movie:
            self.movie.setPaused(False)
        if self.footsteps_sound.source().isValid():
            self.footsteps_sound.play()
        # Wait 5 seconds for the walk away animation, then slide out
        self.finish_timer.start(5000)

    def show_animated(self):
        self.btn_opacity_effect.setOpacity(1.0)
        self.btn_yes.setEnabled(True)
        self.btn_skip.setEnabled(True)
        self.pending_action = None

        # Randomize the text quote
        selected_quote = random.choice(self.quotes)
        self.title.setText(f"<div style='line-height: 1.4;'>{selected_quote}</div>")

        # Position at bottom right
        screen = QApplication.primaryScreen().availableGeometry()
        width = self.width()
        height = self.height()
        
        # Target position
        end_x = screen.width() - width
        end_y = screen.height() - height
        
        # Start position (off-screen to the right)
        start_x = screen.width()
        start_y = end_y

        self.setGeometry(start_x, start_y, width, height)
        self.setWindowOpacity(0.0)
        self.show()
        
        if self.footsteps_sound.source().isValid():
            self.footsteps_sound.play()
        
        if self.movie:
            self.movie.start()
            self.pause_timer.start(5000)

        # Slide and fade animation
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(800)
        self.animation.setStartValue(QRect(start_x, start_y, width, height))
        self.animation.setEndValue(QRect(end_x, end_y, width, height))
        self.animation.setEasingCurve(QEasingCurve.OutBack)
        
        # Fade animation manually
        self.fade_timer = QTimer(self)
        self.opacity_val = 0.0
        self.fade_timer.timeout.connect(self._fade_in_step)
        self.fade_timer.start(20)

        self.animation.start()

    def _fade_in_step(self):
        self.opacity_val += 0.05
        if self.opacity_val >= 1.0:
            self.setWindowOpacity(1.0)
            self.fade_timer.stop()
        else:
            self.setWindowOpacity(self.opacity_val)

    def slide_out(self):
        screen = QApplication.primaryScreen().availableGeometry()
        width = self.width()
        height = self.height()
        
        start_x = self.x()
        start_y = self.y()
        end_x = screen.width()
        
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(500)
        self.animation.setStartValue(QRect(start_x, start_y, width, height))
        self.animation.setEndValue(QRect(end_x, start_y, width, height))
        self.animation.setEasingCurve(QEasingCurve.InBack)
        
        self.fade_timer = QTimer(self)
        self.opacity_val = 1.0
        self.fade_timer.timeout.connect(self._fade_out_step)
        self.fade_timer.start(20)
        
        self.animation.finished.connect(self.hide)
        self.animation.finished.connect(lambda: self.movie.stop() if self.movie else None)
        self.animation.finished.connect(self.footsteps_sound.stop)
        self.animation.finished.connect(self._execute_pending_action)
        self.animation.start()

    def _fade_out_step(self):
        self.opacity_val -= 0.05
        if self.opacity_val <= 0.0:
            self.setWindowOpacity(0.0)
            self.fade_timer.stop()
        else:
            self.setWindowOpacity(self.opacity_val)

    def _execute_pending_action(self):
        if self.pending_action:
            self.pending_action.emit()
            self.pending_action = None


class TrayIcon(QSystemTrayIcon):
    def __init__(self, manager, parent=None):
        super().__init__(parent)
        self.manager = manager
        
        icon_path = resource_path(os.path.join("assets", "icon.ico"))
        if os.path.exists(icon_path):
            self.setIcon(QIcon(icon_path))
        else:
            pixmap = QPixmap(64, 64)
            pixmap.fill(Qt.transparent)
            self.setIcon(QIcon(pixmap))
            
        self.setToolTip("Hydration Buddy")
        self.menu = QMenu()
        
        # Pause/Resume Action
        self.pause_action = QAction("Pause Reminders", self)
        self.pause_action.setCheckable(True)
        self.pause_action.setChecked(self.manager.config.get("is_paused", False))
        self.pause_action.triggered.connect(self.on_pause_toggled)
        self.menu.addAction(self.pause_action)
        
        self.menu.addSeparator()
        
        # Trigger Now Action
        self.test_action = QAction("Trigger Now", self)
        self.test_action.triggered.connect(self.manager.show_popup_signal.emit)
        self.menu.addAction(self.test_action)

        # Interval Action
        self.interval_action = QAction("Set Interval...", self)
        self.interval_action.triggered.connect(self.prompt_set_interval)
        self.menu.addAction(self.interval_action)

        self.menu.addSeparator()

        # Exit Action
        self.exit_action = QAction("Exit", self)
        self.exit_action.triggered.connect(QApplication.instance().quit)
        self.menu.addAction(self.exit_action)
        
        self.setContextMenu(self.menu)

    def on_pause_toggled(self, checked):
        self.manager.toggle_pause(checked)
        self.pause_action.setText("Resume Reminders" if checked else "Pause Reminders")

    def prompt_set_interval(self):
        current_val = self.manager.config.get("reminder_interval_min", 30)
        value, ok = QInputDialog.getInt(
            None,
            "Set Reminder Interval",
            "Remind me every (minutes):",
            value=current_val,
            minValue=1,
            maxValue=24 * 60,
        )
        if ok:
            self.manager.set_interval(value)
            self.showMessage(
                "Hydration Buddy",
                f"Reminder interval set to {value} minute(s).",
                QSystemTrayIcon.MessageIcon.Information,
                3000,
            )
