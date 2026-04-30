import requests
import xml.etree.ElementTree as ET
from utils.logger import Logger

class SitemapReader:
    def __init__(self, config, i18n):
        self.url = config.sitemap_url
        self.i18n = i18n

    def get_all_urls(self):
        Logger.info(self.i18n.get('sitemap_start'))
        try:
            response = requests.get(self.url, timeout=30)
            if response.status_code == 200:
                root = ET.fromstring(response.content)
                ns = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
                urls = []
                for loc in root.findall('.//ns:loc', namespaces=ns):
                    url = loc.text
                    if '/help/pycharm/' in url and url.endswith('.html'):
                        urls.append(url.split('#')[0].split('?')[0])

                unique_urls = list(dict.fromkeys(urls))
                return unique_urls
            return []
        except Exception as e:
            Logger.error(self.i18n.get('sitemap_error', error=str(e)))
            return []