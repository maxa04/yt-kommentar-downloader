<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="icon.png">
    <source media="(prefers-color-scheme: light)" srcset="icon.png">
    <img alt="Programmsymbol: Sprechblase mit Download-Pfeil" src="icon.png" width="100">
  </picture>

  <h1>YouTube Kommentar Downloader</h1>
  <p>Alle Kommentare eines Videos samt Antworten in einer Datei, ohne endloses Scrollen.</p>
</div>

<div align="center">

[![Lizenz: MIT][license-shield]][license-url]
[![Release][release-shield]][release-url]
[![Downloads][downloads-shield]][release-url]
[![Plattform][platform-shield]][release-url]

</div>

<div align="center">
  <a href="#schnellstart">Schnellstart</a> &middot;
  <a href="HILFE.md">Anleitung</a> &middot;
  <a href="https://github.com/maxa04/yt-kommentar-downloader/releases/latest">Download</a> &middot;
  <a href="https://github.com/maxa04/yt-kommentar-downloader/issues/new">Fehler melden</a>
</div>

---

## Wozu das Ganze?

YouTube lädt Kommentare nur häppchenweise, und Antworten musst du einzeln aufklappen.
Wenn du die Kommentare eines Videos durchsuchen, auswerten oder aufbewahren willst,
holt dir dieses Programm alles auf einmal in eine Datei auf deinem Rechner.

## Funktionen

- **Vollständig:** alle Kommentare und Antworten, auch bei Videos mit sehr vielen davon
- **Bereit zum Auswerten:** gut lesbare Textdatei oder CSV für Excel und LibreOffice
- **Ohne Programmierkenntnisse:** Fenster mit einem Eingabefeld, fertige Downloads für Windows und Linux
- **Jede gängige Adresse:** Video-ID, normale URL, youtu.be-Link, Shorts oder Livestream
- **Sicher in der Tabellenkalkulation:** Kommentare werden nicht als Formel ausgeführt
- **Dein Schlüssel bleibt bei dir:** Anfragen gehen nur an die YouTube-Schnittstelle von Google

## Wann es passt

Passt, wenn du Rückmeldungen zu einem Video sammeln, Kommentare für eine Auswertung
brauchst oder eine Diskussion archivieren willst.

Nicht gedacht für ganze Kanäle oder Playlists (immer ein Video pro Durchlauf), private
Videos oder das Herunterladen der Videos selbst.

## Schnellstart

1. Programm aus dem [neuesten Release](https://github.com/maxa04/yt-kommentar-downloader/releases/latest) laden und starten (siehe [Installation](#installation)).
2. Unter *Einstellungen* deinen YouTube-API-Schlüssel eintragen.
3. Video-ID oder URL einfügen, *Kommentare herunterladen* klicken und den Speicherort wählen.

Den Schlüssel brauchst du selbst. Er ist kostenlos, du benötigst dafür ein Google-Konto.
→ [Schlüssel Schritt für Schritt erstellen](HILFE.md#api-schlüssel-erstellen-kostenlos)

## Installation

| System | Datei im Release |
|--------|------------------|
| Windows | `Youtube-Kommentar-Downloader.exe` |
| Linux (x86_64) | `youtube-kommentar-downloader-linux-x86_64.tar.gz` |

**Windows:** Die `.exe` starten. Sie ist nicht digital signiert, deshalb kann Windows warnen.
Über *Weitere Informationen* → *Trotzdem ausführen* startet sie. Lade sie nur von der
offiziellen Release-Seite.

**Linux:**

```bash
tar -xzf youtube-kommentar-downloader-linux-x86_64.tar.gz
./youtube-kommentar-downloader
```

Jedes Release enthält die Datei `SHA256SUMS`, mit der du den Download prüfen kannst.

### Aus dem Quelltext

Du brauchst Python 3.10 oder neuer mit Tkinter (Ubuntu/Debian: `sudo apt install python3-tk`).

```bash
git clone https://github.com/maxa04/yt-kommentar-downloader.git
cd yt-kommentar-downloader
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python Youtube-Kommentar-Downloader.py
```

## Ausgabe

Das Format wählst du im Speichern-Dialog. So sieht eine Textdatei aus (Beispiel mit erfundenen Namen):

```text
Anna: Super erklärt, danke!
	Ben (Antwort): Dem schließe ich mich an.

Chris: Kommt noch ein zweiter Teil?
```

Die CSV-Datei hat die Spalten `Autor`, `Kommentar` und `AntwortAuf`.

## Gut zu wissen

Google erlaubt standardmäßig 10.000 Einheiten pro Tag. Eine Abfrage kostet eine Einheit
und liefert bis zu 100 Kommentare.
→ [Kontingent, häufige Meldungen und Datenschutz](HILFE.md#kontingent)

Heruntergeladene Kommentare enthalten Namen anderer Personen. Gehe verantwortungsvoll
damit um (DSGVO) und beachte die
[Nutzungsbedingungen der YouTube-API](https://developers.google.com/youtube/terms/api-services-terms-of-service).

## Mitmachen

Fehler und Wünsche bitte als [Issue](https://github.com/maxa04/yt-kommentar-downloader/issues) melden.
Vor einem Pull Request die Tests ausführen:

```bash
pip install -r requirements-dev.txt
pytest
```

Ein Tag `vX.Y` baut beide Programme über GitHub Actions und erstellt das Release.

## Lizenz

[MIT](LICENSE). Dieses Projekt ist nicht mit YouTube oder Google verbunden und wird nicht von ihnen unterstützt.

---

Crafted with [Readme Craft](https://github.com/motiful/readme-craft)

[license-shield]: https://img.shields.io/github/license/maxa04/yt-kommentar-downloader
[license-url]: LICENSE
[release-shield]: https://img.shields.io/github/v/release/maxa04/yt-kommentar-downloader
[release-url]: https://github.com/maxa04/yt-kommentar-downloader/releases/latest
[downloads-shield]: https://img.shields.io/github/downloads/maxa04/yt-kommentar-downloader/total
[platform-shield]: https://img.shields.io/badge/Plattform-Windows%20%7C%20Linux-lightgrey
