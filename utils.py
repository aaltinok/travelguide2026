import random
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
import streamlit as st

SEASON_NAMES = {
    "spring": "🌸 Bahar", "summer": "☀️ Yaz", "fall": "🍂 Sonbahar",
    "winter": "❄️ Kış", "all": "🌍 Tüm Yıl"
}
SEASON_COLORS = {
    "spring": "#C8E6C9", "summer": "#FFECB3", "fall": "#FFCCBC",
    "winter": "#B3E5FC", "all": "#E0E0E0"
}
PRICE_NAMES = {1: "💰 Ekonomik", 2: "💰💰 Orta", 3: "💰💰💰 Lüks"}
PRICE_ICONS = {1: "💰", 2: "💰💰", 3: "💰💰💰"}

def get_price_icon(price_level: int) -> str:
    return PRICE_ICONS.get(price_level, "💰")
def get_price_name(price_level: int) -> str:
    return PRICE_NAMES.get(price_level, "💰 Orta")
def get_season_name(season: str) -> str:
    return SEASON_NAMES.get(season, "🌸 Bahar")
def get_season_badge_html(season: str) -> str:
    return f'<span style="background:{SEASON_COLORS.get(season, "#E0E0E0")}; padding:2px 8px; border-radius:20px; font-size:0.7rem;">{SEASON_NAMES.get(season, "🌸 Bahar")}</span>'
def get_hidden_gem_badge_html() -> str:
    return '<span style="background:#E85D3A; color:white; padding:2px 8px; border-radius:20px; font-size:0.7rem;">💎 Gizli Cevher</span>'

def generate_travel_info(from_place: str = None, to_place: str = None) -> Dict[str, Any]:
    is_walk = random.random() > 0.6
    if is_walk:
        return {"type": "Yürüyüş", "icon": "🚶", "distance": f"{random.randint(200, 800)} metre", "time": f"{random.randint(5, 15)} dakika", "co2": "0 kg", "cost": "0 €"}
    methods = ["Metro", "Otobüs", "Taksi", "Tramvay", "Bisiklet"]
    method = random.choice(methods)
    icons = {"Metro": "🚇", "Otobüs": "🚌", "Taksi": "🚕", "Tramvay": "🚊", "Bisiklet": "🚲"}
    costs = {"Metro": "1.5 €", "Otobüs": "1.5 €", "Taksi": "8-12 €", "Tramvay": "1.5 €", "Bisiklet": "0 €"}
    return {"type": method, "icon": icons.get(method, "🚌"), "distance": f"{random.uniform(0.5, 4.0):.1f} km", "time": f"{random.randint(8, 25)} dakika", "co2": f"{random.uniform(0.1, 1.5):.1f} kg" if method != "Bisiklet" else "0 kg", "cost": costs.get(method, "2 €")}

