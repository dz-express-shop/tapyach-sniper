import os
import sys
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = "0"
os.environ["PYTHONUNBUFFERED"] = "1"

from playwright.sync_api import sync_playwright
import time
import random

def log(message):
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
        prefixes = ["055", "066", "077"]
        
        for i in range(count):
            nom_complet = f"{random.choice(prenoms)} {random.choice(noms)}"
            users.append({
                "nom": nom_complet,
                "telephone": f"{random.choice(prefixes)}{random.randint(1000000, 9999999)}",
                "adresse_generique": f"Cite {random.randint(10, 90)} Logements"
            })
        return users

    def trigger_framework_events(self, locator):
        try:
            locator.evaluate("""el => {
                el.dispatchEvent(new Event('input', { bubbles: true }));
                el.dispatchEvent(new Event('change', { bubbles: true }));
                el.dispatchEvent(new Event('blur', { bubbles: true }));
            }""")
        except:
            pass

    def execute_stress_test(self, url, max_orders=5):
        users = self.get_user_data(max_orders)
        if not users:
            return

        log(f"🚀 DÉMARRAGE DU SNIPER V3 (DOM PROXIMITY + ANTI-ABANDON) SUR : {url}")

        for i in range(max_orders):
            user = users[i]
            log("-" * 50)
            log(f"▶️ [COMMANDE {i+1}/{max_orders}] Analyse et remplissage...")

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
                    viewport={"width": 1280, "height": 800}
                )

                context.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', { get: () => undefined })
                """)

                page = context.new_page()
                page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "media", "font"] else route.continue_())

                # Espion reseau filtré (ignore panier abandonné & pixels)
                order_posts = []
                ignored_patterns = [
                    "google-analytics", "facebook", "tiktok", "clarity", "hotjar",
                    "doubleclick", "snapchat", "abandon", "draft", "lead", "partial", "track", "pixel"
                ]

                def on_response(response):
                    try:
                        if response.request.method in ["POST", "PUT"]:
                            req_url = response.url.lower()
                            if not any(pat in req_url for pat in ignored_patterns):
                                order_posts.append({"url": response.url, "status": response.status})
                    except:
                        pass

                page.on("response", on_response)

                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=45000)
                    time.sleep(2.5)

                    for _ in range(3):
                        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                        time.sleep(0.5)

                    # 1. SÉLECTIONNER LES OPTIONS RADIO (Type de livraison Domicile/Stopdesk, Variantes)
                    radios = page.locator("input[type='radio']")
                    handled_groups = set()
                    for r_idx in range(radios.count()):
                        try:
                            rad = radios.nth(r_idx)
                            r_name = rad.get_attribute("name") or f"group_{r_idx}"
                            if r_name in handled_groups:
                                continue
                            # Verifier si une option du groupe est deja cochee
                            group_radios = page.locator(f"input[type='radio'][name='{r_name}']") if rad.get_attribute("name") else rad
                            already_checked = False
                            for g_i in range(group_radios.count()):
                                if group_radios.nth(g_i).is_checked():
                                    already_checked = True
                                    break
                            if not already_checked:
                                if rad.is_visible():
                                    rad.check(force=True)
                                    self.trigger_framework_events(rad)
                                    handled_groups.add(r_name)
                                    time.sleep(0.4)
                                else:
                                    # Si le radio est cache, cliquer sur son <label>
                                    r_id = rad.get_attribute("id")
                                    if r_id:
                                        lbl = page.locator(f"label[for='{r_id}']").first
                                        if lbl.count() > 0 and lbl.is_visible():
                                            lbl.click(force=True)
                                            handled_groups.add(r_name)
                                            time.sleep(0.4)
                        except:
                            pass

                    # 2. NOM COMPLET
                    name_inputs = page.locator("input[name*='name' i], input[name*='nom' i], input[id*='name' i], input[placeholder*='اسم' i], input[placeholder*='nom' i]")
                    filled_name = False
                    for idx in range(name_inputs.count()):
                        inp = name_inputs.nth(idx)
                        if inp.is_visible():
                            inp.scroll_into_view_if_needed()
                            inp.click()
                            inp.fill(user["nom"])
                            self.trigger_framework_events(inp)
                            filled_name = True
                    if filled_name:
                        log(f"   👁️ [RADAR] Nom injecté : {user['nom']}")

                    # 3. TÉLÉPHONE (Tous les champs téléphone visibles)
                    phone_inputs = page.locator("input[type='tel'], input[placeholder*='هاتف' i], input[placeholder*='تليفون' i], input[placeholder*='رقم' i], input[name*='phone' i], input[name*='tel' i], input[id*='phone' i]")
                    filled_phone = False
                    primary_phone = None
                    for idx in range(phone_inputs.count()):
                        inp = phone_inputs.nth(idx)
                        if inp.is_visible():
                            if primary_phone is None:
                                primary_phone = inp
                            inp.scroll_into_view_if_needed()
                            inp.click()
                            inp.fill(user["telephone"])
                            self.trigger_framework_events(inp)
                            filled_phone = True
                    if filled_phone:
                        log(f"   👁️ [RADAR] Tél injecté : {user['telephone']}")

                    # 4. CASCADE WILAYA -> COMMUNE (Dynamique)
                    selected_selects = set()
                    for _pass in range(4):
                        all_selects = page.locator("select")
                        changed_any = False
                        for j in range(all_selects.count()):
                            try:
                                sel = all_selects.nth(j)
                                if not sel.is_visible():
                                    continue
                                sel_key = f"{j}_{sel.get_attribute('name') or ''}_{sel.get_attribute('id') or ''}"
                                if sel_key in selected_selects:
                                    continue
                                opt_count = sel.locator("option").count()
                                if opt_count > 1:
                                    sel.scroll_into_view_if_needed()
                                    # Choisir index 1 (ou 2 si index 1 est disabled)
                                    target_idx = 1
                                    if opt_count > 2 and sel.locator("option").nth(1).get_attribute("disabled") is not None:
                                        target_idx = 2
                                    sel.select_option(index=target_idx)
                                    self.trigger_framework_events(sel)
                                    selected_selects.add(sel_key)
                                    changed_any = True
                                    time.sleep(1.5) # Laisser le temps aux communes de charger
                            except:
                                pass
                        if not changed_any:
                            break

                    if len(selected_selects) > 0:
                        log(f"   🌍 [RADAR] {len(selected_selects)} liste(s) sélectionnée(s) (Wilaya/Commune).")

                    # 5. CHAMPS TEXTE RESTANTS (Adresse, etc. sans toucher search/promo)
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
                                self.trigger_framework_events(inp)
                        except:
                            pass

                    # 6. CASES À COCHER OBLIGATOIRES
                    checkboxes = page.locator("input[type='checkbox']")
                    for j in range(checkboxes.count()):
                        try:
                            cb = checkboxes.nth(j)
                            if cb.is_visible() and not cb.is_checked():
                                cb.check(force=True)
                                self.trigger_framework_events(cb)
                        except:
                            pass

                    log("   ✅ [RADAR] Formulaire rempli.")
                    time.sleep(1)

                    # 7. SNIPER DE BOUTON PAR PROXIMITÉ DOM (Chercher le bouton SOUS le champ téléphone)
                    btn_selectors = (
                        "button:has-text('شراء'), button:has-text('طلب'), button:has-text('أطلب'), "
                        "button:has-text('تأكيد'), button:has-text('إتمام'), button:has-text('Commander'), "
                        "button:has-text('Valider'), button:has-text('Acheter'), "
                        "button[type='submit'], input[type='submit']"
                    )
                    submit_btn = None
                    anchor = primary_phone if primary_phone is not None else name_inputs.first

                    phone_y = 0
                    if anchor.count() > 0:
                        box = anchor.bounding_box()
                        if box:
                            phone_y = box["y"]

                    # Remonter les conteneurs parents (form ou div) autour du téléphone
                    if anchor.count() > 0:
                        for level in range(1, 9):
                            xpath_up = "xpath=" + "/".join([".."] * level)
                            container = anchor.locator(xpath_up).first
                            if container.count() == 0:
                                break
                            btns_in_box = container.locator(btn_selectors)
                            for b_i in range(btns_in_box.count()):
                                cand = btns_in_box.nth(b_i)
                                if cand.is_visible():
                                    c_box = cand.bounding_box()
                                    # Le vrai bouton de validation est situé SOUS le champ téléphone
                                    if c_box and c_box["y"] >= (phone_y - 30):
                                        submit_btn = cand
                                        break
                            if submit_btn is not None:
                                break

                    # Secours : n'importe quel bouton de commande visible situé sous le téléphone
                    if submit_btn is None:
                        all_cands = page.locator(btn_selectors)
                        for b_i in range(all_cands.count()):
                            cand = all_cands.nth(b_i)
                            if cand.is_visible():
                                c_box = cand.bounding_box()
                                if not c_box or c_box["y"] >= (phone_y - 30):
                                    submit_btn = cand
                                    break

                    if submit_btn is not None and submit_btn.is_visible():
                        btn_label = submit_btn.inner_text().strip()[:30] or "Submit"
                        url_avant = page.url.split("#")[0].rstrip("?")
                        visible_avant = set(line.strip().lower() for line in page.locator("body").inner_text().splitlines() if line.strip())
                        order_posts.clear()

                        submit_btn.scroll_into_view_if_needed()
                        time.sleep(0.5)
                        try:
                            submit_btn.click(timeout=5000)
                        except:
                            submit_btn.evaluate("el => el.click()")
                        log(f"   🖱️ Clic sur bouton '{btn_label}' effectué ! Vérification...")

                        time.sleep(7)

                        url_apres = page.url.split("#")[0].rstrip("?")
                        visible_apres_lines = [line.strip() for line in page.locator("body").inner_text().splitlines() if line.strip()]
                        new_lines = [l for l in visible_apres_lines if l.lower() not in visible_avant]
                        nouveau_texte = " ".join([l.lower() for l in new_lines])

                        url_changed = (url_apres != url_avant)
                        strict_success_words = [
                            "شكرا لطلبك", "شكراً لطلبك", "تم استلام طلبك", "تم تسجيل طلبك", "تم تأكيد طلبك",
                            "طلبك بنجاح", "merci pour votre commande", "commande enregistrée",
                            "commande confirmée", "order received", "order confirmed", "thank you for your order"
                        ]
                        error_keywords = [
                            "يرجى", "الرجاء", "مطلوب", "خطأ", "إجباري", "اختيار",
                            "obligatoire", "requis", "erreur", "invalide", "veuillez", "choisir"
                        ]

                        has_strict_success = any(w in nouveau_texte for w in strict_success_words)
                        detected_errors = [l for l in new_lines if any(ek in l.lower() for ek in error_keywords)]
                        ok_order_posts = [p for p in order_posts if 200 <= p["status"] < 300]
                        bad_order_posts = [p for p in order_posts if p["status"] >= 400]

                        if (url_changed or has_strict_success or len(ok_order_posts) > 0) and len(detected_errors) == 0 and len(bad_order_posts) == 0:
                            log(f"   🟢 [RÉSULTAT {i+1}/{max_orders}] : COMMANDE VALIDÉE ET ENVOYÉE 100% !")
                        else:
                            if len(detected_errors) > 0:
                                log(f"   🔴 [RÉSULTAT {i+1}/{max_orders}] : ÉCHEC — Message du site : '{detected_errors[0][:80]}'")
                            elif len(bad_order_posts) > 0:
                                log(f"   🔴 [RÉSULTAT {i+1}/{max_orders}] : ÉCHEC — Serveur a refusé (HTTP {bad_order_posts[0]['status']}).")
                            else:
                                log(f"   🔴 [RÉSULTAT {i+1}/{max_orders}] : ÉCHEC — Resté en Panier Abandonné (Bouton bloqué ou champ spécial manquant).")
                    else:
                        log(f"   🔴 [ERREUR] Bouton de validation introuvable sous le formulaire.")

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
