import os
import time
import shutil
from utils.config import Config
from utils.logger import Logger
from utils.i18n import I18n
from core.sitemap import SitemapReader
from core.navigator import MenuNavigator
from core.pdf_engine import PDFEngine


class ScraperOrchestrator:
    def __init__(self):
        # 1. Cabeçalho estático e fixo (não depende de tradução)
        print("\n" + "=" * 70)
        print(" PyCharm Documentation Scraper (PcDS) - π-hendler v:0.83 ")
        print("=" * 70)

        # 2. Seleção de idioma logo abaixo
        self.lang_code = self._choose_language()
        self.i18n = I18n(self.lang_code)

        self.config = Config()

        # Passagem do i18n para as classes que o utilizam
        self.sitemap_reader = SitemapReader(self.config, self.i18n)
        self.navigator = MenuNavigator(self.config, self.i18n)
        self.pdf_engine = PDFEngine(self.config, self.i18n)

    def _choose_language(self):
        # Formato solicitado: opções numa linha e prompt na outra
        print("1: Português | 2: English | 3: Deutsch | 4: Español")
        choice = input("Select language (1-4) : ").strip()
        mapping = {'1': 'pt', '2': 'en', '3': 'de', '4': 'es'}
        return mapping.get(choice, 'pt')

    def _get_user_tomos(self):
        print("\n" + "!" * 70)
        Logger.warning(self.i18n.get('tomo_recommend'))
        print("!" * 70 + "\n")

        while True:
            try:
                entrada = input(self.i18n.get('tomo_prompt')).strip()
                if not entrada:
                    Logger.info("24")
                    return 24

                num = int(entrada)
                if num > 0:
                    return num
                else:
                    Logger.error(self.i18n.get('error_num_zero'))
            except ValueError:
                Logger.error(self.i18n.get('error_invalid'))

    def _clean_old_tomos(self):
        """Varre a pasta de saída e apaga os Tomos finais gerados em runs anteriores."""
        if not os.path.exists(self.config.output_dir):
            return

        Logger.info(self.i18n.get('initial_cleanup'))
        removed_count = 0

        for filename in os.listdir(self.config.output_dir):
            if filename.startswith("PyCharm") and filename.endswith(".pdf"):
                file_path = os.path.join(self.config.output_dir, filename)
                try:
                    os.remove(file_path)
                    removed_count += 1
                except Exception as e:
                    Logger.warning(f"Aviso ao tentar apagar {filename}: {e}")

        if removed_count > 0:
            Logger.success(self.i18n.get('initial_cleanup_done', count=removed_count))

    def run(self):
        self.config.num_tomos = self._get_user_tomos()
        start_time = time.time()

        # 3. Executar faxina inicial antes de começar o download
        self._clean_old_tomos()

        menu_urls = self.navigator.extract_menu_hierarchy()
        sitemap_urls = self.sitemap_reader.get_all_urls()

        Logger.info(self.i18n.get('sync_menu'))
        ordered_urls = list(menu_urls)
        seen = set(menu_urls)

        orphans = [url for url in sitemap_urls if url not in seen]
        orphans.sort()
        ordered_urls.extend(orphans)

        Logger.success(self.i18n.get('menu_main', count=len(menu_urls)))
        Logger.info(self.i18n.get('menu_orphans', count=len(orphans)))
        total_articles = len(ordered_urls)

        if total_articles == 0:
            Logger.error(self.i18n.get('error_no_urls'))
            return

        print("-" * 70)
        Logger.info(self.i18n.get('start_capture', total=total_articles))

        for i, url in enumerate(ordered_urls, 1):
            self.pdf_engine.convert_url(url, i, total_articles)

        print("-" * 70)
        Logger.info(self.i18n.get('merging', num=self.config.num_tomos))

        pdf_files = sorted(self.pdf_engine.pdf_files)
        total_size_bytes = sum(os.path.getsize(f) for f in pdf_files)

        if total_size_bytes == 0:
            Logger.error(self.i18n.get('error_no_pdf'))
            return

        target_size_bytes = total_size_bytes / self.config.num_tomos

        relatorio_tomos = []
        current_tomo_files = []
        current_tomo_size = 0
        tomo_index = 1

        for pdf in pdf_files:
            file_size = os.path.getsize(pdf)
            current_tomo_files.append(pdf)
            current_tomo_size += file_size

            if current_tomo_size >= target_size_bytes and tomo_index < self.config.num_tomos:
                Logger.progress(self.i18n.get('gen_tomo', index=tomo_index, total=self.config.num_tomos,
                                              count=len(current_tomo_files)))
                nome, tamanho, paginas = self.pdf_engine.merge_tomo(current_tomo_files, tomo_index)
                relatorio_tomos.append((nome, tamanho, paginas))

                current_tomo_files = []
                current_tomo_size = 0
                tomo_index += 1

        if current_tomo_files:
            Logger.progress(
                self.i18n.get('gen_tomo', index=tomo_index, total=self.config.num_tomos, count=len(current_tomo_files)))
            nome, tamanho, paginas = self.pdf_engine.merge_tomo(current_tomo_files, tomo_index)
            relatorio_tomos.append((nome, tamanho, paginas))

        elapsed = time.time() - start_time
        print("\n" + "=" * 70)
        print(self.i18n.get('final_report'))
        print("=" * 70)
        print(self.i18n.get('total_articles', count=self.pdf_engine.processed))
        print(self.i18n.get('exec_time', time=elapsed / 60) + "\n")

        for nome, tamanho, paginas in relatorio_tomos:
            print(f"  • {nome} -> {paginas} págs | {tamanho:.2f} MB")
        print("=" * 70)

        print(" " + self.i18n.get('cleanup'))
        try:
            shutil.rmtree(self.config.pdf_temp_dir)
            Logger.success(self.i18n.get('done'))
        except Exception as e:
            Logger.warning(f"Aviso: {e}")


if __name__ == "__main__":
    app = ScraperOrchestrator()
    app.run()