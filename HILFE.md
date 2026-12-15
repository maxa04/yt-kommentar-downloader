# Anleitung

## In drei Schritten
1. API-Schlüssel eintragen: Menü "Einstellungen" > "API-Schlüssel festlegen/ändern".
2. Video-ID oder Adresse (URL) des Videos in das Eingabefeld einfügen.
3. "Kommentare herunterladen" klicken (oder Eingabetaste) und den Speicherort wählen.

## API-Schlüssel erstellen (kostenlos)
Jeder braucht einen eigenen Schlüssel. Du benötigst dafür ein Google-Konto.
1. https://console.cloud.google.com/ öffnen und anmelden.
2. Oben ein neues Projekt anlegen.
3. "APIs & Dienste" > "Bibliothek": nach "YouTube Data API v3" suchen und aktivieren.
4. "APIs & Dienste" > "Anmeldedaten" > "Anmeldedaten erstellen" > "API-Schlüssel".
5. Den Schlüssel bearbeiten und unter "API-Einschränkungen" nur die YouTube Data API v3 erlauben.
6. Schlüssel kopieren und im Programm eintragen.

Den Schlüssel wie ein Passwort behandeln und nicht weitergeben.

## Video angeben
Möglich sind die 11-stellige Video-ID oder die ganze Adresse, zum Beispiel:
- rXUPwNKth4w
- https://www.youtube.com/watch?v=rXUPwNKth4w
- https://youtu.be/rXUPwNKth4w
- https://www.youtube.com/shorts/rXUPwNKth4w

## Ausgabeformate
Das Format wählst du im Speichern-Dialog.
- Textdatei (.txt): gut lesbar, Antworten sind unter dem Kommentar eingerückt.
- CSV-Datei (.csv): für Excel oder LibreOffice, Spalten "Autor", "Kommentar", "AntwortAuf".
In der CSV-Datei steht vor Einträgen, die mit = + - oder @ beginnen, ein Apostroph.
So führt die Tabellenkalkulation sie nicht als Formel aus.

## Kontingent
Google erlaubt standardmäßig 10.000 Einheiten pro Tag und Projekt.
Eine Abfrage kostet 1 Einheit und liefert bis zu 100 Kommentare. Kommentare mit
vielen Antworten brauchen zusätzliche Abfragen. Ist das Kontingent aufgebraucht,
geht es am nächsten Tag weiter (Zurücksetzung um Mitternacht kalifornischer Zeit).

## Häufige Meldungen
- "Der API-Schlüssel ist ungültig": Schlüssel neu kopieren, ohne Leerzeichen.
- "Kommentare deaktiviert": Der Kanal hat Kommentare für dieses Video abgeschaltet.
- "Video nicht gefunden oder privat": Adresse prüfen. Private Videos sind nicht abrufbar.
- "YouTube-API-Fehler 403": Ist die YouTube Data API v3 im Projekt aktiviert?
- Windows warnt beim Start ("Der Computer wurde durch Windows geschützt"):
  Das Programm ist nicht digital signiert. Über "Weitere Informationen" >
  "Trotzdem ausführen" startet es. Nur Dateien von der offiziellen Release-Seite verwenden.

## Datenschutz
Das Programm sendet Anfragen nur an die YouTube-Schnittstelle von Google.
Der API-Schlüssel bleibt auf deinem Rechner:
- Windows: %APPDATA%\youtube-kommentar-downloader
- Linux: ~/.config/youtube-kommentar-downloader

Heruntergeladene Kommentare enthalten Namen anderer Personen. Gehe verantwortungsvoll
damit um (DSGVO) und beachte die Nutzungsbedingungen der YouTube-API:
https://developers.google.com/youtube/terms/api-services-terms-of-service

Dieses Programm ist nicht mit YouTube oder Google verbunden und wird nicht von ihnen unterstützt.
