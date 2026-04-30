import os
import requests
import time
import pdfkit
from bs4 import BeautifulSoup
from PyPDF2 import PdfMerger, PdfReader
import logging
from utils.logger import Logger

# Silencia avisos de caracteres ilegais do PyPDF2
logging.getLogger("PyPDF2").setLevel(logging.ERROR)


class PDFEngine:
    def __init__(self, config, i18n):
        self.config = config
        self.i18n = i18n
        self.pdf_files = []
        self.errors = []
        self.processed = 0

        # MUDANÇA AQUI: Adição das flags 'no-outline', 'disable-javascript' e links.
        # Isso força o wkhtmltopdf a gerar um arquivo estruturalmente "achatado".
        self.options = {
            'margin-top': '15mm', 'margin-bottom': '15mm',
            'margin-left': '12mm', 'margin-right': '12mm',
            'page-size': 'A4', 'encoding': 'UTF-8', 'quiet': '',
            'image-quality': 80,
            'no-outline': '',              # Remove a árvore de sumário/bookmarks (Causa #1 de loop em IAs)
            'disable-javascript': '',      # Impede a injeção de qualquer motor de script no PDF
            'disable-external-links': '',  # Transforma links externos em texto puro
            'disable-internal-links': ''   # Remove âncoras de navegação interna
        }

    def _clean_html(self, html, url):
        soup = BeautifulSoup(html, 'html.parser')

        for tag in soup(['script', 'style', 'nav', 'footer', 'aside', 'button', 'iframe', 'header']):
            tag.decompose()

        main = soup.find('main') or soup.find('article') or soup.find('body')

        for img in main.find_all('img'):
            if img.get('srcset'):
                try:
                    sources = img['srcset'].split(',')
                    best_src = sources[-1].strip().split(' ')[0]
                    img['src'] = best_src
                except:
                    pass
                del img['srcset']

        return f"<html><body>{str(main)}</body></html>"

    def convert_url(self, url, index, total, max_retries=3):
        title_hint = url.split('/')[-1].replace('.html', '')[:50]

        Logger.info(self.i18n.get('engine_downloading', index=index, total=total, title=title_hint))

        for tentativa in range(1, max_retries + 1):
            try:
                res = requests.get(url, timeout=30)
                if res.status_code != 200:
                    if tentativa == max_retries:
                        Logger.error(self.i18n.get('engine_http_error', code=res.status_code, retries=max_retries))
                        return None

                    Logger.warning(self.i18n.get('engine_retry', attempt=tentativa, total=max_retries))
                    time.sleep(2)
                    continue

                clean = self._clean_html(res.text, url)
                path = os.path.join(self.config.pdf_temp_dir, f"{index:06d}_{title_hint}.pdf")

                pdfkit.from_string(clean, path, options=self.options, configuration=self.config.pdf_config)

                self.pdf_files.append(path)
                self.processed += 1
                return path

            except Exception as e:
                if tentativa == max_retries:
                    self.errors.append(url)
                    Logger.error(self.i18n.get('engine_fail', error=str(e)))
                    return None

                Logger.warning(self.i18n.get('engine_reconnect', attempt=tentativa, total=max_retries))
                time.sleep(3)

    def merge_tomo(self, pdf_list, tomo_number):
        merger = PdfMerger()
        for pdf in pdf_list:
            merger.append(pdf)

        filename = f"PyCharm_2026.1_Tomo_{tomo_number}.pdf"
        output_path = os.path.join(self.config.output_dir, filename)
        merger.write(output_path)
        merger.close()

        size = os.path.getsize(output_path) / (1024 * 1024)
        try:
            pages = len(PdfReader(output_path).pages)
        except:
            pages = 0

        return filename, size, pages