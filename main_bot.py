import os
import sys
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = "0"
os.environ["PYTHONUNBUFFERED"] = "1"

from playwright.sync_api import sync_playwright
import time
import random

def log(message):
    # Eviter les guillemets doubles et retours a la ligne pour le flux SSE
    clean_msg = str(message).replace('"', "'").replace("\n", " ").strip()
    if clean_msg:
        print(clean_msg, flush=True)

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
                "adresse_generique": f"Cite Test {random.randint(1, 99)}"
            })
        return users

    def execute_stress_test(self, url, max_orders=5):
        users = self.get_user_data(max_orders)
        if not users:
            return

        log(f"🚀 DÉMARRAGE DU BOT (VÉRIFICATION RÉELLE) SUR : {url}")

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

                # Espion reseau pour verifier si une vraie requete POST est envoyee
                post_events = []
                ignored_domains = ["google-analytics", "facebook", "tiktok", "clarity", "hotjar", "doubleclick", "snapchat"]

                def on_response(response):
                    try:
                        if response.request.method == "POST":
                            req_url = response.url.lower()
                            if not any(d in req_url for d in ignored_domains):
                                post_events.append({"url": response.url, "status": response.status})
                    except:
                        pass

                page.on("response", on_response)

                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=45000)
                    time.sleep(2.5)

                    for _ in range(3):
                        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                        time.sleep(0.6)

                    # 1. NOM COMPLET
                    name_inputs = page.locator("input[name*='name' i], input[name*='nom' i], input[id*='name' i], input[placeholder*='اسم' i], input[placeholder*='nom' i]")
                    filled_name = False
                    for idx in range(name_inputs.count()):
                        inp = name_inputs.nth(idx)
                        if inp.is_visible():
                            inp.scroll_into_view_if_needed()
                            inp.fill(user["nom"])
                            filled_name = True
                    if filled_name:
                        log(f"   👁️ [RADAR] Nom injecté : {user['nom']}")

                    # 2. TÉLÉPHONE (Remplir tous les champs téléphone visibles)
                    phone_inputs = page.locator("input[type='tel'], input[placeholder*='هاتف' i], input[placeholder*='تليفون' i], input[placeholder*='رقم' i], input[name*='phone' i], input[name*='tel' i], input[id*='phone' i]")
                    filled_phone = False
                    for idx in range(phone_inputs.count()):
                        inp = phone_inputs.nth(idx)
                        if inp.is_visible():
                            inp.scroll_into_view_if_needed()
                            inp.click()
                            inp.fill(user["telephone"])
                            inp.blur()
                            filled_phone = True
                    if filled_phone:
                        log(f"   👁️ [RADAR] Tél injecté : {user['telephone']}")

                    # 3. LISTES DÉROULANTES (WILAYA -> COMMUNE)
                    all_selects = page.locator("select")
                    for j in range(all_selects.count()):
                        try:
                            sel = all_selects.nth(j)
                            if sel.is_visible():
                                sel.scroll_into_view_if_needed()
                                opt_count = sel.locator("option").count()
                                if opt_count > 1:
                                    sel.select_option(index=1)
                                    # Attendre le chargement des communes apres choix de la wilaya
                                    time.sleep(1.5)
                        except:
                            pass

                    # 4. CHAMPS ADRESSE / TEXTE RESTANTS (Sans toucher search ni promo)
                    skip_keywords = ["search", "recherche", "بحث", "coupon", "promo", "code", "كوبون", "تخفيض", "email", "mail"]
                    all_inputs = page.locator("input[type='text'], input:not([type]), textarea")
                    for j in range(all_inputs.count()):
                        try:
                            inp = all_inputs.nth(j)
                            if inp.is_visible() and not inp.input_value():
                                attrs = (
                                    (inp.get_attribute("name") or "") + " " +
                                    (inp.get_attribute("id") or "") + " " +
                                    (inp.get_attribute("placeholder") or "")
                                ).lower()
                                if any(k in attrs for k in skip_keywords):
                                    continue
                                inp.scroll_into_view_if_needed()
                                inp.fill(user["adresse_generique"])
                        except:
                            pass

                    # 5. COCHER LES CASES OBLIGATOIRES (ex: serment d'honnetete)
                    checkboxes = page.locator("input[type='checkbox']")
                    for j in range(checkboxes.count()):
                        try:
                            cb = checkboxes.nth(j)
                            if cb.is_visible() and not cb.is_checked():
                                cb.check(force=True)
                        except:
                            pass

                    log("   ✅ [RADAR] Formulaire rempli avec succès.")
                    time.sleep(1)

                    # 6. TROUVER LE VRAI BOUTON VISIBLE DU FORMULAIRE
                    btn_selectors = (
                        "button:has-text('شراء'), button:has-text('طلب'), button:has-text('أطلب'), "
                        "button:has-text('تأكيد'), button:has-text('إتمام'), button:has-text('Commander'), "
                        "button:has-text('Valider'), button:has-text('Acheter'), "
                        "button[type='submit'], input[type='submit']"
                    )
                    submit_btn = None

                    anchor = phone_inputs.first if phone_inputs.count() > 0 else name_inputs.first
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

                    if submit_btn is None:
                        candidates = page.locator(btn_selectors)
                        for idx in range(candidates.count()):
                            if candidates.nth(idx).is_visible():
                                submit_btn = candidates.nth(idx)
                                break

                    if submit_btn is not None and submit_btn.is_visible():
                        # Capturer l'etat AVANT le clic
                        url_avant = page.url.split("#")[0].rstrip("?")
                        visible_avant = set(line.strip().lower() for line in page.locator("body").inner_text().splitlines() if line.strip())
                        post_events.clear()

                        submit_btn.scroll_into_view_if_needed()
                        time.sleep(0.5)
                        try:
                            submit_btn.click(timeout=5000)
                        except:
                            submit_btn.evaluate("el => el.click()")
                        log("   🖱️ Clic effectué ! Vérification de l'envoi...")

                        time.sleep(7)

                        # Capturer l'etat APRES le clic (uniquement le texte VISIBLE)
                        url_apres = page.url.split("#")[0].rstrip("?")
                        visible_apres_lines = [line.strip() for line in page.locator("body").inner_text().splitlines() if line.strip()]
                        nouveau_texte_visible = " ".join([l.lower() for l in visible_apres_lines if l.lower() not in visible_avant])

                        url_changed = (url_apres != url_avant)
                        success_words = [
                            "شكرا", "شكراً", "تم استلام", "تم تسجيل", "بنجاح",
                            "merci", "votre commande", "commande enregistrée", "commande confirmée",
                            "order received", "order confirmed", "thank you"
                        ]
                        new_success_visible = any(w in nouveau_texte_visible for w in success_words)
                        ok_posts = [p for p in post_events if 200 <= p["status"] < 300]
                        bad_posts = [p for p in post_events if p["status"] >= 400]

                        if url_changed or new_success_visible or (len(ok_posts) > 0 and len(bad_posts) == 0):
                            log(f"   🟢 [RÉSULTAT {i+1}/{max_orders}] : COMMANDE VALIDÉE ET ENVOYÉE 100% !")
                        else:
                            if len(bad_posts) > 0:
                                log(f"   🔴 [RÉSULTAT {i+1}/{max_orders}] : ÉCHEC — Commande MA FATETCH (Serveur a refusé: HTTP {bad_posts[0]['status']}).")
                            elif len(post_events) == 0:
                                log(f"   🔴 [RÉSULTAT {i+1}/{max_orders}] : ÉCHEC — Commande MA FATETCH (Formulaire bloqué avant l'envoi, champ manquant ou invalide).")
                            else:
                                log(f"   🔴 [RÉSULTAT {i+1}/{max_orders}] : ÉCHEC — Commande MA FATETCH (Aucune confirmation visible reçue).")
                    else:
                        log(f"   🔴 [ERREUR] Bouton invisible.")

                except Exception as e:
                    log(f"   🔴 [ERREUR TECHNIQUE {i+1}/{max_orders}] : {str(e)}")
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

        log("🏁 TOUTES LES COMMANDES SONT TERMINÉES.")

if __name__ == "__main__":
    bot = StoreBot()
    bot.execute_stress_test("https://matrixecom.store/lp/lp-eae78876", max_orders=1)
