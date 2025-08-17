"""
utils.py
--------

Core logic for sorting Telegram export media by date.
Handles file copying, date parsing, media classification, and statistics.
"""

import json
import shutil
import logging
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

from tqdm import tqdm


def setup_logging(verbose: bool = False) -> None:
    """Set up logging configuration.

    Args:
        verbose: If True, sets level to DEBUG. Otherwise, INFO.
    """
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(levelname)s | %(message)s",
        handlers=[
            logging.StreamHandler()
        ]
    )


def load_json(export_path: Path) -> dict:
    """Load result.json from export folder.

    Args:
        export_path: Path to the Telegram export directory.

    Returns:
        Parsed JSON data as dictionary.

    Raises:
        FileNotFoundError: If result.json does not exist.
    """
    json_path = export_path / "result.json"
    if not json_path.exists():
        logging.critical(f"❌ result.json not found: {json_path}")
        raise FileNotFoundError(json_path)

    logging.info(f"📂 Loading JSON from {json_path}")
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logging.critical(f"❌ Failed to read JSON: {e}")
        raise


def classify_media(message: dict) -> str:
    """Determine media type of a message.

    Args:
        message: A message dictionary from result.json.

    Returns:
        One of: 'photo', 'video', 'video_message', 'voice', 'other'
    """
    if "photo" in message:
        return "photo"
    if "file" in message:
        media_type = message.get("media_type", "")
        if media_type == "video_file":
            return "video"
        elif media_type == "video_message":
            return "video_message"
        elif media_type == "voice_message":
            return "voice"
        else:
            ext = Path(message["file"]).suffix.lower()
            if ext in (".mp4", ".mov"):
                return "video"
            elif ext in (".ogg", ".oga"):
                return "voice"
            elif ext in (".jpg", ".jpeg", ".png", ".gif"):
                return "photo"
    return "other"


def has_media(message: dict) -> bool:
    """Check if message contains media to process.

    Args:
        message: A message dictionary.

    Returns:
        True if message has photo, video, voice, or video message.
    """
    return classify_media(message) in ("photo", "video", "video_message", "voice")


def get_media_path(message: dict) -> str:
    """Extract media file path from message.

    Args:
        message: A message dictionary.

    Returns:
        File path string from 'photo' or 'file' field.
    """
    if "photo" in message:
        return message["photo"]
    if "file" in message:
        return message["file"]
    return ""


def parse_date(message: dict) -> datetime:
    """Parse ISO date string from message.

    Args:
        message: A message dictionary.

    Returns:
        datetime object or None if invalid.
    """
    date_str = message.get("date")
    if not date_str:
        return None
    try:
        return datetime.fromisoformat(date_str)
    except ValueError as e:
        logging.warning(f"⚠️  Invalid date '{date_str}': {e}")
        return None


def build_target_folder(sorted_root: Path, dt: datetime, month_names: list) -> Path:
    """Create target folder: YYYY/MM - MonthName.

    Args:
        sorted_root: Base output directory.
        dt: Date to extract year and month.
        month_names: List of 12 month names. If empty, uses English.

    Returns:
        Path to the target folder.
    """
    fallback_names = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    ]
    names_to_use = fallback_names if not month_names else month_names

    try:
        month_name = names_to_use[dt.month - 1]
    except (IndexError, TypeError):
        month_name = fallback_names[dt.month - 1]  # Fallback again if custom list invalid

    month_folder = f"{dt.month:02d} - {month_name}"
    target_folder = sorted_root / str(dt.year) / month_folder
    target_folder.mkdir(parents=True, exist_ok=True)
    return target_folder


def make_unique_path(target_folder: Path, filename: str) -> Path:
    """Generate unique file path to avoid overwriting.

    Args:
        target_folder: Destination directory.
        filename: Original file name.

    Returns:
        Unique Path object.
    """
    target_file = target_folder / filename
    counter = 1
    final_path = target_file
    while final_path.exists():
        name = target_file.stem
        suffix = target_file.suffix
        final_path = target_file.parent / f"{name}_{counter}{suffix}"
        counter += 1
    return final_path


