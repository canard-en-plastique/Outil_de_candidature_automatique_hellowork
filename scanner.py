# scanner.py (version interactive pour snapshots)
import os
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium_stealth import stealth

def main():
    driver = None
    try:
        print("--- Scanner HelloWork ---")
        
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        
        stealth(driver,
                languages=["en-US", "en"],
                vendor="Google Inc.",
                platform="Win32",
                webgl_vendor="Intel Inc.",
                renderer="Intel Iris OpenGL Engine",
                fix_hairline=True,
                )
        
        print("\n✅ Navigateur ouvert.")
        driver.get("https://www.hellowork.com/fr-fr/connexion-candidat.html")
        print("   Naviguez manuellement jusqu'au formulaire de candidature.")
        print("   Quand le formulaire est visible, tapez 's' pour capturer.\n")
        
        snapshot_num = 1
        
        while True:
            action = input("s=snapshot / q=quitter: ").lower()
            
            if action == 's':
                url = driver.current_url
                # Créer un nom de fichier basé sur l'URL
                raw_name = url.split('/')[-1].replace('.html', '')[:50]
                safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", raw_name) or "page"
                filename = f"snapshot_{snapshot_num}_{safe_name}.html"
                
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                os.chmod(filename, 0o600)
                print(f"📸 Sauvegardé: {filename}")
                snapshot_num += 1
                
            elif action == 'q':
                print("👋 Bye!")
                break
                
    except Exception as e:
        print(f"❌ Erreur: {e}")
    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    main()
