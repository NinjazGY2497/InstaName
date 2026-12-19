"""Detects new images (Windows screenshots, Chrome downloads) in folders.
It doesn't rename anything: it hands each finished image to a function you pass in."""
import time
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

imgExt = {".png", ".jpg", ".jpeg", ".webp"}
tempExt = (".crdownload", ".part", ".tmp")  # what browsers call a file mid-download


def waitUntilFinished(path: Path) -> bool:
    """True once the file stops growing (the screenshot/download is done writing)."""
    lastSize = -1
    for _ in range(30):
        try:
            size = path.stat().st_size
        except FileNotFoundError:
            return False
        if size > 0 and size == lastSize:
            return True
        lastSize = size
        time.sleep(0.5)
    return False


class Handler(FileSystemEventHandler):
    def __init__(self, onImage):
        self.onImage = onImage
        self.recent = {}  # path -> when we last handled it (Chrome sends duplicate events)

    # watchdog calls these by name, so they stay snake_case
    def on_created(self, event):  # screenshots, "save image as"
        self.check(event.src_path, event.is_directory)

    def on_moved(self, event):  # Chrome finishing a download: file.crdownload -> file.png
        if event.src_path.endswith(tempExt):  # ignores normal renames (like ours)
            self.check(event.dest_path, event.is_directory)

    def check(self, path: str, isDirectory: bool) -> None:
        path = Path(path)
        if isDirectory or path.suffix.lower() not in imgExt:
            return
        if time.time() - self.recent.get(path, 0) < 10:  # already handled in the last 10s
            print(f"[watcher] Duplicate event, skipped: {path.name}")
            return
        self.recent[path] = time.time()
        print(f"[watcher] New image, waiting for it to finish: {path.name}")
        if not waitUntilFinished(path):
            print(f"[watcher] Gave up (file vanished or never finished): {path.name}")
            return
        try:
            self.onImage(path)
        except Exception as error:  # keeps one bad file from stopping the watcher
            print(f"[watcher] Error on {path.name}: {error}")


class FolderWatcher:
    """Watches a set of folders you can change while it's running."""

    def __init__(self, onImage):
        self.handler = Handler(onImage)
        self.observer = Observer()
        self.observer.start()
        self.watches = {}  # folder -> watchdog handle

    def add(self, folder: str) -> bool:
        """Start watching a folder. False if it doesn't exist or is already watched."""
        if folder in self.watches:
            print(f"[watcher] Already watching: {folder}")
            return False
        if not Path(folder).is_dir():
            print(f"[watcher] Folder not found: {folder}")
            return False
        self.watches[folder] = self.observer.schedule(self.handler, folder)
        print(f"[watcher] Now watching: {folder}  ({len(self.watches)} total)")
        return True

    def remove(self, folder: str) -> None:
        handle = self.watches.pop(folder, None)
        if handle:
            self.observer.unschedule(handle)
            print(f"[watcher] Stopped watching: {folder}  ({len(self.watches)} left)")
        else:
            print(f"[watcher] Wasn't watching: {folder}")


# Standalone tester:
# Take a screenshot or download an image, and it should print "Detected: ..."
if __name__ == "__main__":
    testFolders = [
        str(Path.home() / "Downloads"),
        str(Path.home() / "OneDrive" / "Pictures" / "Screenshots (for demo)"),
    ]
    folderWatcher = FolderWatcher(lambda path: print("Detected:", path))
    for folder in testFolders:
        folderWatcher.add(folder)
    print("Ctrl+C to stop.")
    while True:
        time.sleep(1)