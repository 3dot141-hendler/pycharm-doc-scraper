[English](README.md) | [Português](README.pt-br.md) | [Deutsch](README.de.md)

[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)]()

# PyCharm Documentation Scraper (PcDS) v: 0.83

## Sobre el Proyecto

Este proyecto es un *web scraper* automatizado y robusto construido en Python. Su objetivo principal es extraer la documentación oficial y completa de JetBrains PyCharm (más de 1.100 artículos) y compilarla en una serie de volúmenes PDF ligeros y organizados (Tomos).

La motivación detrás de esta herramienta fue crear una base de conocimientos de alta calidad, estructurada y optimizada específicamente para ser consumida por Inteligencias Artificiales de análisis de documentos (como Google NotebookLM), respetando los límites de tamaño de archivo sin sacrificar la legibilidad de códigos e imágenes.

## La Arquitectura del Sitio Objetivo

La documentación de JetBrains no es un sitio estático común. Es una *Single Page Application* (SPA) moderna, construida utilizando React y técnicas agresivas de optimización de rendimiento, lo que impuso tres grandes obstáculos para la extracción tradicional de datos:

1. **Carga Diferida (Lazy Loading) Severa en el DOM:** El menú de navegación lateral (que contiene la jerarquía de todos los artículos) no existe en el código fuente de la página inicial. Los enlaces secundarios solo son inyectados en el DOM (Document Object Model) por React en el momento en que el usuario interactúa con los elementos de expansión.
2. **Trampa de Resolución de Imágenes (`srcset`):** Para cargar la página más rápido, el sitio utiliza la etiqueta `srcset` en las imágenes, entregando miniaturas por defecto y cargando versiones en alta definición bajo demanda. Los convertidores de PDF tradicionales terminan capturando versiones de baja calidad.
3. **Páginas Huérfanas:** Algunos artículos válidos de la documentación no están enlazados en el menú visual, existiendo únicamente en el mapa XML del sitio (`sitemap.xml`).

## Metodología y Soluciones

Para superar las limitaciones de la SPA y generar un material limpio, el proyecto se estructuró con una arquitectura modular basada en responsabilidades, dividida en módulos especializados:

* **Inyección de JavaScript vía Selenium (`navigator.py`):** En lugar de leer un HTML incompleto, el script utiliza Selenium en modo *headless* para abrir un navegador real. Se inyecta un script asíncrono en JavaScript directamente en la página para recorrer el DOM, disparar eventos de clic personalizados en los elementos de expansión y forzar a React a renderizar el árbol de enlaces completo antes de la extracción.
* **Limpieza y Recuperación de Imágenes en Alta Resolución (`pdf_engine.py`):** Cada página HTML pasa por un proceso de sanitización riguroso. Elementos irrelevantes como menús, pies de página y scripts son eliminados, preservando solo el contenido útil. Un algoritmo analiza los atributos `srcset`, identifica la URL de mayor resolución y la define como fuente principal antes de la conversión.
* **Cruce de Datos (`sitemap.py` y `main.py`):** La lista de URLs extraída vía interfaz se cruza con los datos de `sitemap.xml`, garantizando que las páginas huérfanas se incluyan en el conjunto final.
* **Motor PDF Optimizado (`pdf_engine.py`):** Utilizando `pdfkit` (wkhtmltopdf) y `PyPDF2`, el sistema convierte los contenidos y consolida los archivos en volúmenes organizados.
* **Segmentación Inteligente por Tamaño:** Los volúmenes se dividen en base al tamaño total en megabytes, y no por el número de páginas, garantizando una mayor uniformidad y compatibilidad con herramientas de análisis que poseen límites de procesamiento.

## Requisitos Previos e Instalación

Este proyecto es multiplataforma (Windows, Linux, macOS). El `webdriver-manager` gestiona automáticamente el controlador del navegador, pero es necesario asegurar los siguientes requisitos:

### 1. Dependencias del Sistema Operativo

- Google Chrome instalado
- `wkhtmltopdf` instalado y disponible en el PATH

Ejemplo (Ubuntu/Debian):
```bash
sudo apt install google-chrome-stable wkhtmltopdf

```



### 2. Dependencias de Python
Instale las bibliotecas necesarias:

```bash
pip install -r requirements.txt

```

## Quick Start

```bash
# Clonar
git clone [https://github.com/3dot141-hendler/pycharm-doc-scraper.git](https://github.com/3dot141-hendler/pycharm-doc-scraper.git)
cd pycharm-doc-scraper

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar
python main.py

```
## Estructura

```bash
PcDS/
│
├── core/                   # Motores de extracción y procesamiento
│   ├── navigator.py        # Interacción JavaScript/Selenium y extracción del DOM
│   ├── pdf_engine.py       # Sanitización HTML, descarga y renderizado PDF
│   └── sitemap.py          # Procesamiento de redundancia vía XML
│
├── utils/                  # Herramientas transversales y soporte
│   ├── config.py           # Gestión de rutas y ubicaciones de binarios
│   ├── i18n.py             # Diccionario de internacionalización dinámica
│   └── logger.py           # Formateo e inyección de logs en la terminal
│
├── main.py                 # Orquestador central e interfaz de usuario
├── requirements.txt        # Manifiesto de dependencias de Python
└── README.md               # Documentación principal del repositorio

```
## Licencia
Distribuido bajo la licencia MIT. Consulte `LICENSE` para más información.
