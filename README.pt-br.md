[English](README.md) | [Español](README.es.md) | [Deutsch](README.de.md)

[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)]()

# PyCharm Documentation Scraper (PcDS) v: 0.83

## Sobre o Projeto

Este projeto é um *web scraper* automatizado e robusto construído em Python. Seu objetivo principal é extrair a documentação oficial e completa do JetBrains PyCharm (mais de 1.100 artigos) e compilá-la em uma série de volumes PDF leves e organizados (Tomos).

A motivação por trás desta ferramenta foi criar uma base de conhecimento de alta qualidade, estruturada e otimizada especificamente para ser consumida por Inteligências Artificiais de análise de documentos (como o Google NotebookLM), respeitando limites de tamanho de arquivo sem sacrificar a legibilidade de códigos e imagens.

##  A Arquitetura do Site Alvo

A documentação da JetBrains não é um site estático comum. Ela é uma *Single Page Application* (SPA) moderna, construída utilizando React e técnicas agressivas de otimização de performance, o que impôs três grandes obstáculos para a extração tradicional de dados:

1. **Lazy Loading Severo no DOM:** O menu de navegação lateral (que contém a hierarquia de todos os artigos) não existe no código fonte da página inicial. Os links filhos só são injetados no DOM (Document Object Model) pelo React no momento em que o usuário interage com os elementos de expansão.
2. **Armadilha de Resolução de Imagens (`srcset`):** Para carregar a página mais rápido, o site utiliza a tag `srcset` nas imagens, entregando miniaturas por padrão e carregando versões em alta definição sob demanda. Conversores de PDF tradicionais acabam capturando versões de baixa qualidade.
3. **Páginas Órfãs:** Alguns artigos válidos da documentação não estão linkados no menu visual, existindo apenas no mapa XML do site (`sitemap.xml`).

## A Metodologia e Soluções

Para superar as limitações da SPA e gerar um material limpo, o projeto foi estruturado com uma arquitetura modular baseada em responsabilidades, dividida em módulos especializados:

* **Injeção de JavaScript via Selenium (`navigator.py`):** Em vez de ler um HTML incompleto, o script utiliza o Selenium em modo *headless* para abrir um navegador real. Um script assíncrono em JavaScript é injetado diretamente na página para percorrer o DOM, disparar eventos de clique customizados nos elementos de expansão e forçar o React a renderizar a árvore completa de links antes da extração.
* **Limpeza e Recuperação de Imagens em Alta Resolução (`pdf_engine.py`):** Cada página HTML passa por um processo de sanitização rigoroso. Elementos irrelevantes como menus, rodapés e scripts são removidos, preservando apenas o conteúdo útil. Um algoritmo analisa os atributos `srcset`, identifica a URL de maior resolução e a define como fonte principal antes da conversão.
* **Cruzamento de Dados (`sitemap.py` e `main.py`):** A lista de URLs extraída via interface é cruzada com os dados do `sitemap.xml`, garantindo que páginas órfãs sejam incluídas no conjunto final.
* **Motor PDF Otimizado (`pdf_engine.py`):** Utilizando `pdfkit` (wkhtmltopdf) e `PyPDF2`, o sistema converte os conteúdos e consolida os arquivos em volumes organizados.
* **Fatiamento Inteligente por Tamanho:** Os volumes são divididos com base no tamanho total em megabytes, e não pelo número de páginas, garantindo maior uniformidade e compatibilidade com ferramentas de análise que possuem limites de processamento.

## Pré-requisitos e Instalação

Este projeto é multiplataforma (Windows, Linux, macOS). O `webdriver-manager` gerencia automaticamente o driver do navegador, mas é necessário garantir os seguintes requisitos:

### 1. Dependências do Sistema Operacional

- Google Chrome instalado
- `wkhtmltopdf` instalado e disponível no PATH

Exemplo (Ubuntu/Debian):

```bash
sudo apt install google-chrome-stable wkhtmltopdf

```

### 2. Dependências do Python

Instale as bibliotecas necessárias:

```bash

pip install -r requirements.txt

```
## Quick Start

```bash
# Clone
git clone [https://github.com/3dot141-hendler/pycharm-doc-scraper.git](https://github.com/3dot141-hendler/pycharm-doc-scraper.git)
cd pycharm-doc-scraper

# Instalar dependências
pip install -r requirements.txt

# Executar
python main.py

```
## Estrutura

```bash
PcDS/
│
├── core/                   # Motores de extração e processamento
│   ├── navigator.py        # Interação JavaScript/Selenium e extração de DOM
│   ├── pdf_engine.py       # Sanitização HTML, download e renderização PDF
│   └── sitemap.py          # Processamento de redundância via XML
│
├── utils/                  # Ferramentas transversais e suporte
│   ├── config.py           # Gestão de rotas e caminhos de binários
│   ├── i18n.py             # Dicionário de internacionalização dinâmica
│   └── logger.py           # Formatação e injeção de logs no terminal
│
├── main.py                 # Orquestrador central e interface de utilizador
├── requirements.txt        # Manifesto de dependências do Python
└── README.md               # Documentação principal do repositório
```

## Licença

Distribuído sob a licença MIT. Veja `LICENSE` para mais informações.