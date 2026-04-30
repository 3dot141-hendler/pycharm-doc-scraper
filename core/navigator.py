import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from utils.logger import Logger


class MenuNavigator:
    def __init__(self, config, i18n):
        self.url = config.base_url
        self.i18n = i18n

    def extract_menu_hierarchy(self):
        Logger.info(self.i18n.get('nav_start'))

        options = webdriver.ChromeOptions()
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        driver.set_script_timeout(300)

        try:
            driver.get(self.url)
            Logger.info(self.i18n.get('nav_wait'))
            time.sleep(6)

            driver.execute_script("let banner = document.querySelector('.ch2-container'); if (banner) banner.remove();")

            Logger.scan(self.i18n.get('nav_scan'))

            js_async = """
            var callback = arguments[arguments.length - 1];
            var lastLinkCount = 0;
            var stuckCount = 0;
            var masterLinks = [];

            var timer = setInterval(() => {
                var toc = document.querySelector('ul.toc[data-test="toc"], [data-test="toc"]');
                if (!toc) {
                    clearInterval(timer);
                    callback({error: "Menu não encontrado"});
                    return;
                }

                var closedSVGs = toc.querySelectorAll('svg[data-test="toc-expander"]:not(.toc-icon--opened)');
                closedSVGs.forEach(svg => {
                    svg.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true, view: window}));
                });

                toc.scrollBy(0, 500);

                var currentLinks = toc.querySelectorAll('a');
                var currentLinkCount = currentLinks.length;

                if (currentLinkCount === lastLinkCount) {
                    stuckCount++;
                    if (stuckCount >= 5) {
                        clearInterval(timer);
                        let seenLinks = new Set();
                        for (let a of currentLinks) {
                            if (a.href && a.href.includes('pycharm')) {
                                let url = a.href.split('#')[0].split('?')[0];
                                if (url.endsWith('.html') && !seenLinks.has(url)) {
                                    seenLinks.add(url);
                                    masterLinks.push({
                                        url: url,
                                        title: a.innerText.trim() || url.split('/').pop()
                                    });
                                }
                            }
                        }
                        callback({links: masterLinks});
                    }
                } else {
                    stuckCount = 0;
                    lastLinkCount = currentLinkCount;
                }
            }, 800);
            """

            result = driver.execute_async_script(js_async)

            if not result:
                Logger.warning(self.i18n.get('nav_error', error="Nenhum resultado do Javascript."))
                return []

            if 'error' in result:
                Logger.warning(self.i18n.get('nav_error', error=result['error']))
                return []

            if 'links' not in result:
                Logger.warning(self.i18n.get('nav_error', error="Nenhum link extraído! Verifique a página."))
                return []

            menu_data = result['links']
            ordered_urls = []
            seen = set()

            Logger.success(self.i18n.get('nav_success', count=len(menu_data)))

            for item in menu_data:
                url = item['url']
                if url not in seen:
                    ordered_urls.append(url)
                    seen.add(url)

            return ordered_urls

        except Exception as e:
            Logger.error(self.i18n.get('nav_error', error=str(e)))
            return []
        finally:
            driver.quit()