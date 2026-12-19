"""System tray icon with "Open settings" and "Quit".
It doesn't know about the GUI or watcher: it just calls onOpen/onQuit."""
from pathlib import Path

import pystray
from PIL import Image, ImageDraw


def makeIconImage() -> Image.Image:
    """Uses assets/icon.png if it's there, otherwise draws a simple fallback."""
    here = Path(__file__).parent
    for iconPath in (here / "assets" / "icon.png", here / "icon.png"):
        if iconPath.exists():
            return Image.open(iconPath)
    print("[tray] icon.png not found, using the drawn fallback")
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((2, 2, 62, 62), radius=14, fill="#1f6aa5")
    draw.ellipse((38, 14, 50, 26), fill="white")                    # sun
    draw.polygon([(10, 52), (26, 28), (40, 52)], fill="white")      # big mountain
    draw.polygon([(30, 52), (42, 36), (54, 52)], fill="#d6e6f5")    # small mountain
    return img


def startTray(onOpen, onQuit) -> pystray.Icon:
    """Shows the tray icon in the background and returns right away."""
    def quitClicked(icon, item):
        icon.stop()
        onQuit()

    menu = pystray.Menu(
        pystray.MenuItem("Open settings", lambda icon, item: onOpen(), default=True),  # default = left-click
        pystray.MenuItem("Quit", quitClicked),
    )
    icon = pystray.Icon("instaName", makeIconImage(), "InstaName", menu)
    icon.run_detached()
    return icon


# Standalone tester (look in the bottom-right tray, maybe under the ^ arrow)
if __name__ == "__main__":
    import os
    import time

    startTray(
        onOpen=lambda: print("Open settings clicked"),
        onQuit=lambda: (print("Quit clicked"), os._exit(0)),
    )
    print("Tray icon running. Click it, then Quit.")
    while True:
        time.sleep(1)