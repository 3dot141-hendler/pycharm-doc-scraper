[Português](README.pt-br.md) | [Español](README.es.md) | [Deutsch](README.de.md)

[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)]()

# PyCharm Documentation Scraper (PcDS) v: 0.83

## About the Project

This project is an automated and robust *web scraper* built in Python. Its main objective is to extract the official and complete JetBrains PyCharm documentation (over 1,100 articles) and compile it into a series of lightweight and organized PDF volumes (Tomos).

The motivation behind this tool was to create a high-quality knowledge base, structured and optimized specifically to be consumed by Document Analysis Artificial Intelligences (like Google NotebookLM), respecting file size limits without sacrificing the readability of code and images.

## The Target Site Architecture

The JetBrains documentation is not an ordinary static site. It is a modern *Single Page Application* (SPA), built using React and aggressive performance optimization techniques, which imposed three major obstacles for traditional data extraction:

1. **Severe Lazy Loading in the DOM:** The side navigation menu (which contains the hierarchy of all articles) does not exist in the initial page's source code. Child links are only injected into the DOM (Document Object Model) by React at the moment the user interacts with the expansion elements.
2. **Image Resolution Trap (`srcset`):** To load the page faster, the site uses the `srcset` tag for images, delivering thumbnails by default and loading high-definition versions on demand. Traditional PDF converters end up capturing low-quality versions.
3. **Orphan Pages:** Some valid documentation articles are not linked in the visual menu, existing only in the site's XML map (`sitemap.xml`).

## Methodology and Solutions

To overcome the SPA limitations and generate clean material, the project was structured with a modular architecture based on responsibilities, divided into specialized modules:

* **JavaScript Injection via Selenium (`navigator.py`):** Instead of reading incomplete HTML, the script uses Selenium in *headless* mode to open a real browser. An asynchronous JavaScript script is injected directly into the page to traverse the DOM, trigger custom click events on expansion elements, and force React to render the complete link tree before extraction.
* **Cleanup and High-Resolution Image Recovery (`pdf_engine.py`):** Each HTML page goes through a strict sanitization process. Irrelevant elements such as menus, footers, and scripts are removed, preserving only useful content. An algorithm analyzes the `srcset` attributes, identifies the highest resolution URL, and sets it as the main source before conversion.
* **Data Cross-referencing (`sitemap.py` and `main.py`):** The URL list extracted via the interface is cross-referenced with `sitemap.xml` data, ensuring that orphan pages are included in the final set.
* **Optimized PDF Engine (`pdf_engine.py`):** Using `pdfkit` (wkhtmltopdf) and `PyPDF2`, the system converts the contents and consolidates the files into organized volumes.
* **Intelligent Size-based Slicing:** Volumes are divided based on total size in megabytes, rather than page count, ensuring greater uniformity and compatibility with analysis tools that have processing limits.

## Prerequisites and Installation

This project is cross-platform (Windows, Linux, macOS). The `webdriver-manager` automatically manages the browser driver, but the following requirements must be met:

### 1. Operating System Dependencies

- Google Chrome installed
- `wkhtmltopdf` installed and available in the PATH

Example (Ubuntu/Debian):
```bash
sudo apt install google-chrome-stable wkhtmltopdf

```

### 2. Python Dependencies
Install the required libraries:

```bash
pip install -r requirements.txt

```

## Quick Start

```bash
# Clone
git clone [https://github.com/3dot141-hendler/pycharm-doc-scraper.git](https://github.com/3dot141-hendler/pycharm-doc-scraper.git)
cd pycharm-doc-scraper

# Install dependencies
pip install -r requirements.txt

# Run
python main.py

```
## Structure

```bash
PcDS/
│
├── core/                   # Extraction and processing engines
│   ├── navigator.py        # JavaScript/Selenium interaction and DOM extraction
│   ├── pdf_engine.py       # HTML sanitization, download, and PDF rendering
│   └── sitemap.py          # Redundancy processing via XML
│
├── utils/                  # Cross-cutting tools and support
│   ├── config.py           # Route management and binary paths
│   ├── i18n.py             # Dynamic internationalization dictionary
│   └── logger.py           # Terminal log formatting and injection
│
├── main.py                 # Central orchestrator and user interface
├── requirements.txt        # Python dependencies manifest
└── README.md               # Main repository documentation

```
## License
Distributed under the MIT License. See `LICENSE` for more information.
