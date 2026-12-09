import os
import sys
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = "0"
os.environ["PYTHONUNBUFFERED"] = "1"

from playwright.sync_api import sync_playwright
import time
import random

# Importer le générateur DZ Pro s'il est présent dans le repo
try:
    from generator_pro import DZDataGenerator
    HAS_PRO_GEN = True
except Exception:
    HAS_PRO_GEN = False

def log(message):
    clean_msg = str(message).replace('"', "'").replace("\n", " ").strip()
    if clean_msg:
        print(clean_msg, flush=True)

class StoreBot:
    def __init__(self, csv_file="data.csv"):
        self.csv_file = csv_file

    def get_random_proxy(self):
        """Charge un proxy depuis proxies.txt s'il existe et n'est pas vide"""
        try:
            if os.path.exists("proxies.txt"):
                with open("proxies.txt", "r", encoding="utf-8") as f:
                    lines = [l.strip() for l in f if l.strip() and ":" in l]
                if lines:
                    chosen = random.choice(lines)
                    if not chosen.startswith("http"):
                        chosen = f"http://{chosen}"
                    return {"server": chosen}
        except Exception:
            pass
        return None

    def get_user_data(self, count):
        if HAS_PRO_GEN:
            try:
                gen = DZDataGenerator()
                users = []
                wilayas_list = list(gen.geo_data.keys())
                for _ in range(count):
                    full_name = f"{random.choice(gen.first_names)} {random.choice(gen.last_names)}"
                    phone = gen.generate_phone()
                    wilaya = random.choice(wilayas_list)
                    commune = random.choice(gen.geo_data[wilaya])
                    adresse = f"{random.choice(gen.street_types)} {random.choice(gen.street_names)} N°{random.randint(1, 150)}, {commune}"
                    users.append({
                        "nom": full_name,
                        "telephone": phone,
                        "adresse_generique": adresse,
                        "wilaya": wilaya,
                        "commune": commune
                    })
                return users
            except Exception:
                pass

        # Secours intégré
        users = []
        prenoms = ["Mohamed", "Amine", "Yacine", "Karim", "Sofiane", "Walid", "Ayoub", "Hamza", "Tarek", "Zaki"]
        noms = ["Saidi", "Benali", "Toumi", "Dahmani", "Zergui", "Mansouri", "Bouzid", "Haddad", "Slimani"]
        prefixes = ["055", "066", "077"]
        for _ in range(count):
            users.append({
                "nom": f"{random.choice(prenoms)} {random.choice(noms)}",
                "telephone": f"{random.choice(prefixes)}{random.randint(1000000, 9999999)}",
                "adresse_generique": f"Cite {random.randint(10, 90)} Logements",
                "wilaya": "Alger",
                "commune": "Bab Ezzouar"
            })
        return users

    def trigger_framework_events(self, locator):
        try:
            locator.evaluate("""el => {
                el.dispatchEvent(new Event('input', { bubbles: true }));
                el.dispatchEvent(new Event('change', { bubbles: true }));
                el.dispatchEvent(new Event('blur', { bubbles: true }));
            }""")
        except Exception:
            pass

    def get_form_container(self, page, anchor):
        """Trouve le bloc principal qui contient le formulaire de commande"""
        if anchor is None or anchor.count() == 0:
            return page.locator("body")
        for level in range(2, 10):
            xpath_up = "xpath=" + "/".join([".."] * level)
            container = anchor.locator(xpath_up).first
            if container.count() == 0:
                break
            txt = (container.inner_text() or "").lower()
            has_btn = container.locator("button, input[type='submit']").count() > 0
            if has_btn and len(txt) > 40:
                return container
        return page.locator("body")

    def select_variants_and_delivery(self, page, form_box):
        """Sélectionne les offres/variantes (يرجى اختيار أحد الخيارات) et le mode de livraison"""
        submit_words = ["تأكيد", "شراء", "إتمام", "commander", "valider", "acheter", "envoyer", "submit"]
        selected_variant = False
        selected_delivery = False

        # 1. Radios cachés ou visibles (React/Tailwind sr-only radios)
        radios = form_box.locator("input[type='radio']")
        handled_groups = set()
        for r_idx in range(radios.count()):
            try:
                rad = radios.nth(r_idx)
                r_name = rad.get_attribute("name") or f"rad_{r_idx}"
                if r_name in handled_groups:
                    continue
                if rad.is_checked():
                    handled_groups.add(r_name)
                    continue

                if rad.is_visible():
                    rad.check(force=True)
                    self.trigger_framework_events(rad)
                    handled_groups.add(r_name)
                    selected_variant = True
                    time.sleep(0.3)
                else:
                    # Chercher le label parent ou label[for=id]
                    r_id = rad.get_attribute("id")
                    clicked = False
                    if r_id:
                        lbl = page.locator(f"label[for='{r_id}']").first
                        if lbl.count() > 0 and lbl.is_visible():
                            lbl.click(force=True)
                            clicked = True
                    if not clicked:
                        parent_lbl = rad.locator("xpath=ancestor::label").first
                        if parent_lbl.count() > 0 and parent_lbl.is_visible():
                            parent_lbl.click(force=True)
                            clicked = True
                    if not clicked:
                        parent_div = rad.locator("xpath=..").first
                        if parent_div.count() > 0 and parent_div.is_visible():
                            parent_div.click(force=True)
                            clicked = True
                    if clicked:
                        handled_groups.add(r_name)
                        selected_variant = True
                        time.sleep(0.3)
            except Exception:
                pass

        # 2. Cartes d'offres / variantes personnalisées (MatrixEcom / Next.js buttons & divs)
        # Chercher dans le formulaire ET juste au-dessus du formulaire
        candidate_cards = page.locator(
            "[role='radio'], [role='option'], "
            "form button[type='button'], form [class*='cursor-pointer'], "
            "div:has(> input[name*='phone' i]) button[type='button'], "
            "div:has(> input[type='tel']) button[type='button']"
        )
        # Élargir aux éléments cliquables dans le conteneur parent direct du formulaire
        wrapper = form_box.locator("xpath=..").first if form_box.count() > 0 else page.locator("body")
        clickable_items = wrapper.locator("button, [role='button'], [role='radio'], [class*='cursor-pointer']")

        for idx in range(clickable_items.count()):
            try:
                el = clickable_items.nth(idx)
                if not el.is_visible():
                    continue
                txt = (el.inner_text() or "").strip()
                txt_low = txt.lower()
                if not txt or len(txt) > 120:
                    continue
                # Ne jamais cliquer sur le bouton final de confirmation ici
                if any(sw in txt_low for sw in submit_words):
                    continue
                # Ignorer les triggers de dropdown wilaya/commune
                if any(dw in txt_low for dw in ["اختر الولاية", "اختر البلدية", "wilaya", "commune"]):
                    continue

                # Détecter mode de livraison (للمنزل / للمكتب / Domicile / Stopdesk)
                if not selected_delivery and any(k in txt_low for k in ["للمنزل", "باب المنزل", "domicile", "للمكتب", "stopdesk"]):
                    el.scroll_into_view_if_needed()
                    el.click(force=True)
                    selected_delivery = True
                    log(f"   🚚 [RADAR] Livraison sélectionnée : {txt[:35]}")
                    time.sleep(0.4)
                    continue

                # Détecter une carte d'offre / variante (ex: contient prix DA / دج, ou pack/offre/couleur/taille)
                is_offer_card = (
                    ("دج" in txt_low or " da" in txt_low or "dzd" in txt_low) or
                    any(k in txt_low for k in ["قطعة", "قطع", "عرض", "pack", "offre", "pièce", "piece", "x1", "x2"])
                )
                if is_offer_card and not selected_variant:
                    el.scroll_into_view_if_needed()
                    el.click(force=True)
                    selected_variant = True
                    log(f"   🎯 [RADAR] Option/Offre sélectionnée : {txt[:40]}")
                    time.sleep(0.5)
            except Exception:
                pass

        # 3. Secours: Si aucune offre détectée via prix, vérifier s'il y a un titre "اختر العرض" / "الخيارات"
        if not selected_variant:
            try:
                option_headers = page.locator(":text-matches('اختر العرض|الخيارات|اختر اللون|اختر المقاس|Choisir une option|Variante', 'i')")
                if option_headers.count() > 0:
                    hdr = option_headers.first
                    parent_sec = hdr.locator("xpath=..").first
                    btns = parent_sec.locator("button, [class*='cursor-pointer'], [role='radio']")
                    for b_i in range(btns.count()):
                        b = btns.nth(b_i)
                        b_txt = (b.inner_text() or "").strip().lower()
                        if b.is_visible() and b_txt and not any(sw in b_txt for sw in submit_words):
                            b.click(force=True)
                            selected_variant = True
                            log(f"   🎯 [RADAR] Variante sélectionnée : {b_txt[:35]}")
                            time.sleep(0.5)
                            break
            except Exception:
                pass

    def handle_wilaya_commune(self, page, form_box):
        """Gère les listes Wilaya & Commune (Native <select> OU Custom React Dropdowns)"""
        # A. Native <select>
        selected_native = 0
        for _ in range(3):
            selects = page.locator("select")
            changed = False
            for j in range(selects.count()):
                try:
                    sel = selects.nth(j)
                    if not sel.is_visible():
                        continue
                    current_val = sel.input_value()
                    opt_count = sel.locator("option").count()
                    if opt_count > 1 and (not current_val or current_val in ["", "0", "null"]):
                        target_idx = 1
                        if opt_count > 2 and sel.locator("option").nth(1).get_attribute("disabled") is not None:
                            target_idx = 2
                        sel.select_option(index=target_idx)
                        self.trigger_framework_events(sel)
                        selected_native += 1
                        changed = True
                        time.sleep(1.3)
                except Exception:
                    pass
            if not changed:
                break

        if selected_native > 0:
            log(f"   🌍 [RADAR] {selected_native} liste(s) native(s) Wilaya/Commune sélectionnée(s).")
            return

        # B. Custom Dropdowns (ex: bouton/div "اختر الولاية" puis "اختر البلدية")
        custom_count = 0
        wilaya_triggers = form_box.locator(
            "button:has-text('الولاية'), button:has-text('Wilaya'), "
            "[role='combobox']:has-text('الولاية'), [role='combobox']:has-text('Wilaya'), "
            "input[placeholder*='الولاية' i], input[placeholder*='Wilaya' i]"
        )
        if wilaya_triggers.count() > 0 and wilaya_triggers.first.is_visible():
            try:
                wt = wilaya_triggers.first
                wt.scroll_into_view_if_needed()
                wt.click(force=True)
                time.sleep(0.8)
                # Chercher une option de wilaya dans le menu ouvert
                w_options = page.locator("[role='option'], [role='listbox'] > *, ul li").filter(
                    has_text="الجزائر"
                )
                if w_options.count() == 0:
                    w_options = page.locator("[role='option'], [role='listbox'] > *")
                for idx in range(w_options.count()):
                    opt = w_options.nth(idx)
                    if opt.is_visible() and len((opt.inner_text() or "").strip()) > 2:
                        opt.click(force=True)
                        custom_count += 1
                        time.sleep(1.3) # Attendre chargement des communes
                        break
            except Exception:
                pass

        commune_triggers = form_box.locator(
            "button:has-text('البلدية'), button:has-text('Commune'), "
            "[role='combobox']:has-text('البلدية'), [role='combobox']:has-text('Commune'), "
            "input[placeholder*='البلدية' i], input[placeholder*='Commune' i]"
        )
        if commune_triggers.count() > 0 and commune_triggers.first.is_visible():
            try:
                ct = commune_triggers.first
                ct.scroll_into_view_if_needed()
                ct.click(force=True)
                time.sleep(0.8)
                c_options = page.locator("[role='option'], [role='listbox'] > *, ul li")
                for idx in range(c_options.count()):
                    opt = c_options.nth(idx)
                    o_txt = (opt.inner_text() or "").strip()
                    if opt.is_visible() and len(o_txt) > 2 and "البلدية" not in o_txt:
                        opt.click(force=True)
                        custom_count += 1
                        time.sleep(0.5)
                        break
            except Exception:
                pass

        if custom_count > 0:
            log(f"   🌍 [RADAR] {custom_count} menu(s) React Wilaya/Commune sélectionné(s).")

    def execute_stress_test(self, url, max_orders=5):
        users = self.get_user_data(max_orders)
        if not users:
            return

        log(f"🚀 DÉMARRAGE DU SNIPER V4 (REACT/MATRIXECOM + VARIANTES) SUR : {url}")

        for i in range(max_orders):
            user = users[i]
            log("-" * 50)
            log(f"▶️ [COMMANDE {i+1}/{max_orders}] Analyse complète du formulaire...")

            proxy_cfg = self.get_random_proxy()

            with sync_playwright() as p:
                launch_kwargs = {
                    "headless": True,
                    "args": [
                        "--no-sandbox",
                        "--disable-setuid-sandbox",
                        "--disable-dev-shm-usage",
                        "--disable-gpu",
                        "--single-process",
                        "--disable-blink-features=AutomationControlled"
                    ]
                }
                if proxy_cfg:
                    launch_kwargs["proxy"] = proxy_cfg

                browser = p.chromium.launch(**launch_kwargs)
                context = browser.new_context(
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    viewport={"width": 1280, "height": 850}
                )
                context.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', { get: () => undefined })
                """)

                page = context.new_page()
                page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "media", "font"] else route.continue_())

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
                    except Exception:
                        pass

                page.on("response", on_response)

                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=45000)
                    time.sleep(2.5)

                    for _ in range(3):
                        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                        time.sleep(0.5)

                    # Localiser les champs clés pour identifier le conteneur du formulaire
                    phone_inputs = page.locator("input[type='tel'], input[placeholder*='هاتف' i], input[placeholder*='تليفون' i], input[placeholder*='رقم' i], input[name*='phone' i], input[name*='tel' i], input[id*='phone' i]")
                    name_inputs = page.locator("input[name*='name' i], input[name*='nom' i], input[id*='name' i], input[placeholder*='اسم' i], input[placeholder*='nom' i]")
                    anchor = phone_inputs.first if phone_inputs.count() > 0 else name_inputs.first
                    form_box = self.get_form_container(page, anchor)

                    # 1. SÉLECTIONNER OFFRES / VARIANTES & LIVRAISON (Corrige "يرجى اختيار أحد الخيارات")
                    self.select_variants_and_delivery(page, form_box)

                    # 2. NOM COMPLET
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

                    # 3. TÉLÉPHONE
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

                    # 4. WILAYA & COMMUNE (Native + Custom React)
                    self.handle_wilaya_commune(page, form_box)

                    # 5. CHAMPS TEXTE RESTANTS (Adresse, etc. sans toucher search/promo/readonly)
                    skip_keywords = ["search", "recherche", "بحث", "coupon", "promo", "code", "كوبون", "تخفيض", "email", "mail"]
                    all_inputs = page.locator("input[type='text'], input:not([type]), textarea")
                    for j in range(all_inputs.count()):
                        try:
                            inp = all_inputs.nth(j)
                            if inp.is_visible() and not inp.input_value() and inp.get_attribute("readonly") is None:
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
                        except Exception:
                            pass

                    # 6. CASES À COCHER OBLIGATOIRES
                    checkboxes = page.locator("input[type='checkbox']")
                    for j in range(checkboxes.count()):
                        try:
                            cb = checkboxes.nth(j)
                            if cb.is_visible() and not cb.is_checked():
                                cb.check(force=True)
                                self.trigger_framework_events(cb)
                        except Exception:
                            pass

                    log("   ✅ [RADAR] Formulaire prêt.")
                    time.sleep(0.8)

                    # 7. SNIPER DE BOUTON PAR PROXIMITÉ DOM
                    btn_selectors = (
                        "button:has-text('شراء'), button:has-text('طلب'), button:has-text('أطلب'), "
                        "button:has-text('تأكيد'), button:has-text('إتمام'), button:has-text('Commander'), "
                        "button:has-text('Valider'), button:has-text('Acheter'), "
                        "button[type='submit'], input[type='submit']"
                    )
                    submit_btn = None
                    phone_y = 0
                    if primary_phone is not None and primary_phone.count() > 0:
                        box = primary_phone.bounding_box()
                        if box:
                            phone_y = box["y"]

                    all_cands = form_box.locator(btn_selectors)
                    if all_cands.count() == 0:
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
                        time.sleep(0.4)
                        try:
                            submit_btn.click(timeout=5000)
                        except Exception:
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
                                log(f"   🔴 [RÉSULTAT {i+1}/{max_orders}] : ÉCHEC — Message du site : '{detected_errors[0][:85]}'")
                            elif len(bad_order_posts) > 0:
                                log(f"   🔴 [RÉSULTAT {i+1}/{max_orders}] : ÉCHEC — Serveur a refusé (HTTP {bad_order_posts[0]['status']}).")
                            else:
                                log(f"   🔴 [RÉSULTAT {i+1}/{max_orders}] : ÉCHEC — Resté en Panier Abandonné.")
                    else:
                        log("   🔴 [ERREUR] Bouton de validation introuvable sous le formulaire.")

                except Exception as e:
                    log(f"   🔴 [ERREUR TECHNIQUE {i+1}/{max_orders}] : {str(e)}")
                finally:
                    try:
                        page.close()
                        context.close()
                        browser.close()
                    except Exception:
                        pass

            if i < max_orders - 1:
                log("   💤 Nettoyage RAM en cours... Pause 5s.")
                time.sleep(5)

        log("🏁 TOUTES LES COMMANDES SONT TERMINÉES.")

if __name__ == "__main__":
    bot = StoreBot()
    bot.execute_stress_test("https://matrixecom.store/lp/lp-eae78876", max_orders=1)
