import asyncio
import re
import random
from playwright.async_api import async_playwright
from deep_translator import GoogleTranslator

# ──────────────────────────────────────────────
# NOT: Bu crawler Wikivoyage'dan mekanları kazır,
# doğrudan veritabanına kaydetmez, sadece dict döner.
# Kayıt işlemi app.py tarafından yapılır.
# ──────────────────────────────────────────────

translator = GoogleTranslator(source='auto', target='tr')

# ──────────────────────────────────────────────
# LOKAL AI — Hugging Face transformers
# Model ilk çalıştırmada ~300MB indirilir
# ──────────────────────────────────────────────
_ai_pipeline = None

def get_ai_pipeline():
    """Pipeline'ı lazy load et — sadece ihtiyaç olunca yükle."""
    global _ai_pipeline
    if _ai_pipeline is None:
        try:
            from transformers import pipeline
            print("[AI] Model hazırlanıyor (ilk seferde biraz zaman alabilir)...")
            _ai_pipeline = pipeline(
                "text2text-generation",
                model="google/mt5-small",
                tokenizer="google/mt5-small",
                max_new_tokens=80,
            )
            print("[AI] Model kullanıma hazır.")
        except Exception as e:
            print(f"[AI] Model yüklenemedi: {e}")
            _ai_pipeline = None
    return _ai_pipeline

def generate_description_local(place_name: str, city_name: str) -> str:
    """
    Lokal Hugging Face modeliyle mekan açıklaması üretir.
    Model yüklenemezse sabit bir fallback döner.
    """
    pipe = get_ai_pipeline()
    if pipe is None:
        return f"{place_name}, {city_name} şehrinin mutlaka görülmesi gereken noktalarından biridir. Tarihi ve kültürel dokusuyla ziyaretçilerini büyüler."

    try:
        prompt = (
            f"Türkçe kısa bir turistik mekan tanıtımı yaz: {place_name}, {city_name} şehrinde bulunan "
            f"tarihi ve turistik bir mekan. Kısa, bilgilendirici, 2 cümle."
        )
        result = pipe(prompt, do_sample=True, temperature=0.7)
        desc = result[0]["generated_text"].strip()

        if len(desc) < 20:
            return f"{place_name}, {city_name} şehrinin önemli turistik noktalarından biridir. Ziyaretçilere unutulmaz bir deneyim sunar."

        return desc
    except Exception as e:
        print(f"[AI] Üretim hatası ({place_name}): {e}")
        return f"{place_name}, {city_name} şehrinin görülmeye değer yerlerinden biridir."

# ──────────────────────────────────────────────
# Ulaşım anahtar kelimeleri
# ──────────────────────────────────────────────
TRANSPORT_KEYWORDS = [
    "havalimanı", "havalimani", "airport", "istasyon", "station",
    "otogar", "garı", "gari", "gar ", "metro", "terminal",
    "tren", "ferry", "feribot", "liman", "port", "tramvay", "bus"
]

def contains_transport_keywords(text: str) -> bool:
    if not text:
        return False
    text_lower = text.lower()
    text_normalized = text.replace('I', 'ı').replace('İ', 'i').lower()
    return any(kw in text_lower or kw in text_normalized for kw in TRANSPORT_KEYWORDS)

def safe_translate(text):
    if not text or len(text.strip()) == 0:
        return ""
    try:
        translated = translator.translate(text[:500])
        return translated if translated else text
    except Exception as e:
        print(f"Çeviri hatası: {e}")
        return text

def clean_text(text):
    if not text:
        return ""
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'^[\d\.\)]+\s*|^[•\-\*]\s*', '', text.strip())
    text = re.sub(r'\(güncellendi\s+[^)]+\)', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\(updated\s+[^)]+\)', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\[\s*edit\s*\]|\[\s*düzenle\s*\]', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\bdüzenle\b', '', text, flags=re.IGNORECASE)
    text = text.replace('\n', ' ').replace('\r', ' ').strip()
    return text

