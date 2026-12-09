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
        self.csv_file = csv_file

    def safe_log(self, message):
        """Nettoie le message avant envoi vers server.py (SSE JSON safe)"""
        clean_msg = str(message).replace("\\", "/").replace('"', "'").replace("\r", " ").replace("\n", " ").strip()
        if clean_msg:
            log(clean_msg)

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
        """Génère TOUJOURS un numéro algérien valide de 10 chiffres exactement"""
        prefixes = ["054", "055", "056", "065", "066", "067", "069", "077", "078", "079"]
        return f"{random.choice(prefixes)}{random.randint(1000000, 9999999)}"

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
        """Sélectionne offres, variantes texte, pastilles couleur/image et livraison"""
        js_code = r"""
        () => {
            const logs = [];
            const badWords = [
                'الولاية', 'ولاية', 'البلدية', 'بلدية', 'wilaya', 'commune',
                'الاسم', 'الهاتف', 'هاتف', 'رقم', 'العنوان', 'عنوان',
                'تأكيد', 'أطلب', 'اطلب', 'شراء', 'إتمام', 'إرسال', 'احجز',
                'commander', 'valider', 'acheter', 'submit', 'envoyer',
                'إغلاق', 'close', 'بحث', 'search', 'كوبون', 'promo',
                'الوصف', 'التقييمات', 'المراجعات', 'description', 'avis', 'reviews',
                'توصيل عبر', 'كامل الجزائر', 'دفع مسبق', 'ضمان'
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

            // 1. Radios (visibles ou cachés sr-only)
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

            // 2. Groupes d'options texte / prix / livraison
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
                if (validItems.length < 2 || validItems.length > 25) continue;

                const groupText = validItems.map(el => (el.innerText || '').toLowerCase()).join(' ');
                const isDeliveryGroup = (
                    groupText.includes('للمنزل') || groupText.includes('باب المنزل') ||
                    groupText.includes('للمكتب') || groupText.includes('domicile') ||
                    groupText.includes('stopdesk')
                );
                const prevText = ((parent.previousElementSibling && parent.previousElementSibling.innerText) || '').toLowerCase();
                const hasPrice = groupText.includes('دج') || groupText.includes(' da') || groupText.includes('dzd');
                const hasVariantHeader = [
                    'خيار', 'عرض', 'لون', 'ألوان', 'مقاس', 'حجم', 'الموديل', 'النوع', 'الباقة',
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

            // 3. Pastilles de couleur / variantes visuelles SANS texte (ex: ronds de couleur sous "اللون")
            const colorHeaders = Array.from(document.querySelectorAll('label, p, span, h3, h4, div')).filter(el => {
                if (!isVisible(el) || el.children.length > 2) return false;
                const t = (el.innerText || '').trim().toLowerCase();
                return t.length < 50 && ['اللون', 'الألوان', 'اختر اللون', 'لون', 'couleur', 'color', 'الخيار', 'اختر'].some(k => t.includes(k))
                    && !['الولاية', 'البلدية', 'wilaya', 'commune'].some(b => t.includes(b));
            });

            for (const hdr of colorHeaders) {
                const container = hdr.parentElement;
                if (!container) continue;
                const swatches = Array.from(container.querySelectorAll('button, [role="radio"], [class*="cursor-pointer"]')).filter(el => {
                    if (!isVisible(el) || el === hdr) return false;
                    const r = el.getBoundingClientRect();
                    const t = (el.innerText || '').trim();
                    if (t && badWords.some(w => t.toLowerCase().includes(w))) return false;
                    return r.width >= 16 && r.width <= 120 && r.height >= 16 && r.height <= 90 && t.length <= 25;
                });
                if (swatches.length >= 2) {
                    swatches[0].scrollIntoView({ block: 'center' });
                    swatches[0].click();
                    const lbl = (swatches[0].getAttribute('title') || swatches[0].getAttribute('aria-label') || swatches[0].innerText || 'Couleur/Swatch').trim();
                    logs.push('Swatch: ' + lbl.slice(0, 35));
                    break;
                }
            }

            return logs;
        }
        """
        try:
            picked = page.evaluate(js_code)
            for item in picked:
                self.safe_log(f"   🎯 [RADAR] {item}")
            if picked:
                time.sleep(0.6)
        except Exception:
            pass

    def _pick_custom_dropdown(self, page, trigger_keywords, is_wilaya=True):
        """Ouvre un menu déroulant React et clique UNIQUEMENT sur une NOUVELLE option apparue après le clic"""
        js_mark_and_open = r"""
        (keywords) => {
            const isVisible = (el) => {
                if (!el) return false;
                const r = el.getBoundingClientRect();
                const st = window.getComputedStyle(el);
                return r.width > 20 && r.height > 15 && st.display !== 'none' && st.visibility !== 'hidden' && parseFloat(st.opacity) > 0;
            };

            // Marquer tous les éléments déjà visibles AVANT d'ouvrir le menu
            document.querySelectorAll('*').forEach(el => {
                if (isVisible(el)) el.setAttribute('data-sniper-old', '1');
                else el.removeAttribute('data-sniper-old');
            });

            // Trouver le vrai bouton / combobox / input de Wilaya ou Commune
            const candidates = Array.from(document.querySelectorAll('button, [role="combobox"], input, div[class*="cursor-pointer"], div[class*="select"]'));
            let best = null;
            for (const el of candidates) {
                if (!isVisible(el)) continue;
                if (el.closest('header, nav, footer')) continue;
                const tag = el.tagName.toLowerCase();
                if (tag === 'select') continue;
                const txt = ((el.innerText || '') + ' ' + (el.getAttribute('placeholder') || '') + ' ' + (el.getAttribute('aria-label') || '')).trim().toLowerCase();
                if (!txt || txt.length > 70) continue;
                if (txt.includes('توصيل عبر') || txt.includes('تأكيد') || txt.includes('أطلب')) continue;
                if (keywords.some(k => txt.includes(k))) {
                    // Préférer un vrai bouton/combobox/input plutôt qu'un gros div
                    const r = el.getBoundingClientRect();
                    if (r.height <= 90) {
                        best = el;
                        if (tag === 'button' || tag === 'input' || el.getAttribute('role') === 'combobox') break;
                    }
                }
            }
            if (!best) return null;
            best.scrollIntoView({ block: 'center' });
            best.click();
            return (best.innerText || best.getAttribute('placeholder') || 'trigger').trim().slice(0, 35);
        }
        """

        js_pick_new_option = r"""
        (isWilaya) => {
            const isVisible = (el) => {
                if (!el) return false;
                const r = el.getBoundingClientRect();
                const st = window.getComputedStyle(el);
                return r.width > 15 && r.height > 12 && st.display !== 'none' && st.visibility !== 'hidden' && parseFloat(st.opacity) > 0;
            };
            const badOptionWords = [
                'توصيل عبر', 'كامل الجزائر', 'لا دفع', 'دفع مسبق', 'اختر الولاية', 'اختر البلدية',
                'choisir', 'select', 'بحث', 'search', 'تأكيد الطلب', 'يرجى'
            ];
            const wilayaHints = [
                'أدرار', 'ادرار', 'الشلف', 'الأغواط', 'باتنة', 'بجاية', 'بسكرة', 'بشار', 'البليدة',
                'البويرة', 'تلمسان', 'تيارت', 'تيزي', 'الجزائر', 'جيجل', 'سطيف', 'سعيدة', 'سكيكدة',
                'عنابة', 'قالمة', 'قسنطينة', 'المدية', 'مستغانم', 'المسيلة', 'وهران', 'برج', 'بومرداس',
                'alger', 'batna', 'oran', 'setif', 'blida', 'constantine', 'adrar', 'chlef', 'bejaia', 'annaba'
            ];

            // Chercher UNIQUEMENT les éléments nouvellement apparus OU dans un conteneur de listbox/popover
            const allNew = Array.from(document.querySelectorAll('*')).filter(el => {
                if (!isVisible(el)) return false;
                const tag = el.tagName.toLowerCase();
                if (['input', 'textarea', 'svg', 'path', 'script', 'style'].includes(tag)) return false;
                const isNew = !el.hasAttribute('data-sniper-old');
                const inListbox = Boolean(el.closest('[role="listbox"], [role="menu"], [data-radix-popper-content-wrapper], [data-headlessui-state="open"]'));
                if (!isNew && !inListbox) return false;
                // Doit être une option feuille (peu d'enfants)
                if (el.children.length > 3) return false;
                const txt = (el.innerText || '').trim();
                if (txt.length < 2 || txt.length > 55) return false;
                const low = txt.toLowerCase();
                if (badOptionWords.some(b => low.includes(b))) return false;
                return true;
            });

            // Priorité 1 (Wilaya): correspond à une vraie wilaya algérienne (ou préfixe 01..58)
            if (isWilaya) {
                const realWilaya = allNew.find(el => {
                    const t = (el.innerText || '').trim().toLowerCase();
                    return wilayaHints.some(w => t.includes(w)) || /^(0?[1-9]|[1-5][0-8])\s*[-–.]/.test(t);
                });
                if (realWilaya) {
                    realWilaya.scrollIntoView({ block: 'center' });
                    realWilaya.click();
                    return realWilaya.innerText.trim().slice(0, 35);
                }
            }

            // Priorité 2: première option réelle dans [role="option"] ou liste nouvellement ouverte
            const roleOpt = allNew.find(el => el.getAttribute('role') === 'option' || el.tagName.toLowerCase() === 'li' || el.tagName.toLowerCase() === 'button');
            const chosen = roleOpt || allNew[0];
            if (chosen) {
                chosen.scrollIntoView({ block: 'center' });
                chosen.click();
                return chosen.innerText.trim().slice(0, 35);
            }
            return null;
        }
        """

        try:
            opened = page.evaluate(js_mark_and_open, trigger_keywords)
            if not opened:
                return None
            time.sleep(0.8)
            picked = page.evaluate(js_pick_new_option, is_wilaya)
            if picked:
                time.sleep(1.4 if is_wilaya else 0.6)
                return picked
        except Exception:
            pass
        return None

    def handle_wilaya_commune(self, page):
        """Gère tous les <select> natifs (Wilaya, Commune, Variantes) + Custom React Dropdowns"""
        # A. Tous les <select> natifs (vérifie selectedIndex == 0 OU texte placeholder)
        selected_native = []
        for _ in range(4):
            selects = page.locator("select")
            changed = False
            for j in range(selects.count()):
                try:
                    sel = selects.nth(j)
                    if not sel.is_visible():
                        continue
                    info = sel.evaluate("""s => {
                        const idx = s.selectedIndex;
                        const opt = idx >= 0 ? s.options[idx] : null;
                        const txt = opt ? (opt.text || '').trim().toLowerCase() : '';
                        const val = (s.value || '').trim().toLowerCase();
                        const isPlaceholder = (
                            idx <= 0 || !val || val === '0' || val === 'null' ||
                            ['اختر', 'الولاية', 'البلدية', 'choisir', 'select', 'wilaya', 'commune', '--'].some(k => txt.includes(k))
                        );
                        return { count: s.options.length, isPlaceholder, currentIdx: idx };
                    }""")
                    if info["count"] > 1 and info["isPlaceholder"]:
                        # Choisir la première option non-disabled après index 0
                        chosen_text = sel.evaluate("""s => {
                            for (let k = 1; k < s.options.length; k++) {
                                const o = s.options[k];
                                if (!o.disabled && o.value !== '') {
                                    s.selectedIndex = k;
                                    s.value = o.value;
                                    s.dispatchEvent(new Event('input', { bubbles: true }));
                                    s.dispatchEvent(new Event('change', { bubbles: true }));
                                    return (o.text || o.value).trim().slice(0, 30);
                                }
                            }
                            return null;
                        }""")
                        if chosen_text:
                            selected_native.append(chosen_text)
                            changed = True
                            time.sleep(1.5)  # Laisser charger la liste suivante (ex: Communes)
                except Exception:
                    pass
            if not changed:
                break

        if selected_native:
            self.safe_log(f"   🌍 [RADAR] Listes <select> choisies : {' -> '.join(selected_native)}")
            return

        # B. Custom React Dropdowns (Méthode DOM-Diff exacte)
        chosen_w = self._pick_custom_dropdown(page, ["الولاية", "ولاية", "wilaya"], is_wilaya=True)
        chosen_c = self._pick_custom_dropdown(page, ["البلدية", "بلدية", "commune"], is_wilaya=False)

        if chosen_w or chosen_c:
            self.safe_log(f"   🌍 [RADAR] Menu React -> Wilaya: '{chosen_w or 'NON TROUVÉE'}' | Commune: '{chosen_c or 'NON TROUVÉE'}'")
        else:
            self.safe_log("   ⚠️ [RADAR] Aucune liste Wilaya/Commune détectée ou ouverte.")

    def get_xray_diagnostic(self, page):
        """Indique exactement quel champ/menu du formulaire est resté vide"""
        js_diag = r"""
        () => {
            const issues = [];
            const isVisible = (el) => {
                const r = el.getBoundingClientRect();
                const st = window.getComputedStyle(el);
                return r.width > 5 && r.height > 5 && st.display !== 'none' && st.visibility !== 'hidden';
            };
            document.querySelectorAll('select').forEach((s, i) => {
                if (!isVisible(s)) return;
                const opt = s.options[s.selectedIndex];
                const txt = opt ? opt.text.trim().slice(0, 25) : 'VIDE';
                issues.push('SELECT#' + (i+1) + '=' + txt + '(' + s.options.length + 'opts)');
            });
            document.querySelectorAll('button, [role="combobox"]').forEach(b => {
                if (!isVisible(b) || b.closest('header, nav, footer')) return;
                const t = (b.innerText || '').trim();
                if (t && t.length < 40 && ['اختر', 'الولاية', 'البلدية', 'wilaya', 'commune', 'الخيار', 'اللون'].some(k => t.toLowerCase().includes(k))) {
                    issues.push('BTN=[' + t + ']');
                }
            });
            return issues.slice(0, 5).join(' | ');
        }
        """
        try:
            return page.evaluate(js_diag)
        except Exception:
            return ""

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
        for idx in range(cands.count()):
            cand = cands.nth(idx)
            if cand.is_visible():
                c_box = cand.bounding_box()
                if not c_box or c_box["y"] >= (phone_y - 30):
                    return cand
        return None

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

        if len(detected_errors) > 0:
            return False, f"Message du site : '{detected_errors[0][:85]}'"
        if len(bad_posts) > 0:
            return False, f"Serveur a refusé (HTTP {bad_posts[0]['status']})"
        if url_changed:
            return True, f"Redirection -> {url_apres}"
        if has_strict_success:
            return True, "Confirmation officielle affichée à l'écran"
        if not phone_still_visible and len(new_lines) > 0:
            return True, f"Formulaire validé ({new_lines[0][:50]})"

        return False, "Formulaire resté bloqué (aucune redirection ni confirmation)"

    def execute_stress_test(self, url, max_orders=5):
        users = self.get_user_data(max_orders)
        if not users:
            return

        self.safe_log(f"🚀 DÉMARRAGE DU SNIPER V6 (DOM-DIFF WILAYA + SWATCHES + X-RAY) SUR : {url}")

        for i in range(max_orders):
            user = users[i]
            self.safe_log("-" * 50)
            self.safe_log(f"▶️ [COMMANDE {i+1}/{max_orders}] Analyse complète du formulaire...")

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

                    # 1. OFFRES / VARIANTES / COULEURS / LIVRAISON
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
                        self.safe_log(f"   👁️ [RADAR] Nom injecté : {user['nom']}")

                    # 3. TÉLÉPHONE (10 CHIFFRES EXACT)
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
                        self.safe_log(f"   👁️ [RADAR] Tél injecté (10 chiffres) : {user['telephone']}")

                    # 4. WILAYA & COMMUNE (Native <select> OU DOM-Diff Custom React)
                    self.handle_wilaya_commune(page)

                    # 5. CHAMPS TEXTE RESTANTS (Adresse, sans toucher search/promo/readonly)
                    skip_keywords = ["search", "recherche", "بحث", "coupon", "promo", "code", "كوبون", "تخفيض", "email", "mail", "الولاية", "البلدية", "wilaya", "commune"]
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

                    self.safe_log("   ✅ [RADAR] Formulaire prêt.")
                    time.sleep(0.8)

                    # 7. CLIC SUR LE BOUTON DE VALIDATION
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
                        self.safe_log(f"   🖱️ Clic sur bouton '{btn_label}' effectué ! Vérification...")

                        time.sleep(6)

                        ok, reason = self.evaluate_submission(page, url_avant, visible_avant, primary_phone, bad_posts)

                        if ok:
                            self.safe_log(f"   🟢 [RÉSULTAT {i+1}/{max_orders}] : COMMANDE VALIDÉE 100% ! ({reason})")
                        else:
                            diag = self.get_xray_diagnostic(page)
                            if diag:
                                self.safe_log(f"   🔎 [X-RAY DIAG] {diag}")
                            self.safe_log(f"   🔴 [RÉSULTAT {i+1}/{max_orders}] : ÉCHEC — Commande MA FATETCH ({reason})")
                    else:
                        self.safe_log("   🔴 [ERREUR] Bouton de validation introuvable sous le formulaire.")

                except Exception as e:
                    self.safe_log(f"   🔴 [ERREUR TECHNIQUE {i+1}/{max_orders}] : {str(e)}")
                finally:
                    try:
                        page.close()
                        context.close()
                        browser.close()
                    except Exception:
                        pass

            if i < max_orders - 1:
                self.safe_log("   💤 Nettoyage RAM en cours... Pause 5s.")
                time.sleep(5)

        self.safe_log("🏁 TOUTES LES COMMANDES SONT TERMINÉES.")

if __name__ == "__main__":
    bot = StoreBot()
    bot.execute_stress_test("https://matrixecom.store/lp/lp-eae78876", max_orders=1)
