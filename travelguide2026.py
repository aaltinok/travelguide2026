import streamlit as st
import time
import asyncio
import random
from datetime import datetime

from database import *
from utils import *
from crawler import crawl_wikivoyage

# ============================================
# SAYFA YAPILANDIRMASI
# ============================================

st.set_page_config(
    page_title="TravelGuide - Seyahat Planlayıcı",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# PROFESYONEL BEYAZ TEMA CSS (GELİŞTİRİLMİŞ)
# ============================================

PROFESSIONAL_CSS = """
<style>
    /* Reset ve Temel Renkler - TAMAMEN BEYAZ ARKA PLAN */
    .stApp {
        background-color: #FFFFFF !important;
    }
    
    /* Tüm metinler koyu gri/siyah */
    h1, h2, h3, h4, h5, h6, p, label, div, span, li, .stMarkdown, .stTextInput, .stSelectbox, .stRadio, .stCheckbox {
        color: #1E293B !important;
    }
    
    /* Başlıklar */
    h1 {
        font-size: 2.5rem;
        font-weight: 700;
        color: #0F172A !important;
        margin-bottom: 1rem;
    }
    h2 {
        font-size: 1.8rem;
        font-weight: 600;
        border-left: 4px solid #3B82F6;
        padding-left: 1rem;
        margin: 1.5rem 0 1rem 0;
        color: #0F172A !important;
    }
    h3 {
        font-size: 1.3rem;
        font-weight: 600;
        color: #3B82F6 !important;
    }
    
    /* Sidebar - BEYAZ */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E2E8F0 !important;
    }
    [data-testid="stSidebar"] * {
        color: #1E293B !important;
    }
    [data-testid="stSidebar"] .stButton button {
        background-color: #F1F5F9 !important;
        color: #1E293B !important;
        border: none !important;
        text-align: left !important;
        justify-content: flex-start !important;
    }
    [data-testid="stSidebar"] .stButton button:hover {
        background-color: #E2E8F0 !important;
    }
    
    /* Butonlar - PROFESYONEL VE ETKİLEYİCİ */
    .stButton > button {
        background: linear-gradient(135deg, #3B82F6, #6366F1) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.6rem 1.2rem !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1) !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 10px 15px -3px rgba(59,130,246,0.3) !important;
        background: linear-gradient(135deg, #2563EB, #4F46E5) !important;
    }
    button[kind="secondary"] {
        background: white !important;
        color: #3B82F6 !important;
        border: 1px solid #CBD5E1 !important;
        box-shadow: none !important;
    }
    button[kind="secondary"]:hover {
        background: #F8FAFC !important;
        transform: translateY(-1px) !important;
    }
    
    /* Input ve Selectbox - OKUNABİLİR */
    .stTextInput > div > div > input, 
    .stSelectbox > div > div,
    .stTextArea textarea {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 12px !important;
        padding: 0.5rem 1rem !important;
        color: #1E293B !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: #3B82F6 !important;
        box-shadow: 0 0 0 3px rgba(59,130,246,0.1) !important;
    }
    /* Dropdown içindeki yazılar */
    .stSelectbox div[data-baseweb="select"] span {
        color: #1E293B !important;
    }
    
    /* Metric Kartları */
    [data-testid="stMetric"] {
        background: #FFFFFF !important;
        border-radius: 16px !important;
        padding: 1rem !important;
        border: 1px solid #E2E8F0 !important;
        box-shadow: 0 1px 2px 0 rgba(0,0,0,0.05) !important;
    }
    [data-testid="stMetric"] label {
        color: #475569 !important;
        font-weight: 500;
    }
    [data-testid="stMetric"] .stMetricValue {
        color: #3B82F6 !important;
        font-size: 2rem !important;
        font-weight: 700 !important;
    }
    
    /* Kartlar */
    .custom-card {
        background: #FFFFFF;
        border-radius: 20px;
        padding: 1.5rem;
        border: 1px solid #E2E8F0;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
        transition: all 0.2s;
    }
    .custom-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1);
    }
    
    /* Etiketler (Tag) */
    .tag {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.7rem;
        font-weight: 500;
        margin-right: 6px;
        background: #F1F5F9;
        color: #1E293B;
    }
    .tag-spring { background: #DCFCE7; color: #166534; }
    .tag-summer { background: #FEF3C7; color: #92400E; }
    .tag-fall { background: #FFEDD5; color: #9A3412; }
    .tag-winter { background: #E0F2FE; color: #075985; }
    .tag-gem { background: #FEF3C7; color: #78350F; }
    .tag-economy { background: #DCFCE7; color: #166534; }
    .tag-mid { background: #FEF3C7; color: #92400E; }
    .tag-luxury { background: #FEE2E2; color: #991B1B; }
    
    /* Hero */
    .hero {
        background: linear-gradient(135deg, #EFF6FF, #FFFFFF);
        border-radius: 24px;
        padding: 3rem 2rem;
        text-align: center;
        margin-bottom: 2rem;
        border: 1px solid #E2E8F0;
    }
    
    /* Divider */
    hr {
        margin: 1.5rem 0;
        border-color: #E2E8F0;
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: #F1F5F9; border-radius: 10px; }
    ::-webkit-scrollbar-thumb { background: #3B82F6; border-radius: 10px; }
    ::-webkit-scrollbar-thumb:hover { background: #2563EB; }
</style>
"""

st.markdown(PROFESSIONAL_CSS, unsafe_allow_html=True)

# ============================================
# SESSION STATE
# ============================================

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
    if "current_page" not in st.session_state:
        st.session_state.current_page = "home"
    if "checklist" not in st.session_state:
        st.session_state.checklist = {}
    if "surprise_city" not in st.session_state:
        st.session_state.surprise_city = None
    if "show_route_detail" not in st.session_state:
        st.session_state.show_route_detail = False
    if "selected_community_route" not in st.session_state:
        st.session_state.selected_community_route = None

init_session_state()

# ============================================
# YARDIMCI FONKSİYONLAR
# ============================================

def navigate_to(page):
    st.session_state.current_page = page
    st.rerun()

def reset_wizard():
    st.session_state.wizard_step = 1
    st.session_state.selected_city = None
    st.session_state.selected_attractions = []
    st.session_state.selected_days = 1
    st.session_state.generated_route = None
    st.session_state.budget_filter = "all"
    st.session_state.hidden_gem_filter = False

# ============================================
# ANA SAYFA
# ============================================

def show_home():
    st.markdown("""
    <div class="hero">
        <h1>✈️ TravelGuide</h1>
        <p style="font-size: 1.1rem; color: #475569;">Veriyle Planla, Bilgiyle Keşfet</p>
        <p style="color: #64748B;">50+ şehir, 500+ mekan, yapay zeka destekli rota planlama</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        search_city = st.text_input("", placeholder="🔍 Bir şehir adı yazın...", label_visibility="collapsed")
    with col2:
        if st.button("🎯 Plan Oluştur", use_container_width=True):
            if search_city:
                st.session_state.selected_city = search_city
                navigate_to("create_route")
    with col3:
        if st.button("🎲 Beni Şaşırt", use_container_width=True):
            navigate_to("surprise")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🏙️ Şehir", "50+")
    with col2:
        st.metric("📍 Mekan", "500+")
    with col3:
        st.metric("📊 Rota", "60+")
    with col4:
        st.metric("🤖 AI Destek", "✓")
    
    st.markdown("---")
    st.markdown("## 🌍 Popüler Şehirler")
    popular = ["İstanbul", "Paris", "Roma", "Londra", "Tokyo", "Antalya", "Dubai", "Bangkok"]
    cols = st.columns(4)
    for i, city in enumerate(popular):
        with cols[i % 4]:
            if st.button(f"📍 {city}", use_container_width=True):
                st.session_state.selected_city = city
                navigate_to("create_route")
    
    st.markdown("---")
    st.markdown("## 🧠 Ruh Haline Göre")
    moods = [("💕 Romantik", "Paris"), ("⛰️ Macera", "Antalya"), ("🏛️ Kültür", "Roma"), ("😌 Sakin", "Bali")]
    cols = st.columns(4)
    for i, (name, city) in enumerate(moods):
        with cols[i]:
            if st.button(name, use_container_width=True):
                st.session_state.selected_city = city
                navigate_to("create_route")

# ============================================
# BENİ ŞAŞIRT - TAMAMEN NATIVE (HTML YOK)
# ============================================

def show_surprise():
    st.markdown("## 🎲 Beni Şaşırt!")
    
    if st.button("← Geri", use_container_width=True):
        navigate_to("home")
    
    with st.spinner("🔍 Rastgele mekan seçiliyor..."):
        time.sleep(0.5)
        all_cities = get_all_cities()
        if not all_cities:
            st.error("Veritabanında şehir bulunamadı.")
            return
        
        if st.session_state.surprise_city is None:
            city_data = random.choice(all_cities)
            st.session_state.surprise_city = city_data["name"]
        else:
            city_check = get_city_by_name(st.session_state.surprise_city)
            if city_check:
                city_data = city_check
            else:
                city_data = random.choice(all_cities)
                st.session_state.surprise_city = city_data["name"]
        
        city_name = city_data["name"]
        attractions = get_attractions_by_city(city_name)
        if not attractions:
            st.info(f"{city_name} için mekan bulunamadı.")
            if st.button("🔄 Farklı Şehir"):
                st.session_state.surprise_city = None
                st.rerun()
            return
        
        attr = random.choice(attractions)
        
        # Fiyat ve sezon metinleri
        price_lvl = attr.get('price_level', 2)
        if price_lvl == 1:
            price_text = "💰 Ekonomik"
            price_class = "tag-economy"
        elif price_lvl == 2:
            price_text = "💰💰 Orta"
            price_class = "tag-mid"
        else:
            price_text = "💰💰💰 Lüks"
            price_class = "tag-luxury"
        
        season = attr.get('best_season', 'spring')
        season_map = {
            "spring": ("🌸 Bahar", "tag-spring"),
            "summer": ("☀️ Yaz", "tag-summer"),
            "fall": ("🍂 Sonbahar", "tag-fall"),
            "winter": ("❄️ Kış", "tag-winter")
        }
        season_text, season_class = season_map.get(season, ("🌸 Bahar", "tag-spring"))
        
        gem_text = "💎 Gizli Cevher" if attr.get('is_hidden_gem') else ""
        gem_class = "tag-gem" if gem_text else ""
        
        desc = attr.get('description', '')
        if len(desc) < 30:
            desc = f"{attr['title']}, {city_name} şehrinin mutlaka görülmesi gereken noktalarından biridir. Tarihi ve kültürel dokusuyla ziyaretçilerini büyüler."
        
        # HTML kullanmadan native Streamlit bileşenleri ile gösterim
        with st.container():
            st.markdown(f"### ✨ {attr['title']} ✨")
            # Etiketler için markdown ile class kullanımı (güvenli)
            cols_tags = st.columns([1,1,1])
            idx = 0
            if gem_text:
                with cols_tags[idx]:
                    st.markdown(f'<span class="tag {gem_class}">{gem_text}</span>', unsafe_allow_html=True)
                idx += 1
            with cols_tags[idx]:
                st.markdown(f'<span class="tag {season_class}">{season_text}</span>', unsafe_allow_html=True)
            with cols_tags[idx+1]:
                st.markdown(f'<span class="tag {price_class}">{price_text}</span>', unsafe_allow_html=True)
            
            st.markdown(f"**📍 {city_name}**")
            st.markdown(desc[:400])
            st.caption(f"🔍 {city_name} şehrinde {len(attractions)} mekan arasından seçildi")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("📍 Rotala", type="primary", use_container_width=True):
                st.session_state.selected_city = city_name
                st.session_state.wizard_step = 2
                st.session_state.selected_attractions = []
                st.session_state.surprise_city = None
                navigate_to("create_route")
        with col2:
            if st.button("🎲 Yeni", use_container_width=True):
                st.session_state.surprise_city = None
                st.rerun()
        with col3:
            if st.button("🏠 Ana Sayfa", use_container_width=True):
                st.session_state.surprise_city = None
                navigate_to("home")

# ============================================
# ROTA OLUŞTURMA
# ============================================

def show_create_route():
    st.markdown("## 📝 Rota Oluşturma")
    
    if st.button("← Ana Sayfa", use_container_width=True):
        reset_wizard()
        navigate_to("home")
    
    step = st.session_state.wizard_step
    
    # Stepper
    cols = st.columns(4)
    steps = ["1. Şehir", "2. Mekanlar", "3. Süre", "4. Rota"]
    for i, col in enumerate(cols):
        with col:
            if step == i + 1:
                st.markdown(f"**🔵 {steps[i]}**")
            else:
                st.markdown(f"⚪ {steps[i]}")
    st.markdown("---")
    
    # STEP 1
    if step == 1:
        st.markdown("### 🌍 Şehir Seç")
        popular = ["İstanbul", "Paris", "Roma", "Londra", "Tokyo", "Antalya"]
        cols = st.columns(3)
        for i, city in enumerate(popular):
            with cols[i % 3]:
                if st.button(f"📍 {city}", use_container_width=True):
                    st.session_state.selected_city = city
                    st.session_state.wizard_step = 2
                    st.rerun()
        city_input = st.text_input("Veya şehir adı yazın", placeholder="Örnek: İstanbul, Paris, Roma...")
        if st.button("🔍 Keşfet", type="primary", use_container_width=True):
            if city_input:
                city = get_city_by_name(city_input)
                if city:
                    st.session_state.selected_city = city["name"]
                    st.session_state.wizard_step = 2
                    st.rerun()
                else:
                    st.error(f"{city_input} bulunamadı.")
    
    # STEP 2
    elif step == 2:
        city_name = st.session_state.selected_city
        st.markdown(f"### 📍 {city_name} - Mekan Seç")
        
        col1, col2 = st.columns(2)
        with col1:
            budget = st.radio("Bütçe", ["Tümü", "Ekonomik", "Orta", "Lüks"], horizontal=True)
            budget_map = {"Tümü": "all", "Ekonomik": "economy", "Orta": "mid", "Lüks": "luxury"}
            st.session_state.budget_filter = budget_map.get(budget, "all")
        with col2:
            st.session_state.hidden_gem_filter = st.checkbox("💎 Sadece Gizli Cevherler")
        
        attractions = get_attractions_filtered(city_name, st.session_state.budget_filter, st.session_state.hidden_gem_filter)
        st.markdown(f"**📌 {len(attractions)} mekan bulundu**")
        
        if not attractions:
            st.warning("Mekan bulunamadı.")
        else:
            for attr in attractions:
                is_selected = attr["id"] in st.session_state.selected_attractions
                price_lvl = attr.get('price_level', 2)
                if price_lvl == 1:
                    price_tag = '<span class="tag tag-economy">💰 Ekonomik</span>'
                elif price_lvl == 2:
                    price_tag = '<span class="tag tag-mid">💰💰 Orta</span>'
                else:
                    price_tag = '<span class="tag tag-luxury">💰💰💰 Lüks</span>'
                season = attr.get('best_season', 'spring')
                if season == "spring":
                    season_tag = '<span class="tag tag-spring">🌸 Bahar</span>'
                elif season == "summer":
                    season_tag = '<span class="tag tag-summer">☀️ Yaz</span>'
                elif season == "fall":
                    season_tag = '<span class="tag tag-fall">🍂 Sonbahar</span>'
                else:
                    season_tag = '<span class="tag tag-winter">❄️ Kış</span>'
                gem_tag = '<span class="tag tag-gem">💎 Gizli Cevher</span>' if attr.get('is_hidden_gem') else ''
                
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.markdown(f"""
                    <div style="padding: 0.5rem 0;">
                        <strong>{attr['title']}</strong>
                        <div>{gem_tag} {season_tag} {price_tag}</div>
                        <small style="color: #64748B;">{attr.get('description', '')[:100]}...</small>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    if is_selected:
                        if st.button("✓ Seçildi", key=f"sel_{attr['id']}", use_container_width=True):
                            st.session_state.selected_attractions.remove(attr["id"])
                            st.rerun()
                    else:
                        if st.button("+ Seç", key=f"sel_{attr['id']}", use_container_width=True):
                            st.session_state.selected_attractions.append(attr["id"])
                            st.rerun()
        
        st.markdown(f"**Seçilen: {len(st.session_state.selected_attractions)} mekan**")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("← Geri", use_container_width=True):
                st.session_state.wizard_step = 1
                st.rerun()
        with col2:
            if len(st.session_state.selected_attractions) > 0:
                if st.button("Devam →", type="primary", use_container_width=True):
                    st.session_state.wizard_step = 3
                    st.rerun()
    
    # STEP 3
    elif step == 3:
        st.markdown("### 📅 Süre Seç")
        days = st.session_state.selected_days
        cols = st.columns(5)
        for i, d in enumerate([1, 2, 3, 4, 5]):
            with cols[i]:
                if st.button(f"{d} Gün", use_container_width=True, type="primary" if days == d else "secondary"):
                    st.session_state.selected_days = d
                    st.rerun()
        st.markdown(f"**Seçilen: {days} Gün**")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("← Geri", use_container_width=True):
                st.session_state.wizard_step = 2
                st.rerun()
        with col2:
            if st.button("🚀 Rota Oluştur", type="primary", use_container_width=True):
                selected_data = []
                for aid in st.session_state.selected_attractions:
                    attr = get_attraction_by_id(aid)
                    if attr:
                        selected_data.append({
                            "id": attr["id"],
                            "name": attr["title"],
                            "desc": attr.get("description", ""),
                            "price_level": attr.get("price_level", 2)
                        })
                if selected_data:
                    route_plan = generate_route_plan(selected_data, days, st.session_state.selected_city)
                    st.session_state.generated_route = route_plan
                    st.session_state.wizard_step = 4
                    st.rerun()
    
    # STEP 4
    elif step == 4:
        route = st.session_state.generated_route
        if not route:
            st.error("Rota oluşturulamadı.")
            return
        st.markdown(f"## 🗺️ {route['title']}")
        st.markdown(f"📍 {route['city']} • {route['days']} Gün • {route['date']}")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("💾 Kaydet", type="primary", use_container_width=True):
                save_route(route['title'], route['city'], route['days'], route, "default")
                st.success("Kaydedildi!")
        with col2:
            html_content = export_route_to_html(route)
            st.download_button("📄 İndir", data=html_content, file_name=f"{route['title'].replace(' ', '_')}.html", mime="text/html", use_container_width=True)
        st.markdown("---")
        for day in route.get('plan', []):
            if not day.get('stops'):
                continue
            st.markdown(f"### 📅 {day['day']}. Gün")
            for idx, stop in enumerate(day.get('stops', [])):
                travel = generate_travel_info()
                st.markdown(f"""
                <div style="background:#FFFFFF; border-radius:16px; padding:1rem; margin-bottom:0.5rem; border:1px solid #E2E8F0;">
                    <strong>{idx+1}. {stop.get('name', '')}</strong>
                    <p style="color:#64748B;">{stop.get('desc', '')[:150]}...</p>
                    <small>🚶 {travel['type']} • {travel['distance']} • {travel['time']}</small>
                </div>
                """, unsafe_allow_html=True)
            st.markdown("---")
        if st.button("🔄 Yeni Rota", use_container_width=True):
            reset_wizard()
            navigate_to("create_route")

# ============================================
# KAYDEDİLEN ROTALAR
# ============================================

def show_saved_routes():
    st.markdown("## 📌 Rotalarım")
    if st.button("← Geri", use_container_width=True):
        navigate_to("home")
    routes = get_saved_routes()
    if not routes:
        st.info("Henüz kayıtlı rota yok.")
        if st.button("Yeni Rota Oluştur"):
            reset_wizard()
            navigate_to("create_route")
    else:
        for route in routes:
            with st.container():
                st.markdown(f"""
                <div style="background:#FFFFFF; border-radius:16px; padding:1rem; margin-bottom:0.5rem; border:1px solid #E2E8F0;">
                    <h4>{route.get('title', '')}</h4>
                    <p>📍 {route.get('city', '')} • {route.get('days', 0)} Gün</p>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"🗑️ Sil", key=f"del_{route.get('id')}", use_container_width=True):
                    delete_saved_route(route.get('id'))
                    st.rerun()
                st.divider()

# ============================================
# TOPLULUK ROTALARI
# ============================================

def show_community_routes():
    st.markdown("## 🌍 Topluluk Rotaları")
    
    if st.button("← Geri", use_container_width=True):
        st.session_state.show_route_detail = False
        navigate_to("home")
    
    # Eğer detay modundaysak rotayı göster
    if st.session_state.get("show_route_detail", False):
        route = st.session_state.get("selected_community_route")
        if route:
            st.markdown(f"## 📖 {route.get('title', 'Rota Detayı')}")
            st.markdown(f"📍 {route.get('city', '')} • {route.get('days', 0)} Gün • ❤️ {route.get('likes', 0)} beğeni")
            
            route_data = route.get("route_data")
            if route_data and isinstance(route_data, dict) and route_data.get("plan"):
                plan = route_data.get("plan", [])
                for day in plan:
                    if day.get("stops"):
                        st.markdown(f"### 📅 {day.get('day', 1)}. Gün")
                        for idx, stop in enumerate(day.get("stops", [])):
                            st.markdown(f"**{idx+1}. {stop.get('name', '')}**")
                            st.caption(stop.get("desc", "")[:150])
                            st.divider()
            else:
                st.info("Bu rotanın detaylı planı henüz eklenmemiş. Aşağıdaki butonu kullanarak benzer bir rota oluşturabilirsiniz.")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("➕ Bu şehir için rota oluştur", use_container_width=True):
                    st.session_state.selected_city = route["city"]
                    st.session_state.show_route_detail = False
                    reset_wizard()
                    navigate_to("create_route")
            with col2:
                if st.button("← Rotalara dön", use_container_width=True):
                    st.session_state.show_route_detail = False
                    st.rerun()
        else:
            st.error("Rota bilgisi alınamadı.")
            st.session_state.show_route_detail = False
            st.rerun()
        return
    
    # Normal liste görünümü
    routes = get_community_routes()
    
    if not routes:
        st.info("Henüz topluluk rotası yok.")
    else:
        for route in routes:
            with st.container():
                st.markdown(f"""
                <div style="background:#FFFFFF; border-radius:16px; padding:1rem; margin-bottom:0.5rem; border:1px solid #E2E8F0;">
                    <h4>{route.get('title', '')}</h4>
                    <p>📍 {route.get('city', '')} • {route.get('days', 0)} Gün • ❤️ {route.get('likes', 0)}</p>
                </div>
                """, unsafe_allow_html=True)
                col1, col2 = st.columns(2)
                with col1:
                    if st.button(f"❤️ Beğen", key=f"like_{route.get('id')}", use_container_width=True):
                        like_community_route(route.get('id'))
                        st.rerun()
                with col2:
                    if st.button(f"📖 Detay", key=f"detail_{route.get('id')}", use_container_width=True):
                        st.session_state.selected_community_route = route
                        st.session_state.show_route_detail = True
                        st.rerun()
                st.divider()

# ============================================
# VALİZ LİSTESİ
# ============================================

def show_checklist():
    st.markdown("## 🧳 Valiz Listesi")
    
    if st.button("← Geri", use_container_width=True):
        navigate_to("home")
    
    st.markdown("**Seyahat Tipi Seçin:**")
    col1, col2, col3, col4 = st.columns(4)
    trip_types = {
        "city": "🏙️ Şehir",
        "beach": "🏖️ Plaj",
        "mountain": "⛰️ Dağ",
        "camping": "🏕️ Kamp"
    }
    selected_trip = st.session_state.get("selected_trip", "city")
    with col1:
        if st.button("🏙️ Şehir", use_container_width=True, type="primary" if selected_trip == "city" else "secondary"):
            st.session_state.selected_trip = "city"
            st.rerun()
    with col2:
        if st.button("🏖️ Plaj", use_container_width=True, type="primary" if selected_trip == "beach" else "secondary"):
            st.session_state.selected_trip = "beach"
            st.rerun()
    with col3:
        if st.button("⛰️ Dağ", use_container_width=True, type="primary" if selected_trip == "mountain" else "secondary"):
            st.session_state.selected_trip = "mountain"
            st.rerun()
    with col4:
        if st.button("🏕️ Kamp", use_container_width=True, type="primary" if selected_trip == "camping" else "secondary"):
            st.session_state.selected_trip = "camping"
            st.rerun()
    
    trip_type = st.session_state.get("selected_trip", "city")
    items = get_checklist_template(trip_type)
    
    st.markdown("### ✅ Hazırlık Listesi")
    for item in items:
        checked = st.checkbox(item, value=st.session_state.checklist.get(item, False))
        st.session_state.checklist[item] = checked
    
    if st.button("💾 Valiz Listesini Kaydet", type="primary", use_container_width=True):
        st.success("✅ Valiz listeniz kaydedildi!")
        
# ============================================
# SIDEBAR
# ============================================

with st.sidebar:
    st.markdown("## ✈️ TravelGuide")
    st.markdown("---")
    menu = [
        ("🏠 Ana Sayfa", "home"),
        ("✏️ Rota Oluştur", "create_route"),
        ("📚 Rotalarım", "saved_routes"),
        ("🌍 Topluluk", "community_routes"),
        ("🧳 Valiz", "checklist"),
        ("🎲 Şaşırt", "surprise")
    ]
    for label, page in menu:
        if st.button(label, use_container_width=True, key=f"menu_{page}"):
            if page == "create_route":
                reset_wizard()
            navigate_to(page)
    st.markdown("---")
    st.markdown("v2.0 • 50+ Şehir")

# ============================================
# SAYFA YÖNLENDİRME
# ============================================

pages = {
    "home": show_home,
    "create_route": show_create_route,
    "saved_routes": show_saved_routes,
    "community_routes": show_community_routes,
    "checklist": show_checklist,
    "surprise": show_surprise
}
pages.get(st.session_state.current_page, show_home)()