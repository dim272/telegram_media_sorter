"""
main.py
-------

Entry point for Telegram media sorter.
Configure settings here and run.
"""

from utils import sort_telegram_files


if __name__ == "__main__":
    # === CONFIG: Set your settings here ===

    # 📁 Path to your Telegram export folder
    EXPORT_FOLDER = "/path/to/your/telegram_export"  # ← Change this!

    # ⚙️ Options
    WORKERS = 4                    # Number of parallel threads
    VERBOSE = False                # Set to True for detailed logs

    # 🌍 Optional: month names in your language (12 items)
    # If empty list or None, English names will be used
    MONTH_NAMES = []

    # ================================
    # Don't change below unless needed
    # ================================

    sort_telegram_files(
        export_folder=EXPORT_FOLDER,
        workers=WORKERS,
        verbose=VERBOSE,
        month_names=MONTH_NAMES
    )