def clean_description(text: str) -> str:
    """Telefon, saat, fiyat, adres ve gereksiz kodları temizler."""
    if not text:
        return ""
    text = re.sub(r'[\+\(]?[\d\s\-\(\)]{7,}', '', text)
    text = re.sub(r'\b(Mo|Tu|We|Th|Fr|Sa|Su|Mon|Tue|Wed|Thu|Fri|Sat|Sun)[\w\s\:\-–,]+\d{2}:\d{2}', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\d{2}:\d{2}\s*[-–]\s*\d{2}:\d{2}', '', text)
    text = re.sub(r'\b(adult|child|free|ücretsiz|giriş|entry|ticket|bilet)[\w\s\.\,€\$₺£]*\d*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'[€\$₺£]\s*\d+[\.,]?\d*', '', text)
    text = re.sub(r'\d+[\.,]\d*\s*(TL|EUR|USD|GBP)', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\([A-Z]{2,4}\s+IATA\)', '', text)
    text = re.sub(r'\(updated[^\)]*\)', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\(edit\)', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\b\w+\s+(Cd|Sk|Blv|St|Ave|Rd|Str)\.?\s*\d*', '', text)
    text = re.sub(r'[☎☏✆📞]', '', text)
    text = re.sub(r'\s{2,}', ' ', text)
    text = re.sub(r'^[\s,\.\-–:;]+|[\s,\.\-–:;]+$', '', text)
    text = re.sub(r'\(\s*\)', '', text)
    text = re.sub(r'\s{2,}', ' ', text)
    return text.strip()

async def crawl_wikivoyage(city_name: str) -> dict:
    """
    Wikivoyage'dan şehre ait mekanları kazır.
    Açıklaması boş veya kısa olan turistik mekanlar için lokal AI modeliyle açıklama üretir.

    Dönen dict yapısı:
    {
        "status":      "success" | "error",
        "city":        str,
        "count":       int,
        "attractions": [
            {"title": str, "description": str, "type": "attraction" | "transport"},
            ...
        ]
    }
    """
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.1 Safari/605.1.15",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    ]

    city_name = city_name.strip()
    print(f"[crawler] {city_name} için veri toplanıyor...")

    async with async_playwright() as p:
        try:
            browser = await p.chromium.launch(headless=True)
        except Exception as e:
            print(f"[crawler] Tarayıcı başlatma hatası: {e}")
            return {"status": "error", "message": str(e), "city": city_name, "count": 0, "attractions": []}

        context = await browser.new_context(
            user_agent=random.choice(user_agents),
            viewport={"width": 1920, "height": 1080},
        )
        page = await context.new_page()
        await asyncio.sleep(random.uniform(1.0, 3.0))

        try:
            url = f"https://en.wikivoyage.org/wiki/{city_name.title().replace(' ', '_')}"
            print(f"[crawler] URL: {url}")
            response = await page.goto(url, wait_until="domcontentloaded", timeout=45000)

            await page.wait_for_timeout(3000)
            try:
                await page.wait_for_selector(".vcard, .mw-parser-output", timeout=5000)
            except Exception:
                pass

            if response and response.status == 404:
                await browser.close()
                return {"status": "error", "message": "Şehir Wikivoyage'da bulunamadı.", "city": city_name, "count": 0, "attractions": []}

            title_text = await page.title()
            if any(kw in title_text for kw in ["Search", "Error", "does not exist"]):
                await browser.close()
                return {"status": "error", "message": "Şehir bulunamadı.", "city": city_name, "count": 0, "attractions": []}

            real_city_en = title_text.split(' - ')[0].split(' – ')[0].replace('Wikivoyage', '').strip()
            real_city_tr = safe_translate(real_city_en).title()

            await asyncio.sleep(random.uniform(0.5, 1.5))

            # ──────────────────────────────────────────────
            # Vcard ve liste elementlerini topla
            # ──────────────────────────────────────────────
            vcard_elements = await page.locator(".vcard").all()
            list_elements = []
            sections = ["See", "Do", "Buy", "Districts", "Landmarks", "Highlights", "Understand", "Gez", "Gör", "Yap"]
            for sec in sections:
                try:
                    items_h2 = await page.locator(f"h2:has-text('{sec}') ~ ul > li, h2:has-text('{sec}') ~ div > ul > li").all()
                    items_h3 = await page.locator(f"h3:has-text('{sec}') ~ ul > li, h3:has-text('{sec}') ~ div > ul > li").all()
                    list_elements.extend(items_h2 + items_h3)
                except Exception:
                    pass

            raw_elements = vcard_elements + list_elements

            # Eğer az element geldiyse genel seçicileri dene
            if len(raw_elements) < 5:
                print("[crawler] Az element bulundu, genel seçiciler deneniyor...")
                try:
                    content_lis = await page.locator(".mw-parser-output > ul > li, .mw-parser-output > div > ul > li, #mw-content-text li").all()
                    raw_elements = content_lis
                except Exception as e:
                    print(f"Genel seçici hatası: {e}")

            attractions = []
            seen_names = set()

            # ──────────────────────────────────────────────
            # Her bir elementi işle
            # ──────────────────────────────────────────────
            for attr in raw_elements:
                if len(attractions) >= 15:
                    break

                name_en = ""
                for selector in [".fn.org", ".listing-name", "bdi", "b", "strong", "a"]:
                    try:
                        el = attr.locator(selector)
                        if await el.count() > 0:
                            candidate = await el.first.inner_text()
                            if candidate and len(candidate.strip()) > 2:
                                candidate_clean = candidate.strip().lower()
                                if not any(stop in candidate_clean for stop in ["map", "website", "direction", "url", "coord", "http"]):
                                    name_en = candidate.strip()
                                    break
                    except Exception:
                        pass

                if not name_en:
                    try:
                        text_content = await attr.inner_text()
                        parts = text_content.split('.', 1)
                        if len(parts[0].strip()) > 2:
                            name_en = parts[0].strip()
                    except Exception:
                        pass

                desc_en = ""
                try:
                    desc_el = attr.locator(".listing-content")
                    if await desc_el.count() > 0:
                        desc_en = await desc_el.first.inner_text()
                except Exception:
                    pass

                if not desc_en.strip():
                    try:
                        full_text = await attr.inner_text()
                        exclude_selectors = [
                            ".listing-name", ".fn", ".org", ".listing-address", ".adr",
                            ".listing-directions", ".listing-phone", ".tel",
                            ".listing-fax", ".listing-email", ".email",
                            ".listing-hours", ".listing-price", ".listing-url", "a.external"
                        ]
                        to_remove = []
                        if name_en:
                            to_remove.append(name_en)
                        for sel in exclude_selectors:
                            try:
                                els = await attr.locator(sel).all()
                                for el in els:
                                    t = await el.inner_text()
                                    if t:
                                        to_remove.append(t)
                            except Exception:
                                pass

                        desc_en = full_text
                        for tr in to_remove:
                            if tr and tr in desc_en:
                                desc_en = desc_en.replace(tr, "", 1)

                        for pattern in [r"\(?https?://[^\s\)]+", r"\bmap\b", r"\bwebsite\b",
                                        r"\+\d[\d\s-]{8,}\d", r"latitude", r"longitude"]:
                            desc_en = re.sub(pattern, "", desc_en, flags=re.IGNORECASE)

                        desc_en = desc_en.strip()
                        if desc_en and desc_en[0] in [',', '-', '–', '.', ':', ';']:
                            desc_en = desc_en[1:].strip()
                    except Exception:
                        desc_en = ""

                clean_name_en = clean_text(name_en)[:100]
                clean_desc_en = clean_description(clean_text(desc_en))

                if not clean_name_en or clean_name_en.lower() in seen_names:
                    continue
                seen_names.add(clean_name_en.lower())

                name_tr = safe_translate(clean_name_en)
                if not name_tr or len(name_tr) < 3:
                    continue

                is_transport = (contains_transport_keywords(name_tr) or
                                contains_transport_keywords(clean_name_en))
                place_type = "transport" if is_transport else "attraction"

                # Açıklama üretimi veya çeviri
                if place_type == "transport":
                    if len(clean_desc_en) < 15:
                        desc_tr = "Şehre ulaşım için kullanılan ana nokta."
                    else:
                        desc_tr = safe_translate(clean_desc_en[:200])
                        if desc_tr and not desc_tr.endswith('.'):
                            desc_tr += "..."
                else:
                    if len(clean_desc_en) < 15:
                        print(f"[crawler] Açıklama yok, AI ile üretiliyor: {name_tr}")
                        desc_tr = generate_description_local(name_tr, real_city_tr)
                    else:
                        desc_tr = safe_translate(clean_desc_en[:200])
                        if desc_tr and not desc_tr.endswith('.'):
                            desc_tr += "..."

                attractions.append({
                    "title": name_tr,
                    "description": desc_tr[:350],
                    "type": place_type,
                })
                print(f"[crawler] {'🚌' if is_transport else '📍'} {name_tr}")

            # ──────────────────────────────────────────────
            # HEADER + PARAGRAPH FALLBACK (Hata düzeltildi)
            # ──────────────────────────────────────────────
            if len(attractions) < 5:
                print("[crawler] Hâlâ az mekan var, başlık+paragraf yöntemi deneniyor...")
                try:
                    headers = await page.locator(".mw-parser-output h3, .mw-parser-output h4").all()
                    stop_words = ["see", "do", "buy", "eat", "drink", "sleep", "understand",
                                "get in", "get around", "go next", "history", "climate"]
                    for header in headers:
                        if len(attractions) >= 15:
                            break
                        header_text = await header.inner_text()
                        clean_header = clean_text(header_text)
                        if not clean_header or len(clean_header) < 3:
                            continue
                        if any(s in clean_header.lower() for s in stop_words):
                            continue
                        
                        # HATA DÜZELTMESİ: nextElementSibling kontrolü
                        try:
                            sibling = await page.evaluate_handle("""
                                (el) => {
                                    let sib = el.nextElementSibling;
                                    while (sib && sib.tagName !== 'P' && sib.tagName !== 'DIV' && sib.tagName !== 'UL' && !sib.tagName.startsWith('H')) {
                                        sib = sib.nextElementSibling;
                                    }
                                    return sib;
                                }
                            """, header)
                            
                            if sibling:
                                sibling_el = sibling.as_element()
                                if sibling_el:
                                    desc_text = await sibling_el.inner_text()
                                    clean_desc = clean_description(clean_text(desc_text))
                                    if len(clean_desc) > 10 and clean_header.lower() not in seen_names:
                                        seen_names.add(clean_header.lower())
                                        name_tr = safe_translate(clean_header)
                                        if not name_tr:
                                            name_tr = clean_header
                                        is_transport = contains_transport_keywords(name_tr) or contains_transport_keywords(clean_header)
                                        place_type = "transport" if is_transport else "attraction"

                                        if place_type == "attraction" and len(clean_desc) < 15:
                                            desc_tr = generate_description_local(name_tr, real_city_tr)
                                        else:
                                            desc_tr = safe_translate(clean_desc[:200])
                                            if desc_tr and not desc_tr.endswith('.'):
                                                desc_tr += "..."

                                        attractions.append({
                                            "title": name_tr,
                                            "description": desc_tr[:350],
                                            "type": place_type,
                                        })
                                        print(f"[crawler] [fallback/{place_type}] {name_tr}")
                        except Exception as e:
                            print(f"Başlık işleme hatası: {e}")
                            continue
                            
                except Exception as e:
                    print(f"Başlık fallback genel hatası: {e}")

            print(f"[crawler] İşlem tamamlandı. {len(attractions)} mekan bulundu: {real_city_tr}")
            await browser.close()

            return {
                "status": "success",
                "city": real_city_tr,
                "count": len(attractions),
                "attractions": attractions,
            }

        except Exception as e:
            print(f"[crawler] Beklenmeyen hata: {e}")
            await browser.close()
            return {"status": "error", "message": str(e), "city": city_name, "count": 0, "attractions": []}


if __name__ == "__main__":
    res = asyncio.run(crawl_wikivoyage("Istanbul"))
    print(f"\n{'='*50}")
    print(f"Sonuç: {res['count']} mekan bulundu")
    for a in res['attractions'][:5]:
        print(f"  - {a['title']} ({a['type']})")