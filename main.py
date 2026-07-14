import sys
import os
import winreg
from PySide6.QtWidgets import QApplication
from ui import ReminderWindow, TrayIcon
from reminder import ReminderManager

def add_to_startup():
    """Adds the application to the Windows startup registry."""
    try:
        # Determine the path of the executable or script
        if getattr(sys, 'frozen', False):
            # If packaged with PyInstaller
            app_path = sys.executable
        else:
            # If running as a script (development)
            # Use pythonw to prevent the console window from showing up
            python_path = sys.executable.replace('python.exe', 'pythonw.exe')
            script_path = os.path.abspath(__file__)
            app_path = f'"{python_path}" "{script_path}"'

        # Open the registry key
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(key, "HydrationBuddy", 0, winreg.REG_SZ, app_path)
        winreg.CloseKey(key)
    except Exception as e:
        print(f"Failed to add to startup: {e}")

def main():
    # Ensure a QApplication exists
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)  # Keep running even if popup is closed
    
    # Optional: Setup startup
    add_to_startup()

    # Initialize manager
    manager = ReminderManager()
    
    # Initialize UI elements
    window = ReminderWindow()
    tray_icon = TrayIcon(manager)
    tray_icon.show()

    # Connect signals
    manager.show_popup_signal.connect(window.show_animated)
    window.yes_clicked.connect(manager.handle_yes)
    window.skip_clicked.connect(manager.handle_skip)

    # Start the background timer
    manager.start()

    # Trigger popup immediately on app startup
    from PySide6.QtCore import QTimer
    QTimer.singleShot(0, window.show_animated)

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
