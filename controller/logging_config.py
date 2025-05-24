import logging
import os
import sys


def get_cache_dir():
    """Dapatkan folder cache writable di user directory."""
    if sys.platform == "win32":
        base = os.getenv('LOCALAPPDATA') or os.path.expanduser("~\\AppData\\Local")
    elif sys.platform == "win64":
        base = os.getenv('LOCALAPPDATA') or os.path.expanduser("~\\AppData\\Local")
    elif sys.platform == "darwin":
        base = os.path.expanduser('~/Library/Application Support')
    else:
        base = os.path.expanduser('~/.local/share')
    cache_dir = os.path.join(base, "video_conferencee_cache")
    os.makedirs(cache_dir, exist_ok=True)
    return cache_dir

def setup_logging():
    log_dir = os.path.join(get_cache_dir(), 'cache')
    os.makedirs(log_dir, exist_ok=True)

    logging.basicConfig(
        filename=os.path.join(log_dir, 'app.log'),
        filemode='a',
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.DEBUG
    )
    logging.getLogger("comtypes").setLevel(logging.WARNING)
    logging.getLogger("pygrabber").setLevel(logging.WARNING)
