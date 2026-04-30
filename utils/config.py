import os
import shutil
import pdfkit
import platform
from pathlib import Path


class Config:
    def __init__(self, base_dir="pycharm_documentation"):
        self.output_dir = base_dir
        self.pdf_temp_dir = os.path.join(base_dir, "pdfs_temp")
        self.base_url = "https://www.jetbrains.com/help/pycharm/getting-started.html"
        self.sitemap_url = "https://www.jetbrains.com/help/pycharm/sitemap.xml"
        self.num_tomos = 24

        self._prepare_folders()
        self.pdf_config = self._init_pdf_config()

    def _prepare_folders(self):
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)
        Path(self.pdf_temp_dir).mkdir(parents=True, exist_ok=True)

    def _init_pdf_config(self):
        # 1. Tenta achar o programa automaticamente (Funciona no Linux, Mac e Windows bem configurado)
        caminho_sistema = shutil.which('wkhtmltopdf')
        if caminho_sistema:
            return pdfkit.configuration(wkhtmltopdf=caminho_sistema)

        # 2. Plano B (Fallback): Se for Windows e o usuário não colocou no PATH do sistema
        if platform.system() == 'Windows':
            paths = [r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe',
                     r'C:\Program Files (x86)\wkhtmltopdf\bin\wkhtmltopdf.exe']
            for p in paths:
                if os.path.exists(p):
                    return pdfkit.configuration(wkhtmltopdf=p)

        raise FileNotFoundError("wkhtmltopdf não encontrado. Instale-o no seu sistema operacional.")