def get_season_hint(city_name: str) -> Dict[str, str]:
    hints = {
        "İstanbul": {"season": "spring", "text": "🌸 İstanbul için en güzel zaman İlkbahar (Nisan-Mayıs)."},
        "Paris": {"season": "spring", "text": "🌷 Paris bahar aylarında büyülüdür!"},
        "Roma": {"season": "spring", "text": "🏛️ Roma için İlkbahar ve Sonbahar en iyisidir."},
        "Londra": {"season": "summer", "text": "☂️ Londra'da yaz ayları daha az yağmurludur."},
        "Barselona": {"season": "summer", "text": "🌊 Barselona için yaz ayları plaj keyfi için harikadır."},
        "Amsterdam": {"season": "spring", "text": "🌷 Amsterdam için Nisan-Mayıs lale mevsimidir."},
        "Prag": {"season": "spring", "text": "🏰 Prag için İlkbahar ve Sonbahar idealdir."},
        "Viyana": {"season": "spring", "text": "🎵 Viyana için Nisan-Mayıs ve Eylül-Ekim en iyisidir."},
        "Tokyo": {"season": "spring", "text": "🌸 Tokyo için Mart-Nisan aylarında kiraz çiçekleri açar!"},
        "Antalya": {"season": "summer", "text": "🌊 Antalya için yaz ayları plaj keyfi için harikadır."},
        "Şanlıurfa": {"season": "spring", "text": "🏛️ Şanlıurfa için İlkbahar ayları idealdir, sıcaklar çok yükselmeden gelin."},
        "Berlin": {"season": "spring", "text": "🏛️ Berlin için İlkbahar ve Yaz ayları idealdir."},
        "Madrid": {"season": "spring", "text": "💃 Madrid için İlkbahar ayları hava güzeldir."},
        "Lizbon": {"season": "summer", "text": "🌊 Lizbon için yaz ayları plaj ve güneş keyfi."},
        "Dublin": {"season": "summer", "text": "🍀 Dublin için yaz ayları daha az yağmurludur."},
        "Kopenhag": {"season": "summer", "text": "🚲 Kopenhag için yaz ayları bisiklet turu için ideal."},
        "Stockholm": {"season": "summer", "text": "🏰 Stockholm için yaz ayları günler uzundur."},
        "Oslo": {"season": "summer", "text": "🏔️ Oslo için yaz ayları doğa yürüyüşü için ideal."},
        "Helsinki": {"season": "summer", "text": "🏛️ Helsinki için yaz ayları deniz kenarı keyfi."},
        "Tokyo": {"season": "spring", "text": "🌸 Tokyo için Mart-Nisan kiraz çiçeği mevsimi."},
        "Seul": {"season": "spring", "text": "🌸 Seul için Nisan-Mayıs kiraz çiçekleri açar."},
        "Bangkok": {"season": "winter", "text": "🏯 Bangkok için Kasım-Şubat arası serin ve kurudur."},
        "Singapur": {"season": "spring", "text": "🏙️ Singapur için yıl boyu sıcak, Şubat-Nisan idealdir."},
        "Dubai": {"season": "winter", "text": "🏜️ Dubai için Kasım-Mart arası serin ve keyiflidir."},
        "Kahire": {"season": "spring", "text": "🏛️ Kahire için Mart-Nisan ayları idealdir."},
        "Capetown": {"season": "summer", "text": "🏔️ Capetown için Kasım-Şubat yaz ayları idealdir."},
        "Marakeş": {"season": "spring", "text": "🏯 Marakeş için Mart-Mayıs ayları idealdir."},
        "Nairobi": {"season": "summer", "text": "🦁 Nairobi için Temmuz-Ekim safari için en iyi zamandır."},
        "Fas": {"season": "spring", "text": "🏯 Fas için Mart-Mayıs ayları idealdir."},
    }
    return hints.get(city_name, {"season": "summer", "text": "🌞 Bu şehir için İlkbahar ve Yaz ayları idealdir."})

def get_local_dictionary(city_name: str) -> List[Dict[str, str]]:
    dictionaries = {
        "İstanbul": [{"word": "Merhaba", "meaning": "Selamlaşma", "pronunciation": "Mer-ha-ba"}, {"word": "Teşekkür ederim", "meaning": "Şükran ifadesi", "pronunciation": "Te-şek-kür e-de-rim"}, {"word": "Ne kadar?", "meaning": "Fiyat sorma", "pronunciation": "Ne ka-dar"}, {"word": "Güle güle", "meaning": "Veda etme", "pronunciation": "Gü-le gü-le"}],
        "Paris": [{"word": "Bonjour", "meaning": "Günaydın / Merhaba", "pronunciation": "Bon-jur"}, {"word": "Merci", "meaning": "Teşekkürler", "pronunciation": "Mer-si"}, {"word": "Au revoir", "meaning": "Hoşça kal", "pronunciation": "Ö rö-vuar"}, {"word": "S'il vous plaît", "meaning": "Lütfen", "pronunciation": "Sil vu ple"}],
        "Roma": [{"word": "Ciao", "meaning": "Merhaba / Hoşça kal", "pronunciation": "Çao"}, {"word": "Grazie", "meaning": "Teşekkürler", "pronunciation": "Grat-si-ye"}, {"word": "Per favore", "meaning": "Lütfen", "pronunciation": "Per fa-vo-re"}, {"word": "Arrivederci", "meaning": "Hoşça kal", "pronunciation": "Ar-ri-ve-der-çi"}],
        "Barselona": [{"word": "Hola", "meaning": "Merhaba", "pronunciation": "O-la"}, {"word": "Gracias", "meaning": "Teşekkürler", "pronunciation": "Grat-si-as"}, {"word": "Adiós", "meaning": "Hoşça kal", "pronunciation": "A-di-yos"}, {"word": "Por favor", "meaning": "Lütfen", "pronunciation": "Por fa-vor"}],
        "Tokyo": [{"word": "Konnichiwa", "meaning": "Merhaba", "pronunciation": "Kon-ni-çi-va"}, {"word": "Arigatou", "meaning": "Teşekkürler", "pronunciation": "A-ri-ga-to"}, {"word": "Sayonara", "meaning": "Hoşça kal", "pronunciation": "Sa-yo-na-ra"}, {"word": "Onegaishimasu", "meaning": "Lütfen", "pronunciation": "O-ne-gay-şi-mas"}],
    }
    return dictionaries.get(city_name, dictionaries.get("İstanbul", [{"word": "Merhaba", "meaning": "Selamlaşma", "pronunciation": "Mer-ha-ba"}]))

