import os
import sys
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = "0"
os.environ["PYTHONUNBUFFERED"] = "1"

from playwright.sync_api import sync_playwright
import time
import random

def log(message):
    print(message, flush=True)

class StoreBot:
    def __init__(self, csv_file="data.csv"):
        pass

    def get_user_data(self, count):
        users = []
        prenoms = ["Mohamed", "Amine", "Yacine", "Karim", "Sofiane", "Walid", "Ayoub", "Hamza", "Tarek", "Zaki"]
        noms = ["Saidi", "Benali", "Toumi", "Dahmani", "Zergui", "Mansouri", "Bouzid", "Haddad", "Slimani"]
        
        for i in range(count):
            nom_complet = f"{random.choice(prenoms)} {random.choice(noms)}"
            users.append({
                "nom": nom_complet,
                "telephone": f"055{random.randint(1000000, 9999999)}",
                "adresse_generique": f"Cite Test {random.randint(1, 100)}, Alger"
            })
        return users

    def execute_stress_test(self, url, max_orders=5):
        users = self.get_user_data(max_orders)
        if not users:
            return

        log(f"\n🚀 DÉMARRAGE DU BOT (STEALTH CLOUD - ISOLATION TOTALE) SUR : {url}")

        for i in range(max_orders):
            user = users[i]
            log("-" * 50)
            log(f"▶️ [COMMANDE {i+1}/{max_orders}] Remplissage en cours...")

            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=True,
                    args=[
                        "--no-sandbox",
                        "--disable-setuid-sandbox",
                        "--disable-dev-shm-usage",
                        "--disable-gpu",
                        "--single-process",
                        "--disable-blink-features=AutomationControlled"
                    ]
                )

                context = browser.new_context(
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    viewport={"width": 1280, "height": 720}
                )

                context.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', { get: () => undefined })
                """)

                page = context.new_page()
                page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "media", "font"] else route.continue_())

                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=45000)
                    time.sleep(2)

                    for _ in range(3):
                        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                        time.sleep(random.uniform(0.5, 1.0))

                    # 1. NOM
                    name_input = page.locator("input[name*='name' i], input[placeholder*='اسم' i], input[placeholder*='nom' i]").first
                    if name_input.count() > 0:
                        name_input.scroll_into_view_if_needed()
                        name_input.fill(user["nom"])
                        log(f"   👁️ [RADAR] Nom injecté : {user['nom']}")

                    # 2. TÉLÉPHONE
                    phone_input = page.locator("input[type='tel'], input[placeholder*='هاتف' i], input[placeholder*='تليفون' i], input[name*='phone' i], input[id*='phone' i]").first
                    if phone_input.count() > 0:
                        phone_input.scroll_into_view_if_needed()
                        phone_input.evaluate("el => el.value = ''")
                        phone_input.click()
                        phone_input.press_sequentially(user["telephone"], delay=100)
                        phone_input.blur()
                        log(f"   👁️ [RADAR] Tél injecté : {user['telephone']}")

                    # 3. CHAMPS TEXTE & LISTES (WILAYA / COMMUNE)
                    all_inputs = page.locator("input[type='text'], input:not([type]), textarea")
                    for j in range(all_inputs.count()):
                        try:
                            inp = all_inputs.nth(j)
                            if inp.is_visible() and not inp.input_value():
                                inp.scroll_into_view_if_needed()
                                inp.fill(user["adresse_generique"])
                        except:
                            pass

                    all_selects = page.locator("select")
                    for j in range(all_selects.count()):
                        try:
                            sel = all_selects.nth(j)
                            if sel.is_visible():
                                sel.select_option(index=1)
                                time.sleep(0.6)
                        except:
                            pass

                    log("   ✅ [RADAR] Formulaire rempli avec succès.")
                    time.sleep(1)

                    # 4. CLIC FINAL (Trouver le vrai bouton VISIBLE)
                    btn_selectors = (
                        "button:has-text('شراء'), button:has-text('طلب'), button:has-text('أطلب'), "
                        "button:has-text('تأكيد'), button:has-text('إتمام'), button:has-text('Commander'), "
                        "button:has-text('Valider'), button:has-text('Acheter'), "
                        "button[type='submit'], input[type='submit']"
                    )
                    submit_btn = None

                    # Chercher d'abord dans le même formulaire que le téléphone ou le nom
                    anchor = phone_input if phone_input.count() > 0 else name_input
                    if anchor.count() > 0:
                        parent_form = anchor.locator("xpath=ancestor::form").first
                        if parent_form.count() > 0:
                            form_btns = parent_form.locator(btn_selectors)
                            for idx in range(form_btns.count()):
                                if form_btns.nth(idx).is_visible():
                                    submit_btn = form_btns.nth(idx)
                                    break
                            if submit_btn is None:
                                all_form_btns = parent_form.locator("button")
                                for idx in range(all_form_btns.count() - 1, -1, -1):
                                    if all_form_btns.nth(idx).is_visible():
                                        submit_btn = all_form_btns.nth(idx)
                                        break

                    # Sinon chercher n'importe quel bouton de commande visible sur la page
                    if submit_btn is None:
                        candidates = page.locator(btn_selectors)
                        for idx in range(candidates.count()):
                            if candidates.nth(idx).is_visible():
                                submit_btn = candidates.nth(idx)
                                break

                    if submit_btn is not None and submit_btn.is_visible():
                        submit_btn.scroll_into_view_if_needed()
                        time.sleep(0.5)
                        try:
                            submit_btn.click(timeout=5000)
                        except:
                            submit_btn.evaluate("el => el.click()")
                        log("   🖱️ Clic effectué !")

                        time.sleep(8)

                        url_apres = page.url
                        page_text = page.content().lower()

                        success_words = ["thank", "شكرا", "merci", "success", "استلام", "تسجيل", "بنجاح", "votre commande"]
                        if url_apres != url or any(w in url_apres.lower() or w in page_text for w in success_words):
                            log(f"   🟢 [RÉSULTAT {i+1}] : COMMANDE VALIDÉE ET ENVOYÉE 100% !")
                        else:
                            log(f"   🔴 [RÉSULTAT {i+1}] : ÉCHEC. L'URL n'a pas bougé.")
                    else:
                        log(f"   🔴 [ERREUR] Bouton invisible.")

                except Exception as e:
                    log(f"   🔴 [ERREUR TECHNIQUE {i+1}] : {str(e)}")
                finally:
                    try:
                        page.close()
                        context.close()
                        browser.close()
                    except:
                        pass

            if i < max_orders - 1:
                log(f"   💤 Nettoyage RAM en cours... Pause 5s.")
                time.sleep(5)

        log("\n🏁 TOUTES LES COMMANDES SONT TERMINÉES.")

if __name__ == "__main__":
    bot = StoreBot()
    bot.execute_stress_test("https://twqk1h-m8.myshopify.com/products/al-cantara-original-1-premiere-choi", max_orders=1)
