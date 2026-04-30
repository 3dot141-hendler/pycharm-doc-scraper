[English](README.md) | [Português](README.pt-br.md) | [Español](README.es.md)

[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)]()

# PyCharm Documentation Scraper (PcDS) v: 0.83

## Über das Projekt

Dieses Projekt ist ein automatisierter und robuster *Web Scraper*, der in Python geschrieben wurde. Sein Hauptziel ist es, die offizielle und vollständige JetBrains PyCharm-Dokumentation (über 1.100 Artikel) zu extrahieren und in einer Reihe von leichten und gut organisierten PDF-Bänden (Tomos) zu kompilieren.

Die Motivation hinter diesem Tool bestand darin, eine qualitativ hochwertige Wissensbasis zu schaffen, die speziell für die Verarbeitung durch Künstliche Intelligenzen zur Dokumentenanalyse (wie Google NotebookLM) strukturiert und optimiert ist. Dabei werden Dateigrößenbeschränkungen eingehalten, ohne die Lesbarkeit von Code und Bildern zu beeinträchtigen.

## Die Architektur der Ziel-Website

Die JetBrains-Dokumentation ist keine gewöhnliche statische Website. Es handelt sich um eine moderne *Single Page Application* (SPA), die mit React und aggressiven Leistungsoptimierungstechniken erstellt wurde. Dies stellte drei große Hindernisse für die traditionelle Datenextraktion dar:

1. **Starkes Lazy Loading im DOM:** Das seitliche Navigationsmenü (das die Hierarchie aller Artikel enthält) existiert nicht im Quellcode der Startseite. Untergeordnete Links werden erst in dem Moment von React in das DOM (Document Object Model) injiziert, in dem der Benutzer mit den Erweiterungselementen interagiert.
2. **Bildauflösungs-Falle (`srcset`):** Um die Seite schneller zu laden, verwendet die Website das `srcset`-Tag für Bilder, liefert standardmäßig Miniaturansichten und lädt hochauflösende Versionen auf Anfrage. Herkömmliche PDF-Konverter erfassten letztendlich Versionen in geringer Qualität.
3. **Verwaiste Seiten:** Einige gültige Dokumentationsartikel sind nicht im visuellen Menü verlinkt und existieren nur in der XML-Sitemap der Website (`sitemap.xml`).

## Methodik und Lösungen

Um die Einschränkungen der SPA zu überwinden und sauberes Material zu generieren, wurde das Projekt mit einer modularen, auf Verantwortlichkeiten basierenden Architektur strukturiert, die in spezialisierte Module unterteilt ist:

* **JavaScript-Injektion über Selenium (`navigator.py`):** Anstatt unvollständiges HTML zu lesen, verwendet das Skript Selenium im *Headless*-Modus, um einen echten Browser zu öffnen. Ein asynchrones JavaScript-Skript wird direkt in die Seite injiziert, um das DOM zu durchlaufen, benutzerdefinierte Klickereignisse auf Erweiterungselementen auszulösen und React zu zwingen, den vollständigen Link-Baum vor der Extraktion zu rendern.
* **Bereinigung und Wiederherstellung hochauflösender Bilder (`pdf_engine.py`):** Jede HTML-Seite durchläuft einen strengen Bereinigungsprozess. Irrelevante Elemente wie Menüs, Fußzeilen und Skripte werden entfernt, sodass nur nützliche Inhalte erhalten bleiben. Ein Algorithmus analysiert die `srcset`-Attribute, identifiziert die URL mit der höchsten Auflösung und legt sie vor der Konvertierung als Hauptquelle fest.
* **Datenabgleich (`sitemap.py` und `main.py`):** Die über die Schnittstelle extrahierte URL-Liste wird mit den Daten von `sitemap.xml` abgeglichen. Dadurch wird sichergestellt, dass verwaiste Seiten in den endgültigen Datensatz aufgenommen werden.
* **Optimierte PDF-Engine (`pdf_engine.py`):** Mithilfe von `pdfkit` (wkhtmltopdf) und `PyPDF2` konvertiert das System die Inhalte und fasst die Dateien in organisierten Bänden zusammen.
* **Intelligente Aufteilung nach Dateigröße:** Die Bände werden auf Grundlage der Gesamtgröße in Megabyte und nicht nach der Seitenanzahl aufgeteilt. Dies gewährleistet eine größere Einheitlichkeit und Kompatibilität mit Analysetools, die Verarbeitungsgrenzen haben.

## Voraussetzungen und Installation

Dieses Projekt ist plattformübergreifend (Windows, Linux, macOS). Der `webdriver-manager` verwaltet den Browser-Treiber automatisch, aber die folgenden Voraussetzungen müssen erfüllt sein:

### 1. Betriebssystem-Abhängigkeiten

- Google Chrome installiert
- `wkhtmltopdf` installiert und im PATH verfügbar

Beispiel (Ubuntu/Debian):
```bash
sudo apt install google-chrome-stable wkhtmltopdf

```



### 2. Python-Abhängigkeiten
Installieren Sie die erforderlichen Bibliotheken:

```bash
pip install -r requirements.txt

```

## Quick Start

```bash
# Klonen
git clone [https://github.com/3dot141-hendler/pycharm-doc-scraper.git](https://github.com/3dot141-hendler/pycharm-doc-scraper.git)
cd pycharm-doc-scraper

# Abhängigkeiten installieren
pip install -r requirements.txt

# Ausführen
python main.py

```
## Struktur

```bash
PcDS/
│
├── core/                   # Extraktions- und Verarbeitungs-Engines
│   ├── navigator.py        # JavaScript/Selenium-Interaktion und DOM-Extraktion
│   ├── pdf_engine.py       # HTML-Bereinigung, Download und PDF-Rendering
│   └── sitemap.py          # Redundanzverarbeitung über XML
│
├── utils/                  # Übergreifende Tools und Support
│   ├── config.py           # Routenverwaltung und Binärpfade
│   ├── i18n.py             # Dynamisches Internationalisierungs-Wörterbuch
│   └── logger.py           # Terminal-Log-Formatierung und Injektion
│
├── main.py                 # Zentraler Orchestrator und Benutzeroberfläche
├── requirements.txt        # Python-Abhängigkeitsmanifest
└── README.md               # Hauptdokumentation des Repositorys

```
## Lizenz
Veröffentlicht unter der MIT-Lizenz. Weitere Informationen finden Sie unter `LICENSE` 
