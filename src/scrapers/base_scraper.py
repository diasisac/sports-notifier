from abc import ABC, abstractmethod
from playwright.sync_api import sync_playwright, Browser, Page
from typing import List
from src.core.models import Game


class BaseScraper(ABC):
    """Classe base para todos os scrapers"""
    
    def __init__(self):
        self.browser: Browser = None
        self.page: Page = None
    
    def __enter__(self):
        """Context manager para iniciar o browser"""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=True)
        self.page = self.browser.new_page()
        # Anti-detecção básica
        self.page.set_extra_http_headers({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager para fechar o browser"""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
    
    @abstractmethod
    def scrape_today_games(self) -> List[Game]:
        """Método abstrato que cada scraper deve implementar"""
        pass
    
    def wait_for_content(self, selector: str, timeout: int = 10000):
        """Helper para esperar conteúdo carregar"""
        try:
            self.page.wait_for_selector(selector, timeout=timeout)
            return True
        except Exception as e:
            print(f"Timeout esperando por {selector}: {e}")
            return False
