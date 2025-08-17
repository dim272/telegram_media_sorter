# Telegram Media Sorter

A simple and reliable Python tool to organize your Telegram export media by date.  
Automatically sorts photos, videos, video messages (circles), and voice messages into a clean folder structure:  
`sorted_media/YYYY/MM - MonthName`.

Perfect for backing up your Telegram channel or chat media into a well-structured archive.

---

## 📦 Features

- ✅ Sorts **photos, videos, circles, and voice messages** by date
- 📁 Creates folders: `Year/MM - MonthName` (e.g., `2023/07 - July`)
- 🌍 **Supports custom month names** (e.g., Russian, Spanish, etc.)
- 📊 Shows **statistics** and **progress bar** during copy
- 🔧 **Easy configuration** — just set the path and run
- 🚀 **Multithreaded** for faster copying
- 📝 **Logs everything** — success, warnings, and errors
- 💾 **Copies files** (originals stay in place)
- 🖼️ **Ignores thumbnails** (e.g., `_thumb.jpg`) — only original media are processed

---

## 🛠️ Requirements

- Python 3.7+
- `tqdm` (for progress bar)

Install with:
```bash
pip install tqdm
```

---

## 📁 Project Structure

```
telegram-media-sorter/
├── main.py           # Configuration and entry point
├── utils.py          # Core logic (sorting, copying, stats)
└── your_export/      # Your Telegram export folder (not included)
```

---

## ⚙️ Setup & Usage

1. **Download your Telegram data export** (HTML or JSON format) from the app.

2. **Clone or create the project files**:
   - `main.py`
   - `utils.py`

3. **Edit `main.py`**:
   ```python
   EXPORT_FOLDER = "/path/to/your/telegram_export"  # ← Change this!
   WORKERS = 4
   VERBOSE = False
   MONTH_NAMES = []  # Uses English (January, February...) if empty
   ```
   Optional: Set custom month names in your language (12 months in order, starting from January):
   ```python
   MONTH_NAMES = [
       "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
       "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"
   ]
   ```

4. **Run the script**:
   ```bash
   python main.py
   ```

5. ✅ Check the output in `your_export/sorted_media/`.

---

## 📊 Example Output

```
📁 Output: /path/to/export/sorted_media
🔍 Found 1500 messages. Filtering media...
📎 427 media items to process.
⏳ Starting copy...
Copying files: 100%|████████████████| 427/427 [01:15<00:00,  5.6 file/s]
📊 Processing completed!
✅ Successfully copied: 425
❌ Failed: 2
  📸 Photos: 300
  🎥 Videos: 80 (failed: 1)
  🔁 Video Messages: 30
  🎙️ Voice Messages: 15 (failed: 1)
🎉 All media organized in: /path/to/export/sorted_media
```

---

## 🌍 Custom Month Names

You can use any language for month names. Just provide a list of 12 names in `main.py`:

```python
MONTH_NAMES = ["Enero", "Febrero", "Marzo", ...]  # Spanish
```

If `MONTH_NAMES = []` or `None`, English names are used automatically.

---

## 📝 Notes

- The script **copies** files — originals remain untouched.
- Ignores text-only messages and service actions.
- Supports Telegram exports with `result.json`.
- Tested with large exports (1000+ files).
- **Ignores preview thumbnails** (e.g., `video_files/file.mp4_thumb.jpg`, `round_video_messages/file.mp4_thumb.jpg`) — only main media files (videos, photos, voice messages) are processed.
- This keeps the archive clean and avoids clutter from redundant preview images.

---

## 🙌 Feedback & Contributions

Feel free to open an issue or PR if you find a bug or want to add a feature!

---

## 📎 License

MIT