def process_message(args) -> dict:
    """Process a single message: copy media if exists.

    Args:
        args: Tuple of (message, export_path, sorted_root, month_names)

    Returns:
        Dict with 'success' (bool) and 'type' (str) keys.
    """
    message, export_path, sorted_root, month_names = args

    if message.get("type") == "service":
        return {"success": False, "type": None}

    media_type = classify_media(message)
    if not has_media(message):
        return {"success": False, "type": None}

    file_path_in_json = get_media_path(message)
    if not file_path_in_json:
        return {"success": False, "type": media_type}

    source_file = export_path / file_path_in_json
    if not source_file.exists():
        logging.warning(f"⏭️  Not found: {source_file.name}")
        return {"success": False, "type": media_type}

    dt = parse_date(message)
    if not dt:
        logging.warning(f"⏭️  Invalid date in message {message['id']}")
        return {"success": False, "type": media_type}

    try:
        target_folder = build_target_folder(sorted_root, dt, month_names)
        final_path = make_unique_path(target_folder, source_file.name)
        shutil.copy2(source_file, final_path)
        return {"success": True, "type": media_type}
    except Exception as e:
        logging.error(f"❌ Failed to copy {source_file.name}: {e}")
        return {"success": False, "type": media_type}


def sort_telegram_files(
    export_folder: str,
    workers: int = 4,
    verbose: bool = False,
    month_names: list = None
) -> None:
    """Organize Telegram media export into dated folders.

    Args:
        export_folder: Path to Telegram export directory.
        workers: Number of parallel threads for copying.
        verbose: If True, enables debug-level logging.
        month_names: Optional list of 12 month names for folder labels.
                     If empty or None, English names are used.
    """
    setup_logging(verbose=verbose)

    export_path = Path(export_folder).resolve()
    if not export_path.exists():
        logging.critical(f"❌ Export folder not found: {export_path}")
        return

    sorted_root = export_path / "sorted_media"
    sorted_root.mkdir(exist_ok=True)
    logging.info(f"📁 Output: {sorted_root}")

    try:
        data = load_json(export_path)
    except Exception:
        return

    messages = data.get("messages", [])
    logging.info(f"🔍 Found {len(messages)} messages. Filtering media...")

    media_messages = []
    for msg in messages:
        if msg.get("type") != "service" and has_media(msg):
            media_messages.append(msg)

    if not media_messages:
        logging.info("📭 No media found in export.")
        return

    logging.info(f"📎 {len(media_messages)} media items to process.")
    logging.info("⏳ Starting copy...")

    task_args = [(msg, export_path, sorted_root, month_names or []) for msg in media_messages]

    stats = defaultdict(int)
    errors = defaultdict(int)

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(process_message, args) for args in task_args]
        for future in tqdm(as_completed(futures), total=len(futures), desc="Copying files", unit="file"):
            result = future.result()
            mtype = result["type"]
            if result["success"]:
                stats[mtype] += 1
            elif mtype:
                errors[mtype] += 1

    total_processed = sum(stats.values())
    total_failed = sum(errors.values())

    logging.info("📊 Processing completed!")
    logging.info(f"✅ Successfully copied: {total_processed}")
    logging.info(f"❌ Failed: {total_failed}")

    type_names = {
        "photo": "📸 Photos",
        "video": "🎥 Videos",
        "video_message": "🔁 Video Messages",
        "voice": "🎙️ Voice Messages"
    }

    for key, name in type_names.items():
        if stats[key] > 0 or errors[key] > 0:
            success = stats[key]
            fail = errors[key]
            logging.info(f"  {name}: {success}" + (f" (failed: {fail})" if fail else ""))

    logging.info(f"🎉 All media organized in: {sorted_root}")