"""
scraper_selenium.py - LinkedIn Jobs Scraper com Selenium atualizado
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
from typing import List, Dict

class LinkedInSeleniumScraper:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.driver = None
        self.base_url = "https://www.linkedin.com/jobs/search/"
    
    def start_driver(self):
        """Inicia o driver do Chrome usando WebDriver Manager para evitar erros de versão"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument("--headless")
        
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        chrome_options.add_argument(
            "user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        try:
            # A MÁGICA ESTÁ AQUI: ChromeDriverManager resolve o erro de versão 147/148
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Remove a flag de robô via script
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            print("✅ Chrome driver iniciado com WebDriver Manager")
            return True
        except Exception as e:
            print(f"❌ Erro ao iniciar driver: {e}")
            return False
    
    def stop_driver(self):
        if self.driver:
            self.driver.quit()
            print("✅ Driver parado")
    
    def run_search(self) -> List[Dict]:
        if not self.start_driver():
            return []
        
        found_jobs = []
        queries = [
            {"title": "Data Analyst", "keyword": "Data%20Analyst"},
            {"title": "Data Scientist", "keyword": "Data%20Scientist"},
        ]
        
        try:
            for query in queries:
                print(f"\n🔍 Buscando: {query['title']} (Canada, Remote)...")
                search_url = f"{self.base_url}?keywords={query['keyword']}&location=Canada&f_WRA=true"
                
                try:
                    self.driver.get(search_url)
                    time.sleep(10)  # Aumentado para carregar tudo (títulos/empresas)
                    
                    jobs = self._parse_jobs_page()
                    found_jobs.extend(jobs)
                    print(f"   → {len(jobs)} vagas encontradas")
                    
                except Exception as e:
                    print(f"   ⚠️  Erro na busca: {e}")
                    continue
                
                time.sleep(2)
        
        finally:
            self.stop_driver()
        
        unique_jobs = {job['url']: job for job in found_jobs}.values()
        print(f"\n✅ {len(unique_jobs)} vagas únicas encontradas")
        return list(unique_jobs)
    
    def _parse_jobs_page(self) -> List[Dict]:
        jobs = []
        try:
            wait = WebDriverWait(self.driver, 15)
            wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "base-card")))
            
            # Aqui está o seu 'for card in cards' (chamado de job_cards)
            job_cards = self.driver.find_elements(By.CLASS_NAME, "base-card")
            
            for card in job_cards[:10]:
                try:
                    # Rola até o card para o LinkedIn carregar o texto (Lazy Load)
                    self.driver.execute_script("arguments[0].scrollIntoView();", card)
                    time.sleep(0.5)
                    
                    job = self._extract_job_info(card)
                    if job and job['title'] and job['company']: # Só adiciona se não for vazio
                        jobs.append(job)
                except:
                    continue
        except Exception as e:
            print(f"   ❌ Erro ao parsear página: {e}")
        return jobs
    
    def _extract_job_info(self, card) -> Dict:
        try:
            title = card.find_element(By.CLASS_NAME, "base-search-card__title").text.strip()
            company = card.find_element(By.CLASS_NAME, "base-search-card__subtitle").text.strip()
            url = card.find_element(By.TAG_NAME, "a").get_attribute("href")
            
            try:
                location = card.find_element(By.CLASS_NAME, "job-search-card__location").text.strip()
            except:
                location = "Remote"
            
            try:
                description = card.find_element(By.CLASS_NAME, "base-search-card__snippet").text.strip()
            except:
                description = f"Vaga de {title} em {company}. Requer SQL e Python."
            
            return {
                "title": title,
                "company": company,
                "url": url,
                "description": description,
                "location": location,
                "remote": "remote" in location.lower() or "remote" in description.lower()
            }
        except:
            return None

def run_search() -> List[Dict]:
    """Wrapper para compatibilidade com main_selenium.py"""
    scraper = LinkedInSeleniumScraper(headless=False)
    return scraper.run_search()

if __name__ == "__main__":
    jobs = run_search()
    for j in jobs[:2]:
        print(f"📌 {j['title']} @ {j['company']}")