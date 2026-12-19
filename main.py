"""Hooks everything together: GUI picks folders, watcher finds images, namer names them.
Run with: pythonw main.py   (no console, so it keeps running after you close the window)"""
import os
import threading
import time
from pathlib import Path

from dotenv import load_dotenv

import gui
import namer
import tray
import watcher

defaultFolders = [str(Path.home() / "OneDrive" / "Pictures")]
model = "qwen/qwen3.8-27b"
reasoningEffort = "none"  # "" for non-thinking models

# Without this, Windows groups us under Python and shows Python's icon in the taskbar
if os.name == "nt":
    import ctypes
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("instaName")

load_dotenv()
apiKey = os.environ.get("API_KEY", "")


def renameImage(path: Path) -> None:
    print(f"[main] Detected: {path.name}, asking Groq...")
    started = time.time()
    name = namer.suggestName(path, apiKey, model, reasoningEffort)
    print(f"[main] Groq said '{name}' ({time.time() - started:.1f}s)")
    newPath = path.with_name(name + path.suffix.lower())
    count = 2
    while newPath.exists():  # name taken -> add -2, -3...
        newPath = path.with_name(f"{name}-{count}{path.suffix.lower()}")
        count += 1
    path.rename(newPath)
    print(f"[main] Renamed: {path.name} -> {newPath.name}")


if __name__ == "__main__":
    if not apiKey:
        raise SystemExit("[main] No API_KEY found in .env")
    print(f"[main] API key loaded, model: {model}")

    folderWatcher = watcher.FolderWatcher(renameImage)  # starts watching right away
    folders = [folder for folder in defaultFolders if folderWatcher.add(folder)]

    # Tray runs in its own thread; it just flips this flag. The GUI has to open on this (main) thread.
    openRequested = threading.Event()
    openRequested.set()  # open the window once at startup
    tray.startTray(
        onOpen=openRequested.set,
        onQuit=lambda: os._exit(0),  # kill everything, watcher included
    )
    print("[main] Tray icon running. Use it to reopen settings or quit.")

    while True:
        if openRequested.wait(timeout=0.5):
            openRequested.clear()
            gui.openWindow(folders, folderWatcher.add, folderWatcher.remove)  # same list, so changes stick
            print("[main] Window closed, still running in the tray.")