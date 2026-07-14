import os
from PySide6.QtGui import QImage, QPainter, QColor, QIcon, QPixmap
from PySide6.QtCore import Qt

def create_placeholder_assets():
    assets_dir = "assets"
    os.makedirs(assets_dir, exist_ok=True)
    
    # 1. Create a simple static icon.ico
    icon_path = os.path.join(assets_dir, "icon.ico")
    if not os.path.exists(icon_path):
        img = QImage(64, 64, QImage.Format_ARGB32)
        img.fill(Qt.transparent)
        painter = QPainter(img)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor("#0078D7")) # Blue
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(4, 4, 56, 56)
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawEllipse(16, 16, 32, 32)
        painter.end()
        img.save(icon_path, "ICO")
        print(f"Created {icon_path}")

    # 2. Create a placeholder girl.gif (Since QMovie needs a valid gif, we will generate a basic static gif or png that we treat as a gif)
    gif_path = os.path.join(assets_dir, "girl.gif")
    if not os.path.exists(gif_path):
        # We'll just save a basic image as a GIF format. QMovie can play single frame GIFs.
        img = QImage(150, 150, QImage.Format_ARGB32)
        img.fill(Qt.transparent)
        painter = QPainter(img)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor("#FFB6C1")) # Light Pink
        painter.setPen(Qt.NoPen)
        # Draw a simple "character" shape
        painter.drawEllipse(50, 20, 50, 50) # Head
        painter.drawRect(45, 70, 60, 60) # Body
        painter.end()
        img.save(gif_path, "GIF")
        print(f"Created {gif_path}")

    # 3. Create a minimal WAV file (Notification beep)
    wav_path = os.path.join(assets_dir, "notification.wav")
    if not os.path.exists(wav_path):
        import wave, struct, math
        with wave.open(wav_path, 'w') as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            framerate = 44100
            f.setframerate(framerate)
            duration = 0.5
            frequency = 880.0
            volume = 32767.0 * 0.2
            for i in range(int(duration * framerate)):
                value = int(math.sin(2.0 * math.pi * frequency * i / framerate) * volume)
                data = struct.pack('<h', value)
                f.writeframesraw(data)
        print(f"Created {wav_path}")

if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    create_placeholder_assets()
    print("Placeholder assets created successfully. You can replace them later.")
