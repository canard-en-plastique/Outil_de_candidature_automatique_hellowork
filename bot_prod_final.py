# bot_prod_final.py

import time
import random
import json
import logging
from pathlib import Path
from urllib.parse import urlencode
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from selenium_stealth import stealth
from scrapling.parser import Selector # Pour analyser la liste des offres si besoin
import config_prod as config

class HelloWorkAutoApplyBot:
    def __init__(self, initialize_driver=True):
        mode = "SIMULATION" if config.DRY_RUN else "RÉEL"
        print(f"🚀 Démarrage du bot HelloWork — mode {mode}.")
        self.driver = None
        self.wait = None
        self.jobs_applied_count = 0
        self.processed_links = set()
        self.applied_links = self.load_history()
        if initialize_driver:
            self.init_driver()

    @staticmethod
    def load_history():
        try:
            data = json.loads(config.HISTORY_PATH.read_text(encoding="utf-8"))
            return set(data) if isinstance(data, list) else set()
        except FileNotFoundError:
            return set()
        except (OSError, json.JSONDecodeError) as exc:
            logging.warning("Historique illisible, il sera ignoré : %s", exc)
            return set()

    def save_history(self):
        temporary_path = Path(f"{config.HISTORY_PATH}.tmp")
        temporary_path.write_text(
            json.dumps(sorted(self.applied_links), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temporary_path.replace(config.HISTORY_PATH)

    def record_success(self, offer_url):
        self.jobs_applied_count += 1
        self.applied_links.add(offer_url)
        try:
            self.save_history()
        except OSError as exc:
            logging.error("Impossible d'enregistrer l'historique : %s", exc)

    def init_driver(self):
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        # S'assurer que le driver est à jour
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        self.wait = WebDriverWait(self.driver, 20) # Attente explicite plus longue

        # Appliquer le camouflage stealth après le démarrage du driver
        stealth(self.driver,
                languages=["en-US", "en"],
                vendor="Google Inc.",
                platform="Win32",
                webgl_vendor="Intel Inc.",
                renderer="Intel Iris OpenGL Engine",
                fix_hairline=True,
                )
        print("✅ Driver initialisé avec camouflage stealth.")

    def human_delay(self, min_s=2, max_s=5):
        delay = random.uniform(min_s, max_s) * config.DELAY_FACTOR
        if delay > 0:
            time.sleep(delay)

    def is_authenticated(self):
        """Détecte une session réelle via le menu du compte, pas seulement l'URL."""
        authenticated_selectors = (
            '[data-cy="headerAccountMyDashboardLink"]',
            '[data-cy="cpMenuLogOff"]',
            'a[href="/fr-fr/candidat/logoff"]',
            'a[href*="/candidat/mes-candidatures"]',
        )
        for selector in authenticated_selectors:
            try:
                if any(
                    element.is_displayed()
                    for element in self.driver.find_elements(By.CSS_SELECTOR, selector)
                ):
                    return True
            except WebDriverException:
                return False

        try:
            account_emails = self.driver.find_elements(
                By.CSS_SELECTOR,
                '[data-from-account-data-copy-value="Email"]',
            )
            if any(element.text.strip() for element in account_emails):
                return True
        except WebDriverException:
            return False

        current_url = self.driver.current_url.lower()
        login_form_visible = False
        for field_name in ("email2", "password2"):
            try:
                login_form_visible = login_form_visible or any(
                    element.is_displayed()
                    for element in self.driver.find_elements(By.NAME, field_name)
                )
            except WebDriverException:
                return False

        protected_markers = (
            "/candidat/mon-espace",
            "/candidat/mon-profil",
            "/candidat/mes-candidatures",
            "/candidat/mes-cv",
            "recap-candidature",
        )
        return not login_form_visible and any(
            marker in current_url for marker in protected_markers
        )

    def wait_for_authentication(self, timeout=30):
        try:
            WebDriverWait(self.driver, timeout, poll_frequency=0.5).until(
                lambda _driver: self.is_authenticated()
            )
            return True
        except TimeoutException:
            return self.is_authenticated()

    def login(self):
        print("🔑 Tentative de connexion...")
        try:
            self.driver.get("https://www.hellowork.com/fr-fr/candidat/connexion-inscription.html")
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            if self.wait_for_authentication(timeout=2):
                print("✅ Session déjà connectée.")
                return True

            # --- Gestion des cookies ---
            try:
                accept_cookies_btn = WebDriverWait(self.driver, 3).until(
                    EC.element_to_be_clickable((By.ID, "hw-cc-notice-accept-btn"))
                )
                accept_cookies_btn.click()
                print("🍪 Cookies acceptés.")
                self.human_delay(0.5, 1)
            except TimeoutException:
                print("ℹ️ Pas de bannière de cookies.")
            except NoSuchElementException:
                print("ℹ️ Pas de bouton cookies.")

            # --- Cliquer sur l'onglet "Se connecter" ---
            try:
                login_tab = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, 'label[for="connexion"]'))
                )
                login_tab.click()
                print("✅ Clic sur l'onglet 'Se connecter'.")
            except (TimeoutException, NoSuchElementException, WebDriverException) as e:
                if self.is_authenticated():
                    print("✅ Connexion déjà active.")
                    return True
                print(f"⚠️ Onglet non trouvé : {e}")
            
            # --- Remplissage du formulaire de connexion ---
            email_input = self.wait.until(
                EC.presence_of_element_located((By.NAME, "email2"))
            )
            email_input.clear()
            email_input.send_keys(config.EMAIL)
            print("✅ Email rempli.")
            self.human_delay(0.5, 1)
            
            password_input = self.wait.until(
                EC.presence_of_element_located((By.NAME, "password2"))
            )
            password_input.clear()
            password_input.send_keys(config.PASSWORD)
            print("✅ Mot de passe rempli.")
            self.human_delay(0.5, 1)

            # --- Déclencher le JavaScript du site ---
            print("✅ Déclenchement du JavaScript du site...")
            submit_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(
                    (By.CSS_SELECTOR, 'section[data-sign-in] button[data-simple-progress]')
                )
            )
            try:
                submit_button.click()
            except WebDriverException:
                self.driver.execute_script("arguments[0].click();", submit_button)
            print("✅ Formulaire de connexion envoyé.")

            if self.wait_for_authentication(timeout=20):
                print("✅ Connexion réussie.")
                return True

            print("\n🤖 Connexion en attente ou CAPTCHA détecté.")
            print("   Termine la connexion manuellement dans le navigateur.")
            while True:
                action = input(
                    "▶️ Appuie sur [Entrée] pour revérifier, ou tape q pour quitter : "
                ).strip().lower()
                if action == "q":
                    return False
                if self.wait_for_authentication(timeout=5):
                    print("✅ Connexion confirmée grâce au menu du compte.")
                    return True
                print("⚠️ Session pas encore détectée ; le navigateur reste ouvert.")

        except TimeoutException:
            print("❌ Timeout lors de la connexion.")
            return False
        except Exception as e:
            print(f"❌ Erreur inattendue : {e}")
            return False

    def search_jobs(self, page=1):
        print(f"\n🔍 Recherche de : '{config.JOB_TITLE}' à '{config.LOCATION}' (Page {page})")
        try:
            # Construction de l'URL de recherche directe
            query = urlencode({"k": config.JOB_TITLE, "l": config.LOCATION, "p": page})
            search_url = f"https://www.hellowork.com/fr-fr/emploi/recherche.html?{query}"
            
            print(f"🌐 Navigation vers : {search_url}")
            self.driver.get(search_url)
            WebDriverWait(self.driver, 15).until(
                lambda driver: "recherche.html" in driver.current_url
            )
            if "recherche.html" in self.driver.current_url:
                print("✅ Page de résultats chargée.")
                return True
            else:
                print(f"❌ La page de résultats n'a pas chargé correctement. URL actuelle : {self.driver.current_url}")
                return False
        except Exception as e:
            print(f"❌ Erreur lors de la recherche : {e}")
            return False

    def process_offers(self):
        print("\n📋 Traitement des offres...")
        
        # Attendre que les turbo-frames des offres soient chargés
        try:
            self.wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'div[data-id-storage-target="item"]'))
            )
            print("✅ Turbo-frames des offres détectés.")
        except TimeoutException:
            print("⚠️ Turbo-frames non trouvés, les offres pourraient être encore en chargement...")
        
        self.human_delay(1, 2)
        
        html_content = self.driver.page_source
        sel = Selector(html_content)
        
        # Les offres sont dans des divs avec data-id-storage-target="item"
        offer_cards = sel.css('div[data-id-storage-target="item"]')
        
        # Alternative: chercher les liens directs vers les offres
        if not offer_cards:
            print("ℹ️ Sélecteur principal non trouvé, tentative avec liens directs...")
            offer_cards = sel.css('a[href*="/fr-fr/emplois/"]')
        
        print(f"ℹ️ {len(offer_cards)} éléments trouvés.")
        
        unique_links = []
        for card in offer_cards:
            try:
                # Extraire le lien depuis l'attribut href
                link_element = card.css('a[href*="/fr-fr/emplois/"]::attr(href)').get()
                if not link_element:
                    # Essayer depuis l'élément lui-même si c'est un lien
                    link_element = card.css('::attr(href)').get()
            except Exception:
                link_element = None
            
            try:
                # Extraire le titre depuis aria-label ou title
                title_element = card.css('a[data-turbo="false"]::attr(title)').get()
                if not title_element:
                    title_element = card.css('a[data-cy="offerTitle"]::attr(title)').get()
                if title_element:
                    # Nettoyer le texte (retirer le préfixe "Voir offre de ... à ...")
                    if "Voir offre de" in title_element:
                        title_element = title_element.split("à")[0].replace("Voir offre de", "").strip()
            except Exception:
                title_element = None
            
            if link_element and '/fr-fr/emplois/' in link_element:
                title = title_element.strip().lower() if title_element else "Sans titre"
                full_link = link_element if link_element.startswith("http") else f"https://www.hellowork.com{link_element}"

                # Appliquer le filtre des mots-clés exclus
                if title_element and any(keyword in title for keyword in config.EXCLUDED_KEYWORDS):
                    print(f"   🚫 Offre '{title}' ignorée (mot-clé exclu).")
                    continue
                
                if full_link not in unique_links:
                    if full_link in self.applied_links:
                        print(f"   ↪️ Offre déjà candidatée, ignorée : {title}")
                        continue
                    if full_link in self.processed_links:
                        continue
                    unique_links.append(full_link)
                    self.processed_links.add(full_link)
                    print(f"   ✅ Offre trouvée : {title}")

        print(f"🎯 {len(unique_links)} offres (filtrées) à traiter sur cette page.")

        if not unique_links:
            return False

        max_per_page = getattr(config, 'MAX_OFFERS_PER_PAGE', 100)

        for i, link in enumerate(unique_links):
            if i >= max_per_page:
                print(f"\n⏭️ Limite de {max_per_page} offres par page atteinte (config.MAX_OFFERS_PER_PAGE). Passage à la page suivante.")
                break
                
            if self.jobs_applied_count >= config.JOBS_TO_PROCESS:
                print(f"\n✅ Limite globale de {config.JOBS_TO_PROCESS} candidatures atteinte. Arrêt du traitement des offres.")
                return True
            
            print(f"\n--- Traitement de l'offre #{self.jobs_applied_count + 1} / {config.JOBS_TO_PROCESS} ---")
            print(f"   URL : {link}")
            self.apply_to_offer(link)
            self.human_delay(1, 3)
            
        return True

    def apply_to_offer(self, offer_url):
        try:
            # Ouvrir l'offre dans un nouvel onglet pour ne pas perdre la page de recherche
            self.driver.execute_script("window.open('');")
            self.driver.switch_to.window(self.driver.window_handles[-1])
            self.driver.get(offer_url)
            self.human_delay(1, 2)

            # --- Vérifier si c'est une candidature externe ---
            try:
                apply_button = None
                for selector in [
                    'a[data-cy="applyButton"]',
                    'a[data-cy="applyButtonHeader"]',
                    'a[href="#postuler"]',
                    'a#mobile-sticky-button',
                    'button[data-cy="applyButton"]'
                ]:
                    try:
                        apply_button = WebDriverWait(self.driver, 3).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                        )
                        if apply_button:
                            break
                    except (TimeoutException, NoSuchElementException, WebDriverException):
                        continue
                
                if not apply_button:
                    raise TimeoutException("Bouton Postuler introuvable.")

                button_text = apply_button.text.strip().lower()
                if "site du recruteur" in button_text or "site de la société" in button_text:
                    print("   ⏭️ Candidature externe détectée. Cette offre est ignorée.")
                    self.driver.close()
                    self.driver.switch_to.window(self.driver.window_handles[0])
                    return
            except TimeoutException:
                print("   ⚠️ Bouton Postuler non trouvé.")
                self.driver.close()
                self.driver.switch_to.window(self.driver.window_handles[0])
                return

            # --- Clic sur le bouton Postuler (charge le formulaire et défile) ---
            print("   ✅ Clic sur 'Postuler'...")
            self.driver.execute_script("arguments[0].click();", apply_button)
            
            # --- Attendre que le formulaire charge dans le turbo-frame ---
            print("   ⏳ Attente du chargement du formulaire...")
            self.human_delay(1, 2)

            # --- Attendre que le formulaire soit visible (champs chargés) ---
            try:
                # Le formulaire se charge dans le turbo-frame, on attend que le champ apparaisse
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.ID, "Answer_Firstname_Funnel"))
                )
                print("   ✅ Formulaire chargé.")
            except TimeoutException:
                print("   ⚠️ Formulaire non chargé, attente supplémentaire...")
                self.human_delay(1, 2)

            # --- Remplir les champs (si non pré-remplis) ---
            # Prénom
            try:
                firstname_input = self.wait.until(
                    EC.presence_of_element_located((By.ID, "Answer_Firstname_Funnel"))
                )
                if firstname_input.is_displayed() and not firstname_input.get_attribute('value'):
                    firstname_input.send_keys(config.FIRST_NAME)
                    print("   ✅ Prénom rempli.")
                    self.human_delay(0.5, 1.5)
            except (TimeoutException, NoSuchElementException):
                print("   ℹ️ Champ Prénom non trouvé ou déjà rempli.")

            # Nom
            try:
                lastname_input = self.wait.until(
                    EC.presence_of_element_located((By.ID, "Answer_LastName_Funnel"))
                )
                if lastname_input.is_displayed() and not lastname_input.get_attribute('value'):
                    lastname_input.send_keys(config.LAST_NAME)
                    print("   ✅ Nom rempli.")
                    self.human_delay(0.5, 1.5)
            except (TimeoutException, NoSuchElementException):
                print("   ℹ️ Champ Nom non trouvé ou déjà rempli.")

            # --- Lettre de motivation (optionnel) ---
            customize_btn = None
            
            selectors_to_try = [
                (By.CSS_SELECTOR, "label[data-cy='motivationFieldButton']"),
                (By.CSS_SELECTOR, "label[for='cover-letter-collapse-funnel']"),
                (By.XPATH, "//label[contains(., 'Personnaliser')]"),
                (By.XPATH, "//button[contains(text(), 'Personnaliser')]"),
            ]
            
            for selector_type, selector_value in selectors_to_try:
                try:
                    elements = self.driver.find_elements(selector_type, selector_value)
                    for el in elements:
                        if el.is_displayed():
                            customize_btn = el
                            self.driver.execute_script("arguments[0].click();", customize_btn)
                            print("   ✅ Section 'Personnaliser mon message' développée.")
                            self.human_delay(1, 2)
                            break
                    if customize_btn:
                        break
                except (NoSuchElementException, WebDriverException):
                    continue
            
            if not customize_btn:
                print("   ℹ️ Bouton 'Personnaliser mon message' non trouvé.")

            # Remplir la lettre de motivation
            cover_letter_selectors = [
                (By.ID, "Answer_MotivationLetter_Funnel"),
                (By.CSS_SELECTOR, "textarea[id*='Motivation']"),
                (By.CSS_SELECTOR, "textarea[name*='Motivation']"),
                (By.CSS_SELECTOR, "textarea[data-cy*='motivation']"),
                (By.XPATH, "//textarea[contains(@id, 'Motivation')]"),
            ]
            
            for selector_type, selector_value in cover_letter_selectors:
                try:
                    cover_letter = WebDriverWait(self.driver, 3).until(
                        EC.presence_of_element_located((selector_type, selector_value))
                    )
                    if cover_letter and cover_letter.is_displayed():
                        if not cover_letter.get_attribute('value') and config.COVER_LETTER:
                            cover_letter.clear()
                            cover_letter.send_keys(config.COVER_LETTER)
                            print("   ✍️ Lettre de motivation ajoutée.")
                            self.human_delay(1, 2)
                        break
                except (TimeoutException, NoSuchElementException, WebDriverException):
                    continue

            # --- Cliquer sur le bouton ENVOYER ---
            if config.DRY_RUN:
                print("   🧪 Simulation terminée : formulaire prêt, aucun envoi effectué.")
                return False

            print("   🚀 Envoi de la candidature...")
            self.human_delay(2, 3)

            submitted = False
            try:
                # Chercher le bouton de soumission
                submit_btn = self.wait.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-cy="submitButton"]'))
                )
                self.driver.execute_script("arguments[0].click();", submit_btn)
                print("   ✅ Clic sur 'Envoyer'...")
                submitted = True
            except (TimeoutException, NoSuchElementException):
                try:
                    submit_btn = self.wait.until(
                        EC.element_to_be_clickable((By.XPATH, "//button[contains(translate(text(),'ENVOY','envoy'), 'envoye')]"))
                    )
                    self.driver.execute_script("arguments[0].click();", submit_btn)
                    print("   ✅ Clic sur 'Envoyer' (alt)...")
                    submitted = True
                except (TimeoutException, NoSuchElementException, WebDriverException):
                    print("   ⚠️ Bouton Envoyer non trouvé.")

            if not submitted:
                return False

            self.human_delay(2, 4)

            # --- Vérification de la confirmation ---
            current_url = self.driver.current_url.lower()
            
            # Vérifier si on est sur la page bounce CV (confirmation après candidature)
            if "bounce/cv" in current_url:
                print("   🎉 CANDIDATURE ENVOYÉE AVEC SUCCÈS ! (Page de confirmation)")
                self.record_success(offer_url)
                
                # Cliquer sur "Pas maintenant" pour retourner aux résultats
                try:
                    not_now_btn = self.wait.until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, 'a[data-cy="btnResumeNotVisible"]'))
                    )
                    not_now_btn.click()
                    print("   ✅ Retour aux résultats.")
                    self.human_delay(2, 3)
                except (TimeoutException, NoSuchElementException, WebDriverException):
                    pass
            else:
                # Chercher d'autres indicateurs de succès
                try:
                    success = self.wait.until(
                        EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Candidature') and contains(text(), 'envoyée')]"))
                    )
                    print("   🎉 CANDIDATURE ENVOYÉE AVEC SUCCÈS !")
                    self.record_success(offer_url)
                except TimeoutException:
                    print("   ⚠️ Confirmation non détectée : la candidature n'est pas comptabilisée.")
                    return False
            return True

        except TimeoutException:
            print(f"   ❌ Timeout : Un élément crucial n'a pas été trouvé à temps sur l'offre : {offer_url}")
        except NoSuchElementException:
            print(f"   ❌ Élément non trouvé : Un sélecteur n'a pas trouvé l'élément sur l'offre : {offer_url}")
        except WebDriverException as e:
            print(f"   ❌ Erreur WebDriver sur l'offre {offer_url} : {e}")
        except Exception as e:
            print(f"   ❌ Erreur inattendue lors de la candidature à {offer_url} : {e}")
        finally:
            try:
                if self.driver and self.driver.window_handles:
                    main_window = self.driver.window_handles[0]
                    if self.driver.current_window_handle != main_window:
                        self.driver.close()
                        self.driver.switch_to.window(main_window)
            except WebDriverException as exc:
                logging.warning("Impossible de restaurer l'onglet principal : %s", exc)
            self.human_delay(0.5, 1.5)

    def run(self):
        try:
            if not self.login():
                print("Le bot ne peut pas continuer sans une connexion réussie.")
                return

            page = 1
            while self.jobs_applied_count < config.JOBS_TO_PROCESS:
                if not self.search_jobs(page):
                    print("Le bot ne peut pas continuer sans une recherche d'offres réussie.")
                    break

                has_offers = self.process_offers()
                
                if not has_offers:
                    print("   ℹ️ Plus aucune offre à traiter. Fin de la recherche.")
                    break
                    
                page += 1

        except KeyboardInterrupt:
            print("\n🛑 Arrêt manuel du bot.")
        except Exception as e:
            print(f"\n❌ Une erreur globale est survenue : {e}")
        finally:
            if self.driver:
                self.driver.quit()
            print(f"\n🏁 Session terminée. {self.jobs_applied_count} candidature(s) envoyée(s) avec succès.")


if __name__ == "__main__":
    logging.basicConfig(
        filename=config.LOG_PATH,
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    try:
        config.validate()
    except ValueError as exc:
        print(f"ERREUR DE CONFIGURATION : {exc}")
        raise SystemExit(1)

    if not config.FIRST_NAME or not config.LAST_NAME:
        print("ATTENTION : FIRST_NAME ou LAST_NAME est vide dans .env.")

    HelloWorkAutoApplyBot().run()
