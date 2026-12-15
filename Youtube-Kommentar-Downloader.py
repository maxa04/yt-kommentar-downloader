import csv
import json
import os
import queue
import re
import sys
import threading
import tkinter as tk
import webbrowser
from tkinter import messagebox, filedialog, simpledialog, ttk
from urllib.parse import parse_qs, urlparse

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

__version__ = "1.7"

SETTINGS_NAME = "kommentar_downloader_settings.json"
VIDEO_ID_PATTERN = re.compile(r"[A-Za-z0-9_-]{11}")


def resource_path(name):
    """Pfad zu einer mitgelieferten Datei (auch in der PyInstaller-Exe)."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


# Einstellungen liegen im Benutzerverzeichnis, nicht neben dem Programm
def settings_path():
    if sys.platform == "win32":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, "youtube-kommentar-downloader", SETTINGS_NAME)


def legacy_settings_path():
    """Ablageort bis Version 1.5: neben dem Skript bzw. der Exe."""
    program = sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__)
    return os.path.join(os.path.dirname(program), SETTINGS_NAME)


def load_settings():
    for path in (settings_path(), legacy_settings_path()):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(data, dict):
            return data
    return {}


def save_settings(settings):
    path = settings_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Nur für den eigenen Benutzer lesbar, da der API-Schlüssel darin steht
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with open(fd, "w", encoding="utf-8") as f:
        json.dump(settings, f)


def extract_video_id(text):
    """Liefert die Video-ID aus einer ID oder YouTube-URL, sonst None."""
    text = text.strip()
    if VIDEO_ID_PATTERN.fullmatch(text):
        return text
    try:
        url = urlparse(text if "://" in text else f"https://{text}")
    except ValueError:
        return None
    host = (url.hostname or "").removeprefix("www.").removeprefix("m.").removeprefix("music.")
    parts = [p for p in url.path.split("/") if p]
    candidate = ""
    if host == "youtu.be" and parts:
        candidate = parts[0]
    elif host in ("youtube.com", "youtube-nocookie.com"):
        if parts == ["watch"]:
            candidate = parse_qs(url.query).get("v", [""])[0]
        elif len(parts) >= 2 and parts[0] in ("shorts", "live", "embed", "v"):
            candidate = parts[1]
    return candidate if VIDEO_ID_PATTERN.fullmatch(candidate) else None


# Holt den Videotitel für die Dateibenennung (None = Video nicht gefunden)
def get_video_title(youtube, video_id):
    response = youtube.videos().list(part="snippet", id=video_id).execute()
    if response.get("items"):
        return response["items"][0]["snippet"]["title"]
    return None


def safe_filename(title):
    name = "".join(c for c in title if c.isalnum() or c in " _-").strip()
    # Länge begrenzen: Linux erlaubt höchstens 255 Bytes pro Dateiname
    name = name.encode("utf-8")[:200].decode("utf-8", "ignore").strip()
    return name or "youtube_comments"


def _comment(snippet):
    return {
        "Autor": snippet.get("authorDisplayName", ""),
        "Kommentar": clean_text(snippet.get("textDisplay", "")),
    }


def clean_text(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"\n\s*\n", "\n", text).strip()


def get_replies(youtube, parent_id):
    """Alle Antworten eines Kommentars, über alle Seiten hinweg."""
    replies = []
    page_token = None
    while True:
        response = youtube.comments().list(
            part="snippet",
            parentId=parent_id,
            maxResults=100,
            textFormat="plainText",
            pageToken=page_token,
        ).execute()
        replies.extend(_comment(item["snippet"]) for item in response.get("items", []))
        page_token = response.get("nextPageToken")
        if not page_token:
            return replies


def get_comment_threads(youtube, video_id, progress_callback=None):
    """Liste von Threads: Kommentar mit seinen Antworten unter "Antworten"."""
    threads = []
    count = 0
    page_token = None
    while True:
        response = youtube.commentThreads().list(
            part="snippet,replies",
            videoId=video_id,
            maxResults=100,
            textFormat="plainText",
            pageToken=page_token,
        ).execute()
        for item in response.get("items", []):
            top = item["snippet"]["topLevelComment"]
            thread = _comment(top["snippet"])
            total = item["snippet"].get("totalReplyCount", 0)
            inline = item.get("replies", {}).get("comments", [])
            # Die Liste liefert nur wenige Antworten mit; nur wenn welche
            # fehlen, wird nachgeladen (spart API-Kontingent)
            if total > len(inline):
                thread["Antworten"] = get_replies(youtube, top["id"])
            else:
                thread["Antworten"] = [_comment(r["snippet"]) for r in inline]
            threads.append(thread)
            count += 1 + len(thread["Antworten"])
        if progress_callback:
            progress_callback(count)
        page_token = response.get("nextPageToken")
        if not page_token:
            return threads


def csv_safe(value):
    """Verhindert, dass Excel & Co. Kommentare als Formel ausführen."""
    if value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value
    return value


def write_txt(path, threads):
    with open(path, "w", encoding="utf-8") as f:
        for thread in threads:
            # Folgezeilen einrücken, damit sie nicht wie eigene Kommentare wirken
            text = thread["Kommentar"].replace("\n", "\n    ")
            f.write(f"{thread['Autor']}: {text}\n")
            for reply in thread["Antworten"]:
                text = reply["Kommentar"].replace("\n", "\n\t    ")
                f.write(f"\t{reply['Autor']} (Antwort): {text}\n")
            f.write("\n")


def write_csv(path, threads):
    # utf-8-sig, damit Excel Umlaute und Emojis richtig anzeigt
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Autor", "Kommentar", "AntwortAuf"])
        for thread in threads:
            writer.writerow([csv_safe(thread["Autor"]), csv_safe(thread["Kommentar"]), ""])
            for reply in thread["Antworten"]:
                writer.writerow([csv_safe(reply["Autor"]), csv_safe(reply["Kommentar"]),
                                 csv_safe(thread["Autor"])])


def describe_error(error, api_key):
    """Verständliche Fehlermeldung, die niemals den API-Schlüssel enthält."""
    if isinstance(error, HttpError):
        # str(HttpError) enthält die Anfrage-URL samt Schlüssel - nicht anzeigen!
        details = error.error_details if isinstance(error.error_details, list) else []
        reasons = {d.get("reason") for d in details if isinstance(d, dict)}
        if "commentsDisabled" in reasons:
            return "Für dieses Video sind Kommentare deaktiviert."
        if reasons & {"quotaExceeded", "dailyLimitExceeded"}:
            return "Das Tageskontingent des API-Schlüssels ist aufgebraucht."
        if reasons & {"keyInvalid", "API_KEY_INVALID"} or "API key not valid" in str(error.reason):
            return "Der API-Schlüssel ist ungültig."
        if "videoNotFound" in reasons:
            return "Video nicht gefunden."
        message = f"YouTube-API-Fehler {error.resp.status}: {error.reason}"
    else:
        message = f"{type(error).__name__}: {error}"
    if api_key:
        message = message.replace(api_key, "***")
    return re.sub(r"key=[^&\s\"']+", "key=***", message)


def show_help(root):
    """Zeigt HILFE.md in einem eigenen Fenster."""
    with open(resource_path("HILFE.md"), "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    window = tk.Toplevel(root)
    window.title("Anleitung")
    window.geometry("640x480")
    text = tk.Text(window, wrap="word", padx=12, pady=8)
    scrollbar = tk.Scrollbar(window, command=text.yview)
    text.config(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    text.pack(side="left", fill="both", expand=True)
    text.tag_configure("heading", font=("TkDefaultFont", 12, "bold"), spacing1=8, spacing3=4)
    for line in lines:
        if line.startswith("#"):
            text.insert("end", line.lstrip("# ") + "\n", "heading")
        else:
            text.insert("end", line + "\n")
    text.config(state="disabled")
    return window


class App:
    def __init__(self, root):
        self.root = root
        self.settings = load_settings()
        self.api_key = str(self.settings.get("api_key", "")).strip()
        # Worker-Threads dürfen Tkinter nicht anfassen; sie melden sich hierüber
        self.events = queue.Queue()

        root.title("YouTube Kommentar Downloader")
        root.geometry("370x210")
        root.resizable(False, False)
        self._set_icon()
        self._build_menu()

        tk.Label(root, text="YouTube Video-ID oder URL:").pack(pady=10)
        self.entry = tk.Entry(root, width=40)
        self.entry.pack()
        self.entry.bind("<Return>", lambda event: self.start_download())
        self.entry.focus_set()
        self.button = tk.Button(root, text="Kommentare herunterladen",
                                command=self.start_download, width=25)
        self.button.pack(pady=10)

        # Loader
        self.loader = ttk.Progressbar(root, length=185, mode="indeterminate")
        self.status = tk.Label(root, text="")

        self._poll_events()

    def _set_icon(self):
        try:
            if sys.platform == "win32":
                self.root.iconbitmap(default=resource_path("favicon.ico"))
            else:
                self.icon = tk.PhotoImage(file=resource_path("icon.png"))
                self.root.iconphoto(True, self.icon)
        except tk.TclError:
            pass  # ohne Icon weiterlaufen

    def _build_menu(self):
        menubar = tk.Menu(self.root)

        settingsmenu = tk.Menu(menubar, tearoff=0)
        settingsmenu.add_command(label="API-Schlüssel festlegen/ändern", command=self.set_api_key)
        menubar.add_cascade(label="Einstellungen", menu=settingsmenu)

        helpmenu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Hilfe", menu=helpmenu)
        helpmenu.add_command(label="Anleitung", command=lambda: show_help(self.root))
        helpmenu.add_command(
            label="API-Schlüssel erstellen (Webseite)",
            command=lambda: webbrowser.open_new("https://developers.google.com/youtube/v3/getting-started"))

        menubar.add_command(label="Youtube öffnen",
                            command=lambda: webbrowser.open_new("https://www.youtube.com/"))
        menubar.add_command(label="Über", command=lambda: messagebox.showinfo(
            "Über", f"YouTube Kommentar Downloader\nVersion {__version__}\nZusammengebastelt von MA"))
        menubar.add_command(label="Beenden", command=self.root.destroy)
        self.root.config(menu=menubar)

    # Funktion zum Setzen des API-Schlüssels
    def set_api_key(self):
        new_key = simpledialog.askstring(
            "API-Schlüssel", "Bitte geben Sie Ihren YouTube API-Schlüssel ein:",
            initialvalue=self.api_key, show="*", parent=self.root)
        if new_key is None:
            return
        self.api_key = new_key.strip()
        self.settings["api_key"] = self.api_key
        try:
            save_settings(self.settings)
        except OSError as e:
            messagebox.showerror("Fehler", f"Schlüssel konnte nicht gespeichert werden:\n{e}")
            return
        messagebox.showinfo("Info", "API-Schlüssel gespeichert.")

    # --- Ablauf: Titel holen -> Speicherort wählen -> Kommentare laden ---

    def start_download(self):
        if str(self.button["state"]) == "disabled":
            return
        text = self.entry.get().strip()
        if not text:
            messagebox.showerror("Fehler", "Bitte geben Sie eine Video-ID ein.")
            return
        video_id = extract_video_id(text)
        if not video_id:
            messagebox.showerror("Fehler", "Ungültige YouTube Video-ID oder URL!")
            return
        if not self.api_key:
            messagebox.showerror("Fehler", "Bitte legen Sie zuerst einen API-Schlüssel fest.")
            return

        api_key = self.api_key

        def fetch_title():
            youtube = build("youtube", "v3", developerKey=api_key)
            return youtube, get_video_title(youtube, video_id)

        self._set_busy(True)
        self._run_in_background(fetch_title, lambda result: self._choose_file(video_id, *result))

    def _choose_file(self, video_id, youtube, title):
        if title is None:
            self._set_busy(False)
            messagebox.showerror("Fehler", "Video nicht gefunden oder privat.")
            return
        filepath = filedialog.asksaveasfilename(
            title="Speicherort auswählen",
            defaultextension=".txt",
            initialfile=f"{safe_filename(title)}.txt",
            filetypes=[("Textdateien", "*.txt"), ("CSV-Dateien", "*.csv")])
        if not filepath:
            self._set_busy(False)
            return

        def download():
            threads = get_comment_threads(
                youtube, video_id, lambda count: self.events.put((self._show_count, count)))
            if threads:
                writer = write_csv if filepath.lower().endswith(".csv") else write_txt
                writer(filepath, threads)
            return bool(threads)

        self.status.config(text="Kommentare werden geladen …")
        self._run_in_background(download, lambda found: self._finished(found, filepath))

    def _finished(self, found, filepath):
        self._set_busy(False)
        if not found:
            messagebox.showinfo("Info", "Keine Kommentare gefunden.")
            return
        self.entry.delete(0, tk.END)
        messagebox.showinfo("Erfolg", f"Kommentare gespeichert als:\n{filepath}")

    def _failed(self, message):
        self._set_busy(False)
        messagebox.showerror("Fehler", f"Fehler beim Herunterladen:\n{message}")

    def _show_count(self, count):
        self.status.config(text=f"{count} Kommentare geladen …")

    def _set_busy(self, busy):
        self.button.config(state="disabled" if busy else "normal")
        if busy:
            self.loader.pack()
            self.status.pack()
            self.loader.start()
        else:
            self.loader.stop()
            self.loader.pack_forget()
            self.status.pack_forget()
            self.status.config(text="")

    def _run_in_background(self, work, on_done):
        api_key = self.api_key

        def run():
            try:
                result = work()
            except Exception as e:
                self.events.put((self._failed, describe_error(e, api_key)))
            else:
                self.events.put((on_done, result))

        threading.Thread(target=run, daemon=True).start()

    def _poll_events(self):
        # Vor der Verarbeitung neu planen: die Callbacks öffnen modale Dialoge
        self.root.after(100, self._poll_events)
        try:
            callback, value = self.events.get_nowait()
        except queue.Empty:
            return
        callback(value)


def selftest():
    """Prüft im Build, ob alle benötigten Dateien in der Exe stecken."""
    build("youtube", "v3", developerKey="selftest").commentThreads()
    root = tk.Tk()
    if sys.platform == "win32":
        root.iconbitmap(default=resource_path("favicon.ico"))
    else:
        tk.PhotoImage(file=resource_path("icon.png"))
    App(root)
    show_help(root)
    root.update()
    root.destroy()


def main():
    if "--selftest" in sys.argv:
        selftest()
        return
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
