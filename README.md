# YouTube Kommentar Downloader

Ein kleines Programm mit grafischer Oberfläche, das alle Kommentare eines YouTube-Videos
samt Antworten als Text- oder CSV-Datei speichert. Für Windows und Linux.

## Funktionen
- Video-ID oder URL einfügen (auch Shorts und youtu.be-Links)
- Alle Kommentare und Antworten, über alle Seiten hinweg
- Export als TXT oder CSV
- Verständliche Fehlermeldungen, API-Schlüssel bleibt lokal

## Installation
Die Datei für dein System aus dem neuesten [Release](../../releases/latest) laden.

- **Windows:** `Youtube-Kommentar-Downloader.exe` starten.
- **Linux (x86_64):**
  ```
  tar -xzf youtube-kommentar-downloader-linux-x86_64.tar.gz
  ./youtube-kommentar-downloader
  ```

Du brauchst einen eigenen, kostenlosen YouTube-API-Schlüssel.
Die Schritt-für-Schritt-Anleitung steht in der [Hilfe](HILFE.md) und im Programm unter *Hilfe*.

## Aus dem Quelltext starten
Python 3.10 oder neuer mit Tkinter (Ubuntu/Debian: `sudo apt install python3-tk`).

```
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python Youtube-Kommentar-Downloader.py
```

## Entwicklung
```
pip install -r requirements-dev.txt
pytest
```
Ein Tag `vX.Y` baut beide Programme über GitHub Actions und erstellt das Release.

## Hinweis
Dieses Projekt ist nicht mit YouTube oder Google verbunden.

## Lizenz
[MIT](LICENSE)
