import os
import sys
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = "0"
os.environ["PYTHONUNBUFFERED"] = "1"

from playwright.sync_api import sync_playwright
import time
import random

def log(message):
    clean_msg = str(message).replace("\\", "/").replace('"', "'").replace("\r", " ").replace("\n", " ").strip()
    if clean_msg:
        print(clean_msg, flush=True)

class StoreBot:
    def __init__(self, csv_file="data.csv"):
        self.csv_file = csv_file

    def get_random_proxy(self):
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

    def generate_valid_dz_phone(self):
        """Génère TOUJOURS un numéro algérien valide de 10 chiffres exactement (05/06/07)"""
        prefixes = ["054", "055", "056", "065", "066", "067", "069", "077", "078", "079"]
        prefix = random.choice(prefixes)            # 3 chiffres
        rest = f"{random.randint(1000000, 9999999)}"  # 7 chiffres
        return f"{prefix}{rest}"                    # 10 chiffres exact

    def get_user_data(self, count):
        prenoms = [
            "Mohamed", "Amine", "Yacine", "Karim", "Sofiane", "Walid", "Hichem", "Omar", "Bilel", "Youcef",
            "Ayoub", "Hamza", "Fares", "Nassim", "Tarek", "Riyad", "Islam", "Ishak", "Zaki", "Anis"
        ]
        noms = [
            "Saidi", "Benali", "Toumi", "Dahmani", "Zergui", "Brahimi", "Mansouri", "Mebarki",
            "Bouzid", "Latreche", "Haddad", "Belkacem", "Meziani", "Slimani", "Hamidi", "Cherif"
        ]
        users = []
        for _ in range(count):
            users.append({
                "nom": f"{random.choice(prenoms)} {random.choice(noms)}",
                "telephone": self.generate_valid_dz_phone(),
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
        except Exception:
            pass

    def select_variants_and_delivery(self, page):
        """Sélectionne les vraies options/variantes et mode de livraison (Exclut Wilaya/Commune/Submit)"""
        js_code = r"""
        () => {
            const logs = [];
            const badWords = [
                'الولاية', 'ولاية', 'البلدية', 'بلدية', 'wilaya', 'commune',
                'الاسم', 'الهاتف', 'هاتف', 'رقم', 'العنوان', 'عنوان',
                'تأكيد', 'أطلب', 'اطلب', 'شراء', 'إتمام', 'إرسال', 'احجز',
                'commander', 'valider', 'acheter', 'submit', 'envoyer',
                'إغلاق', 'close', 'بحث', 'search', 'كوبون', 'promo',
                'الوصف', 'التقييمات', 'المراجعات', 'description', 'avis', 'reviews'
            ];
            const isVisible = (el) => {
                if (!el) return false;
                const rect = el.getBoundingClientRect();
                const st = window.getComputedStyle(el);
                return rect.width > 8 && rect.height > 8 && st.display !== 'none' && st.visibility !== 'hidden' && parseFloat(st.opacity) > 0;
            };
            const isBadText = (txt) => {
                const t = (txt || '').trim().toLowerCase();
                if (!t || t.length > 140) return true;
                if (t === '+' || t === '-' || /^\d+$/.test(t)) return true;
                return badWords.some(w => t.includes(w));
            };

            // 1. Radios (visibles ou cachés sr-only dans un label/card)
            const handledRadioNames = new Set();
            document.querySelectorAll('input[type="radio"]').forEach((rad, idx) => {
                const name = rad.getAttribute('name') || ('rad_' + idx);
                if (handledRadioNames.has(name)) return;
                const group = rad.getAttribute('name')
                    ? Array.from(document.querySelectorAll('input[type="radio"][name="' + CSS.escape(name) + '"]'))
                    : [rad];
                if (group.some(r => r.checked)) {
                    handledRadioNames.add(name);
                    return;
                }
                const target = rad.closest('label') || rad.parentElement || rad;
                if (isVisible(target) && !isBadText(target.innerText || rad.value || 'option')) {
                    target.scrollIntoView({ block: 'center' });
                    target.click();
                    rad.checked = true;
                    rad.dispatchEvent(new Event('change', { bubbles: true }));
                    handledRadioNames.add(name);
                    logs.push('Radio: ' + (target.innerText || rad.value || 'Option').trim().slice(0, 40));
                }
            });

            // 2. Groupes d'options / offres / variantes cliquables (2 à 20 choix frères)
            const parentGroups = new Map();
            const allNodes = document.querySelectorAll('button, [role="radio"], [role="option"], label, div, li');
            allNodes.forEach(el => {
                if (!isVisible(el)) return;
                if (el.closest('header, nav, footer')) return;
                if (el.querySelector('input[type="tel"], input[type="text"], textarea, select')) return;
                const st = window.getComputedStyle(el);
                const tag = el.tagName.toLowerCase();
                const isInteractive = (
                    tag === 'button' || tag === 'label' ||
                    el.getAttribute('role') === 'radio' || el.getAttribute('role') === 'option' ||
                    st.cursor === 'pointer'
                );
                if (!isInteractive) return;
                const txt = (el.innerText || '').trim();
                if (isBadText(txt)) return;

                const parent = el.parentElement;
                if (!parent) return;
                if (!parentGroups.has(parent)) parentGroups.set(parent, []);
                parentGroups.get(parent).push(el);
            });

            let deliveryPicked = false;
            let variantCount = 0;

            for (const [parent, items] of parentGroups.entries()) {
                const validItems = items.filter(el => el.parentElement === parent);
                if (validItems.length < 2 || validItems.length > 20) continue;

                const groupText = validItems.map(el => (el.innerText || '').toLowerCase()).join(' ');
                const isDeliveryGroup = (
                    groupText.includes('للمنزل') || groupText.includes('باب المنزل') ||
                    groupText.includes('للمكتب') || groupText.includes('domicile') ||
                    groupText.includes('stopdesk')
                );
                const prevText = ((parent.previousElementSibling && parent.previousElementSibling.innerText) || '').toLowerCase();
                const hasPrice = groupText.includes('دج') || groupText.includes(' da') || groupText.includes('dzd');
                const hasVariantHeader = [
                    'خيار', 'عرض', 'لون', 'مقاس', 'حجم', 'الموديل', 'النوع', 'الباقة',
                    'option', 'offre', 'pack', 'taille', 'couleur', 'variante', 'modèle'
                ].some(k => prevText.includes(k));
                const shortChoices = validItems.every(el => (el.innerText || '').trim().length <= 75);

                if (isDeliveryGroup && !deliveryPicked) {
                    validItems[0].scrollIntoView({ block: 'center' });
                    validItems[0].click();
                    deliveryPicked = true;
                    logs.push('Livraison: ' + validItems[0].innerText.trim().slice(0, 40));
                } else if ((hasPrice || hasVariantHeader || shortChoices) && variantCount < 5) {
                    validItems[0].scrollIntoView({ block: 'center' });
                    validItems[0].click();
                    variantCount++;
                    logs.push('Option ' + variantCount + ': ' + validItems[0].innerText.trim().slice(0, 40));
                }
            }
            return logs;
        }
        """
        try:
            picked = page.evaluate(js_code)
            for item in picked:
                log(f"   🎯 [RADAR] {item}")
            if picked:
                time.sleep(0.6)
        except Exception:
            pass

    def handle_wilaya_commune(self, page):
        """Gère les listes Wilaya & Commune (Native <select> OU Custom React Dropdowns) + Autres <select>"""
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
            log(f"   🌍 [RADAR] {selected_native} liste(s) native(s) sélectionnée(s).")

        # B. Custom React Dropdowns (Wilaya -> Commune)
        chosen_w = None
        chosen_c = None

        wilaya_triggers = page.locator(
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
                w_options = page.locator("[role='option'], [role='listbox'] > *, ul li, div[class*='cursor-pointer']").filter(has_text="الجزائر")
                if w_options.count() == 0:
                    w_options = page.locator("[role='option'], [role='listbox'] > *")
                for idx in range(w_options.count()):
                    opt = w_options.nth(idx)
                    if opt.is_visible():
                        o_txt = (opt.inner_text() or "").strip()
                        if 2 < len(o_txt) < 50 and "اختر" not in o_txt:
                            opt.click(force=True)
                            chosen_w = o_txt[:25]
                            time.sleep(1.5)  # Attendre chargement des communes
                            break
            except Exception:
                pass

        commune_triggers = page.locator(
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
                    if opt.is_visible():
                        o_txt = (opt.inner_text() or "").strip()
                        if 2 < len(o_txt) < 50 and "البلدية" not in o_txt and "اختر" not in o_txt and "commune" not in o_txt.lower():
                            opt.click(force=True)
                            chosen_c = o_txt[:25]
                            time.sleep(0.5)
                            break
            except Exception:
                pass

        if chosen_w or chosen_c:
            log(f"   🌍 [RADAR] Wilaya: '{chosen_w or 'N/A'}' | Commune: '{chosen_c or 'N/A'}'")

    def auto_fix_near_error(self, page, error_text):
        """Auto-Fix: Cherche l'option manquante juste à côté/au-dessus du message d'erreur"""
        js_fix = r"""
        (errText) => {
            const badWords = ['الولاية', 'البلدية', 'wilaya', 'commune', 'تأكيد', 'أطلب', 'شراء', 'commander', 'valider'];
            const isVisible = (el) => {
                if (!el) return false;
                const r = el.getBoundingClientRect();
                const st = window.getComputedStyle(el);
                return r.width > 8 && r.height > 8 && st.display !== 'none' && st.visibility !== 'hidden';
            };
            const allEls = Array.from(document.querySelectorAll('*'));
            const errEl = allEls.reverse().find(el =>
                isVisible(el) && el.children.length <= 2 && (el.innerText || '').includes(errText.slice(0, 15))
            );
            if (!errEl) return null;

            let box = errEl.parentElement;
            for (let lvl = 0; lvl < 4 && box; lvl++) {
                // Chercher un select non choisi
                const sels = box.querySelectorAll('select');
                for (const s of sels) {
                    if (isVisible(s) && s.options.length > 1 && (!s.value || s.selectedIndex === 0)) {
                        s.selectedIndex = 1;
                        s.dispatchEvent(new Event('change', { bubbles: true }));
                        return 'Select: ' + s.options[1].text.slice(0, 30);
                    }
                }
                // Chercher une carte / bouton / radio non choisi dans cette section
                const cands = box.querySelectorAll('button, label, [role="radio"], [class*="cursor-pointer"]');
                for (const c of cands) {
                    if (!isVisible(c) || c.contains(errEl)) continue;
                    if (c.querySelector('input[type="tel"], input[type="text"]')) continue;
                    const t = (c.innerText || '').trim();
                    if (!t || t.length > 100) continue;
                    if (badWords.some(w => t.toLowerCase().includes(w))) continue;
                    c.scrollIntoView({ block: 'center' });
                    c.click();
                    return 'Option: ' + t.slice(0, 35);
                }
                box = box.parentElement;
            }
            return null;
        }
        """
        try:
            return page.evaluate(js_fix, error_text)
        except Exception:
            return None

    def find_submit_button(self, page, primary_phone):
        btn_selectors = (
            "button:has-text('تأكيد الطلب'), button:has-text('إتمام الطلب'), "
            "button:has-text('شراء'), button:has-text('طلب'), button:has-text('أطلب'), "
            "button:has-text('تأكيد'), button:has-text('Commander'), "
            "button:has-text('Valider'), button:has-text('Acheter'), "
            "button[type='submit'], input[type='submit']"
        )
        phone_y = 0
        if primary_phone is not None and primary_phone.count() > 0:
            box = primary_phone.bounding_box()
            if box:
                phone_y = box["y"]

        cands = page.locator(btn_selectors)
        best_btn = None
        for idx in range(cands.count()):
            cand = cands.nth(idx)
            if cand.is_visible():
                c_box = cand.bounding_box()
                if not c_box or c_box["y"] >= (phone_y - 30):
                    best_btn = cand
                    break
        return best_btn

    def evaluate_submission(self, page, url_avant, visible_avant, primary_phone, bad_posts):
        url_apres = page.url.split("#")[0].rstrip("/?")
        visible_apres_lines = [line.strip() for line in page.locator("body").inner_text().splitlines() if line.strip()]
        new_lines = [l for l in visible_apres_lines if l.lower() not in visible_avant]
        nouveau_texte = " ".join([l.lower() for l in new_lines])

        url_changed = (url_apres != url_avant)

        phone_still_visible = False
        try:
            if primary_phone is not None and primary_phone.count() > 0 and primary_phone.is_visible():
                phone_still_visible = True
        except Exception:
            phone_still_visible = False

        strict_success_words = [
            "شكرا لطلبك", "شكراً لطلبك", "تم استلام طلبك", "تم تسجيل طلبك", "تم تأكيد طلبك",
            "تم إرسال طلبك", "طلبك بنجاح", "رقم الطلب", "سيتم الاتصال بك", "سنتصل بك",
            "merci pour votre commande", "commande enregistrée", "commande confirmée",
            "order received", "order confirmed", "thank you for your order"
        ]
        error_keywords = [
            "يرجى", "الرجاء", "مطلوب", "خطأ", "إجباري", "اختيار", "غير صحيح", "غير صالح",
            "obligatoire", "requis", "erreur", "invalide", "veuillez", "choisir"
        ]

        has_strict_success = any(w in nouveau_texte for w in strict_success_words)
        detected_errors = [l for l in new_lines if any(ek in l.lower() for ek in error_keywords)]

        # Preuve réelle UNIQUEMENT (plus de faux positifs sur POST 200)
        if len(detected_errors) > 0:
            return False, f"Message du site : '{detected_errors[0][:85]}'", detected_errors[0]
        if len(bad_posts) > 0:
            return False, f"Serveur a refusé (HTTP {bad_posts[0]['status']})", None
        if url_changed:
            return True, f"Redirection -> {url_apres}", None
        if has_strict_success:
            return True, "Confirmation officielle affichée à l'écran", None
        if not phone_still_visible and len(new_lines) > 0:
            return True, f"Formulaire validé ({new_lines[0][:50]})", None

        return False, "Formulaire resté bloqué (aucune redirection ni confirmation)", None

    def execute_stress_test(self, url, max_orders=5):
        users = self.get_user_data(max_orders)
        if not users:
            return

        log(f"🚀 DÉMARRAGE DU SNIPER V5 (10-DIGITS + SMART OPTIONS + ZÉRO KADBA) SUR : {url}")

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
                context.add_init_script("Object.defineProperty(navigator, 'webdriver', { get: () => undefined })")

                page = context.new_page()
                page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "media", "font"] else route.continue_())

                bad_posts = []
                ignored_patterns = ["google-analytics", "facebook", "tiktok", "clarity", "hotjar", "doubleclick", "snapchat", "pixel"]

                def on_response(response):
                    try:
                        if response.request.method in ["POST", "PUT"] and response.status >= 400:
                            req_url = response.url.lower()
                            if not any(pat in req_url for pat in ignored_patterns):
                                bad_posts.append({"url": response.url, "status": response.status})
                    except Exception:
                        pass

                page.on("response", on_response)

                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=45000)
                    time.sleep(2.5)

                    for _ in range(3):
                        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                        time.sleep(0.5)

                    # 1. SÉLECTIONNER OFFRES / VARIANTES / LIVRAISON
                    self.select_variants_and_delivery(page)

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

                    # 3. TÉLÉPHONE (10 CHIFFRES EXACTEMENT, FRAPPE RÉELLE)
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
                            inp.fill("")
                            inp.press_sequentially(user["telephone"], delay=35)
                            inp.blur()
                            self.trigger_framework_events(inp)
                            filled_phone = True
                    if filled_phone:
                        log(f"   👁️ [RADAR] Tél injecté (10 chiffres) : {user['telephone']}")

                    # 4. WILAYA & COMMUNE (Native + React Custom)
                    self.handle_wilaya_commune(page)

                    # 5. CHAMPS TEXTE RESTANTS (Adresse, sans toucher search/promo/readonly)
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

                    # 6. CHECKBOXES OBLIGATOIRES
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

                    # 7. CLIC SUR LE VRAI BOUTON DE VALIDATION
                    submit_btn = self.find_submit_button(page, primary_phone)

                    if submit_btn is not None and submit_btn.is_visible():
                        btn_label = submit_btn.inner_text().strip()[:30] or "Submit"
                        url_avant = page.url.split("#")[0].rstrip("/?")
                        visible_avant = set(line.strip().lower() for line in page.locator("body").inner_text().splitlines() if line.strip())
                        bad_posts.clear()

                        submit_btn.scroll_into_view_if_needed()
                        time.sleep(0.4)
                        try:
                            submit_btn.click(timeout=5000)
                        except Exception:
                            submit_btn.evaluate("el => el.click()")
                        log(f"   🖱️ Clic sur bouton '{btn_label}' effectué ! Vérification...")

                        time.sleep(6)

                        ok, reason, err_text = self.evaluate_submission(page, url_avant, visible_avant, primary_phone, bad_posts)

                        # 8. AUTO-FIX RETRY si le site signale une option manquante
                        if not ok and err_text:
                            fix_res = self.auto_fix_near_error(page, err_text)
                            if fix_res:
                                log(f"   🔧 [AUTO-FIX] Correction détectée ({fix_res}) -> 2ème tentative...")
                                time.sleep(0.8)
                                bad_posts.clear()
                                submit_btn = self.find_submit_button(page, primary_phone)
                                if submit_btn is not None and submit_btn.is_visible():
                                    try:
                                        submit_btn.click(timeout=5000)
                                    except Exception:
                                        submit_btn.evaluate("el => el.click()")
                                    time.sleep(6)
                                    ok, reason, err_text = self.evaluate_submission(page, url_avant, visible_avant, primary_phone, bad_posts)

                        if ok:
                            log(f"   🟢 [RÉSULTAT {i+1}/{max_orders}] : COMMANDE VALIDÉE 100% ! ({reason})")
                        else:
                            log(f"   🔴 [RÉSULTAT {i+1}/{max_orders}] : ÉCHEC — Commande MA FATETCH ({reason})")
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