def get_checklist_template(trip_type: str) -> List[str]:
    templates = {
        "city": ["Pasaport", "Cüzdan & Para", "Telefon & Şarj Aleti", "Rahat Ayakkabı", "Hafif Ceket", "Powerbank"],
        "beach": ["Mayo & Bikini", "Güneş Kremi", "Plaj Havlusu", "Terlik", "Şapka & Güneş Gözlüğü", "Kitab"],
        "mountain": ["Bot", "Termal İçlik", "Rüzgarlık", "Eldiven & Bere", "Sırt Çantası", "Su matarası"],
        "camping": ["Çadır", "Uyku Tulumu", "Mat", "Kafa Feneri", "Yakıt/Ocak", "İlk Yardım Çantası"],
    }
    return templates.get(trip_type, templates["city"])

def get_mood_suggestions(mood: str) -> List[str]:
    suggestions = {"romantic": ["Paris", "Venedik", "Santorini", "Prag"], "adventure": ["Antalya", "İnterlaken", "Dubai", "Nairobi"], "culture": ["Roma", "İstanbul", "Atina", "Berlin"], "chill": ["Bali", "Phuket", "Antalya", "Capetown"]}
    return suggestions.get(mood, ["Paris", "Roma", "İstanbul"])

def get_region_suggestions(region: str) -> str:
    regions = {"europe": "Paris", "asia": "Tokyo", "africa": "Marakeş"}
    return regions.get(region, "Paris")

def get_holiday_suggestions(holiday: str) -> str:
    holidays = {"family": "İstanbul", "romantic": "Paris", "solo": "Barselona", "friends": "Amsterdam"}
    return holidays.get(holiday, "İstanbul")

def generate_route_plan(selected_attractions: List[Dict], days: int, city_name: str) -> Dict[str, Any]:
    plan = []
    for i in range(days):
        plan.append({"day": i + 1, "stops": []})
    for idx, attraction in enumerate(selected_attractions):
        plan[idx % days]["stops"].append(attraction)
    return {"id": str(datetime.now().timestamp()), "title": f"{city_name} Gezisi ({days} Gün)", "city": city_name, "days": days, "date": datetime.now().strftime("%d.%m.%Y"), "plan": plan}

def export_route_to_html(route_data: Dict) -> str:
    title = route_data.get("title", "Rota")
    city = route_data.get("city", "")
    days = route_data.get("days", 1)
    date = route_data.get("date", datetime.now().strftime("%d.%m.%Y"))
    plan = route_data.get("plan", [])
    html = f"""<!DOCTYPE html><html><head><meta charset="UTF-8"><title>{title}</title><style>body{{font-family:Arial;padding:2rem;max-width:800px;margin:0 auto;}}h1{{color:#E85D3A;}}.day-title{{background:#2D4059;color:white;padding:0.5rem;margin:1rem 0;}}.stop{{border-left:3px solid #E85D3A;padding:0.5rem;margin:0.5rem 0;}}.footer{{margin-top:2rem;font-size:0.8rem;color:gray;}}</style></head><body><h1>{title}</h1><p><strong>Şehir:</strong> {city} | <strong>Süre:</strong> {days} Gün | <strong>Tarih:</strong> {date}</p>"""
    for day in plan:
        if not day.get("stops"):
            continue
        html += f'<div class="day-title">📅 {day.get("day", 1)}. Gün</div>'
        for idx, stop in enumerate(day.get("stops", [])):
            html += f'<div class="stop"><strong>{idx+1}. {stop.get("name", "")}</strong><p>{stop.get("desc", "")[:150]}...</p></div>'
    html += f'<div class="footer">TravelGuide ile oluşturuldu - {datetime.now().strftime("%d.%m.%Y %H:%M")}</div></body></html>'
    return html

def init_session_state():
    if "wizard_step" not in st.session_state:
        st.session_state.wizard_step = 1
    if "selected_city" not in st.session_state:
        st.session_state.selected_city = None
    if "selected_attractions" not in st.session_state:
        st.session_state.selected_attractions = []
    if "selected_days" not in st.session_state:
        st.session_state.selected_days = 1
    if "generated_route" not in st.session_state:
        st.session_state.generated_route = None
    if "budget_filter" not in st.session_state:
        st.session_state.budget_filter = "all"
    if "hidden_gem_filter" not in st.session_state:
        st.session_state.hidden_gem_filter = False