"""Settings window: shows watched folders, lets you add/remove them.
It doesn't watch anything itself: it calls onAdd/onRemove, which main.py hooks up."""
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk


def findFile(name: str):
    """Looks in ./assets/ first, then next to this file."""
    here = Path(__file__).parent
    for path in (here / "assets" / name, here / name):
        if path.exists():
            return path
    return None


def shortPath(folder: str) -> str:
    """C:\\Users\\you\\Downloads -> ~\\Downloads"""
    return folder.replace(str(Path.home()), "~")


def openWindow(folders: list, onAdd, onRemove) -> None:
    """Blocks until the window is closed. onAdd(folder) returns True if it worked."""
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("InstaName")
    iconPath = findFile("icon.ico")
    if iconPath:  # customtkinter sets its own icon at startup, so set ours just after
        app.after(300, lambda: app.iconbitmap(str(iconPath)))
    else:
        print("[gui] icon.ico not found (put it in an assets folder next to gui.py)")
    app.geometry("520x440")
    app.minsize(420, 320)

    ctk.CTkLabel(app, text="InstaName", font=ctk.CTkFont(size=24, weight="bold")).pack(
        anchor="w", padx=24, pady=(20, 0)
    )
    ctk.CTkLabel(
        app, text="New images in these folders get renamed automatically.", text_color="gray70"
    ).pack(anchor="w", padx=24)

    folderList = ctk.CTkScrollableFrame(app, label_text="Watched folders")
    folderList.pack(fill="both", expand=True, padx=24, pady=16)

    def drawList() -> None:
        for widget in folderList.winfo_children():
            widget.destroy()
        if not folders:
            ctk.CTkLabel(folderList, text="No folders yet. Add one below.", text_color="gray60").pack(pady=12)
        for folder in folders:
            row = ctk.CTkFrame(folderList, fg_color=("gray85", "gray20"))
            row.pack(fill="x", pady=4)
            ctk.CTkLabel(row, text=shortPath(folder), anchor="w").pack(
                side="left", fill="x", expand=True, padx=12, pady=8
            )
            ctk.CTkButton(
                row, text="✕", width=32, fg_color="transparent", hover_color="#a33",
                command=lambda f=folder: removeFolder(f),
            ).pack(side="right", padx=6)

    def addFolder() -> None:
        picked = filedialog.askdirectory(title="Pick a folder to watch")
        if not picked:
            print("[gui] Add folder cancelled")
            return
        folder = str(Path(picked))  # fixes / vs \ on Windows
        print(f"[gui] Picked: {folder}")
        if folder in folders:
            print("[gui] Already in the list")
        elif onAdd(folder):
            folders.append(folder)
            drawList()
        else:
            print("[gui] onAdd refused it")

    def removeFolder(folder: str) -> None:
        print(f"[gui] Remove clicked: {folder}")
        onRemove(folder)
        folders.remove(folder)
        drawList()

    ctk.CTkButton(app, text="+ Add folder", height=36, command=addFolder).pack(fill="x", padx=24)
    ctk.CTkLabel(
        app, text="Close this window and it keeps running in the tray.",
        text_color="gray60", font=ctk.CTkFont(size=12),
    ).pack(pady=(8, 14))

    drawList()
    print(f"[gui] Window open with {len(folders)} folder(s)")
    app.mainloop()
    print("[gui] Window closed")


# Standalone tester (just prints what you click)
if __name__ == "__main__":
    openWindow(
        [str(Path.home() / "Downloads")],
        onAdd=lambda folder: print("Added:", folder) or True,
        onRemove=lambda folder: print("Removed:", folder),
    )