# Hydration Buddy

Hydration Buddy is a lightweight, non-intrusive Windows desktop application built with Python and PySide6 that runs silently in the system tray and reminds you to drink water.

## Features
- Runs automatically on Windows startup.
- Silent operation from the system tray.
- Smooth animated popup from the bottom-right corner.
- Reminder intervals can be changed from the system tray.
- Pause/Resume reminders.
- Custom notification sound and animated character (GIF).

## Requirements
- Python 3.9+
- Windows OS (for startup registry support)

## Installation & Running from Source
1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Generate Placeholder Assets (Optional):**
   If you don't have custom assets yet, run the included script to generate placeholders so the app can start without errors:
   ```bash
   python generate_placeholders.py
   ```
3. **Run the App:**
   ```bash
   python main.py
   ```
   *(Note: The app runs in the system tray, so no main window will appear immediately. Check your system tray for the icon. Right-click the icon and select "Test Reminder" to see the popup).*

## Customizing Assets
Replace the files in the `assets/` folder with your own:
- `girl.gif`: The animated character displayed in the popup.
- `icon.ico`: The icon used for the system tray.
- `notification.wav`: The alert sound played when the reminder pops up.

## Building a Standalone Executable
To package the app into a single `.exe` file that doesn't require Python to run, use PyInstaller:
1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```
2. Build the app:
   ```bash
   pyinstaller --noconfirm --onedir --windowed --add-data "assets;assets/" main.py
   ```
   *Note: Using `--onedir` is often recommended for PySide apps to keep startup times fast, but you can also use `--onefile`. Make sure the `assets` folder is correctly bundled using the `--add-data` flag.*
