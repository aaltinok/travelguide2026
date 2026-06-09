import json
import random
from typing import List, Dict, Optional
from datetime import datetime
from supabase import create_client, Client

# ============================================
# SUPABASE BAĞLANTISI
# ============================================

SUPABASE_URL = "https://htmwpeeneuzgacckcklq.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imh0bXdwZWVuZXV6Z2FjY2tja2xxIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODA5NDc5MjcsImV4cCI6MjA5NjUyMzkyN30.PLO5-edrKa4-Vvsg6alHdAjv_tSyrM80wemnM8ycEQ8"

try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("✅ Supabase bağlantısı başarılı!")
except Exception as e:
    print(f"❌ Supabase bağlantı hatası: {e}")
    exit(1)

# ============================================
# ŞEHİR İŞLEMLERİ
# ============================================

def get_all_cities() -> List[Dict]:
    response = supabase.table("cities").select("*").order("name").execute()
    return response.data if response.data else []

def get_city_by_name(city_name: str) -> Optional[Dict]:
    response = supabase.table("cities").select("*").eq("name", city_name).execute()
    return response.data[0] if response.data else None

def get_cities_by_continent(continent: str) -> List[Dict]:
    response = supabase.table("cities").select("*").eq("continent", continent).order("name").execute()
    return response.data if response.data else []

# ============================================
# MEKAN İŞLEMLERİ
# ============================================

def get_attractions_by_city(city_name: str) -> List[Dict]:
    response = supabase.table("attractions").select("*, cities!inner(name)").eq("cities.name", city_name).execute()
    return response.data if response.data else []

def get_attractions_filtered(city_name: str, budget: str = "all", hidden_gem_only: bool = False) -> List[Dict]:
    attrs = get_attractions_by_city(city_name)
    if budget != "all":
        bmap = {"economy": 1, "mid": 2, "luxury": 3}
        target = bmap.get(budget, 0)
        attrs = [a for a in attrs if a.get("price_level") == target]
    if hidden_gem_only:
        attrs = [a for a in attrs if a.get("is_hidden_gem", False)]
    return attrs

def get_attraction_by_id(aid: int) -> Optional[Dict]:
    response = supabase.table("attractions").select("*").eq("id", aid).execute()
    return response.data[0] if response.data else None

# ============================================
# KULLANICI ROTALARI
# ============================================

def save_route(title: str, city: str, days: int, route_data: Dict, user_id: str = "default") -> int:
    response = supabase.table("saved_routes").insert({
        "user_id": user_id, "title": title, "city": city, "days": days,
        "route_data": route_data, "created_at": datetime.now().isoformat()
    }).execute()
    return response.data[0]["id"] if response.data else 0

def get_saved_routes(user_id: str = "default") -> List[Dict]:
    response = supabase.table("saved_routes").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
    return response.data if response.data else []

def delete_saved_route(route_id: int, user_id: str = "default") -> bool:
    response = supabase.table("saved_routes").delete().eq("id", route_id).eq("user_id", user_id).execute()
    return len(response.data) > 0

# ============================================
# TOPLULUK ROTALARI
# ============================================

def get_community_routes() -> List[Dict]:
    response = supabase.table("community_routes").select("*").order("likes", desc=True).execute()
    routes = response.data if response.data else []
    for r in routes:
        if isinstance(r.get("locations"), str):
            r["locations"] = json.loads(r["locations"])
        if isinstance(r.get("comments"), str):
            r["comments"] = json.loads(r["comments"])
    return routes

def like_community_route(route_id: int) -> int:
    response = supabase.table("community_routes").select("likes").eq("id", route_id).execute()
    if response.data:
        current = response.data[0]["likes"]
        supabase.table("community_routes").update({"likes": current + 1}).eq("id", route_id).execute()
        return current + 1
    return 0

def add_comment_to_community_route(route_id: int, user: str, comment: str) -> bool:
    response = supabase.table("community_routes").select("comments").eq("id", route_id).execute()
    if response.data:
        comments = response.data[0]["comments"] or []
        if isinstance(comments, str):
            comments = json.loads(comments)
        comments.append({"user": user, "text": comment, "date": datetime.now().strftime("%d.%m.%Y %H:%M")})
        supabase.table("community_routes").update({"comments": comments}).eq("id", route_id).execute()
        return True
    return False

# ============================================
# ÖNE ÇIKAN ROTALAR
# ============================================

def get_featured_routes(limit: int = 15) -> List[Dict]:
    response = supabase.table("featured_routes").select("*").order("likes", desc=True).limit(limit).execute()
    return response.data if response.data else []

# ============================================
# MEVSİMSEL ROTALAR
# ============================================

def get_seasonal_routes(season: str = None) -> List[Dict]:
    if season:
        response = supabase.table("seasonal_routes").select("*").eq("season", season).execute()
    else:
        response = supabase.table("seasonal_routes").select("*").execute()
    return response.data if response.data else []

# ============================================
# BÜTÇE ROTALARI
# ============================================

def get_budget_routes(budget: str = None) -> List[Dict]:
    if budget:
        response = supabase.table("budget_routes").select("*").eq("budget", budget).execute()
    else:
        response = supabase.table("budget_routes").select("*").execute()
    return response.data if response.data else []

# ============================================
# MOOD ROTALARI
# ============================================

def get_mood_routes(mood: str = None) -> List[Dict]:
    if mood:
        response = supabase.table("mood_routes").select("*").eq("mood", mood).execute()
    else:
        response = supabase.table("mood_routes").select("*").execute()
    return response.data if response.data else []

# ============================================
# VERİ DOLDURMA (TÜM VERİLER)
# ============================================

def init_supabase_data():
    # Şehir var mı kontrol et
    existing = supabase.table("cities").select("count", count="exact").execute()
    if existing.count and existing.count > 0:
        print("✅ Veritabanında zaten veri var. Yeni veri eklenmedi.")
        return
    
    print("📦 30 şehir ve rotalar Supabase'e yükleniyor...")
    
    # ========== 30 ŞEHİR ==========
    cities = [
        ("İstanbul", "europe"), ("Antalya", "europe"), ("Şanlıurfa", "europe"),
        ("Paris", "europe"), ("Roma", "europe"), ("Londra", "europe"),
        ("Barselona", "europe"), ("Amsterdam", "europe"), ("Prag", "europe"),
        ("Viyana", "europe"), ("Budapeşte", "europe"), ("Atina", "europe"),
        ("Berlin", "europe"), ("Madrid", "europe"), ("Lizbon", "europe"),
        ("Dublin", "europe"), ("Kopenhag", "europe"), ("Stockholm", "europe"),
        ("Oslo", "europe"), ("Helsinki", "europe"),
        ("Tokyo", "asia"), ("Seul", "asia"), ("Bangkok", "asia"),
        ("Singapur", "asia"), ("Dubai", "asia"),
        ("Kahire", "africa"), ("Capetown", "africa"), ("Marakeş", "africa"),
        ("Nairobi", "africa"), ("Fas", "africa")
    ]
    city_ids = {}
    for city, continent in cities:
        result = supabase.table("cities").insert({"name": city, "continent": continent}).execute()
        if result.data:
            city_ids[city] = result.data[0]["id"]
            print(f"✅ {city} eklendi")
    
    # ========== 1. İSTANBUL MEKANLARI (10) ==========
    istanbul_attractions = [
        ("Ayasofya", "Bizans ve Osmanlı izlerini taşıyan eşsiz yapı. Mozaikleri ve devasa kubbesiyle büyülüyor.", "attraction", 2, "spring", 0),
        ("Sultanahmet Camii", "Mavi çinileriyle ünlü tarihi cami. Osmanlı mimarisinin en güzel örneklerinden.", "attraction", 1, "spring", 0),
        ("Topkapı Sarayı", "Osmanlı padişahlarının yaşadığı saray. Hazine dairesi ve kutsal emanetler.", "attraction", 2, "spring", 0),
        ("Yerebatan Sarnıcı", "İstanbul'un gizli hazinesi! Yeraltı sarnıcı, Medusa başlarıyla ünlü.", "attraction", 2, "summer", 1),
        ("Galata Kulesi", "Şehrin sembol yapılarından. Tepeden İstanbul manzarası muhteşem.", "attraction", 2, "summer", 0),
        ("Boğaz Turu", "İstanbul Boğazı'nda vapur yolculuğu. İki kıta arasında unutulmaz manzara.", "attraction", 2, "summer", 0),
        ("Dolmabahçe Sarayı", "Osmanlı'nın son dönem sarayı. Muhteşem avizeleri ve mimarisiyle ünlü.", "attraction", 2, "spring", 0),
        ("Pierre Loti Tepesi", "Haliç manzaralı tepe. Romantik kahve molası için ideal.", "attraction", 1, "spring", 1),
        ("Balat", "Renkli evleri ve tarihi dokusuyla İstanbul'un en fotogenik mahallesi.", "attraction", 1, "spring", 0),
        ("Çamlıca Tepesi", "İstanbul'un en yüksek noktası. Şehrin panoramik manzarası.", "attraction", 1, "summer", 0),
    ]
    for title, desc, typ, price, season, gem in istanbul_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["İstanbul"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (İstanbul)")
    
    # ========== 2. ANTALYA MEKANLARI (10) ==========
    antalya_attractions = [
        ("Kaleiçi", "Tarihi marina ve dar Arnavut kaldırımlı sokaklar. Antalya'nın kalbi.", "attraction", 2, "summer", 0),
        ("Düden Şelalesi", "Şehrin göbeğinde muhteşem şelale. Serinlemek için ideal.", "attraction", 1, "summer", 0),
        ("Konyaaltı Plajı", "Antalya'nın en ünlü plajı. Deniz, kum ve güneş.", "attraction", 2, "summer", 0),
        ("Antalya Müzesi", "Dünyanın en iyi arkeoloji müzelerinden. Heykel koleksiyonu ünlü.", "attraction", 2, "spring", 0),
        ("Hadrian Kapısı", "Roma döneminden kalma zafer takı. Antalya'nın simgesi.", "attraction", 1, "spring", 0),
        ("Perge Antik Kenti", "Antik Roma şehri. Stadionu ve tiyatrosu görülmeye değer.", "attraction", 2, "spring", 0),
        ("Aspendos Tiyatrosu", "Dünyanın en iyi korunmuş antik tiyatrolarından. Akustiği muhteşem.", "attraction", 2, "spring", 1),
        ("Side Antik Kenti", "Apollo Tapınağı ile ünlü. Gün batımı muhteşem.", "attraction", 2, "summer", 0),
        ("Olympos Teleferik", "Tahtalı Dağı'na çıkan teleferik. Muhteşem manzara.", "attraction", 3, "summer", 0),
        ("Alanya Kalesi", "Selçuklu döneminden kalma kale. Manzarası harika.", "attraction", 2, "spring", 0),
    ]
    for title, desc, typ, price, season, gem in antalya_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Antalya"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Antalya)")
    
    # ========== 3. ŞANLIURFA MEKANLARI (10) ==========
    urfa_attractions = [
        ("Balıklıgöl", "Hz. İbrahim'in ateşe atıldığı rivayet edilen kutsal yer. Balıklarıyla ünlü.", "attraction", 1, "spring", 0),
        ("Göbeklitepe", "Dünyanın en eski tapınağı. 12.000 yıllık tarih. UNESCO Dünya Mirası.", "attraction", 2, "spring", 1),
        ("Urfa Kalesi", "Şehrin tepesinde tarihi kale. Manzarası muhteşem.", "attraction", 1, "spring", 0),
        ("Halil-ür Rahman Camii", "Balıklıgöl'ün hemen yanında tarihi cami. Huzur verici.", "attraction", 1, "spring", 0),
        ("Şanlıurfa Müzesi", "Göbeklitepe eserlerinin sergilendiği müze. Dünyaca ünlü.", "attraction", 2, "spring", 0),
        ("Harran Evleri", "Kümbet şeklindeki tarihi evler. Harran'ın simgesi.", "attraction", 1, "spring", 1),
        ("Halfeti", "Sualtında kalan evleriyle ünlü. Tekne turu yapmalısınız.", "attraction", 2, "summer", 1),
        ("Rumkale", "Halfeti yakınlarında tarihi kale. Sadece tekneyle ulaşılır.", "attraction", 2, "spring", 1),
        ("Atatürk Barajı", "Türkiye'nin en büyük barajlarından. Manzarası etkileyici.", "attraction", 1, "summer", 0),
        ("Urfa Çarşısı", "Tarihi çarşı. Yöresel ürünler ve baharatlar.", "attraction", 1, "summer", 0),
    ]
    for title, desc, typ, price, season, gem in urfa_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Şanlıurfa"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Şanlıurfa)")
    
    # ========== 4. PARİS MEKANLARI (10) ==========
    paris_attractions = [
        ("Eyfel Kulesi", "Paris'in ikonik sembolü. 300 metre yüksekliğinde demir kule.", "attraction", 3, "spring", 0),
        ("Louvre Müzesi", "Dünyanın en büyük sanat müzesi. Mona Lisa tablosu burada.", "attraction", 3, "fall", 0),
        ("Notre Dame Katedrali", "Gotik mimarinin başyapıtı. Victor Hugo'nun romanıyla ünlü.", "attraction", 1, "spring", 0),
        ("Montmartre", "Sanatçılar semti. Sacré-Cœur Bazilikası ve dar Arnavut kaldırımlı sokaklar.", "attraction", 2, "summer", 0),
        ("Sainte-Chapelle", "Gotik mimarinin başyapıtı. Muhteşem vitraylarıyla ünlü.", "attraction", 2, "spring", 1),
        ("Arc de Triomphe", "Napolyon'un zafer anıtı. Şanzelize Caddesi'nin sonunda.", "attraction", 2, "spring", 0),
        ("Şanzelize Caddesi", "Dünyanın en ünlü caddelerinden. Lüks mağazalar ve kafeler.", "attraction", 3, "summer", 0),
        ("Seine Nehri Turu", "Tekneyle Seine Nehri'nde yolculuk. Paris'in en güzel manzaraları.", "attraction", 2, "summer", 0),
        ("Versailles Sarayı", "Güneş Kral Louis XIV'in görkemli sarayı.", "attraction", 3, "spring", 0),
        ("Orsay Müzesi", "Eski tren istasyonunda kurulu müze. İzlenimci eserlerle dolu.", "attraction", 3, "fall", 0),
    ]
    for title, desc, typ, price, season, gem in paris_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Paris"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Paris)")
    
    # ========== 5. ROMA MEKANLARI (10) ==========
    roma_attractions = [
        ("Kolezyum", "Antik Roma'nın dev amfitiyatrosu. Gladyatör dövüşlerine ev sahipliği yapmış.", "attraction", 2, "spring", 0),
        ("Trevi Çeşmesi", "Barok mimarisinin başyapıtı. Para atma geleneğiyle ünlü.", "attraction", 1, "summer", 0),
        ("Pantheon", "Antik Roma'nın en iyi korunmuş yapısı. Devasa beton kubbesi mimarlık harikası.", "attraction", 2, "spring", 0),
        ("Vatikan", "Dünyanın en küçük devleti. Aziz Petrus Bazilikası ve Sistine Şapeli.", "attraction", 2, "spring", 0),
        ("Sistine Şapeli", "Michelangelo'nun meşhur tavan freskleri.", "attraction", 3, "fall", 0),
        ("Piazza Navona", "Barok mimarinin en güzel örneklerinden. Bernini'nin çeşmeleriyle ünlü.", "attraction", 2, "spring", 0),
        ("İspanyol Merdivenleri", "Roma'nın en popüler buluşma noktası. 135 basamaklı merdiven.", "attraction", 1, "summer", 0),
        ("Roma Forumu", "Antik Roma'nın kalbi. Yıkıntılar arasında tarih yolculuğu.", "attraction", 2, "spring", 0),
        ("Castel Sant'Angelo", "Melek Kalesi. Roma manzarası muhteşem.", "attraction", 2, "spring", 1),
        ("Trastevere", "Roma'nın en otantik mahallesi. Dar Arnavut kaldırımlı sokaklar.", "attraction", 2, "summer", 0),
    ]
    for title, desc, typ, price, season, gem in roma_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Roma"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Roma)")
    
    # ========== 6. LONDRA MEKANLARI (10) ==========
    londra_attractions = [
        ("Big Ben", "Londra'nın sembolü saat kulesi. Westminster Sarayı'nın parçası.", "attraction", 1, "spring", 0),
        ("British Museum", "Dünyanın en kapsamlı müzelerinden. Rosetta Taşı ve Mısır koleksiyonu.", "attraction", 1, "fall", 0),
        ("London Eye", "Thames Nehri kıyısındaki dev dönme dolap. Londra manzarası muhteşem.", "attraction", 3, "summer", 0),
        ("Tower Bridge", "Londra'nın ikonik açılır köprüsü. Cam zeminden yürüyebilirsiniz.", "attraction", 2, "spring", 0),
        ("Buckingham Sarayı", "Kraliyet ailesinin resmi ikametgahı. Nöbet değişimi ünlü.", "attraction", 2, "summer", 0),
        ("Hyde Park", "Londra'nın en büyük parkı. Yürüyüş, bisiklet ve tekne turu.", "attraction", 1, "summer", 0),
        ("Tower of London", "Tarihi hapishane ve hazine dairesi. Kargalarıyla ünlü.", "attraction", 2, "spring", 0),
        ("Westminster Abbey", "Kraliyet düğünlerinin ve taç giyme törenlerinin yapıldığı kilise.", "attraction", 2, "spring", 0),
        ("Covent Garden", "Sokak sanatçıları, butik dükkanlar ve kafelerle dolu pazar.", "attraction", 2, "summer", 0),
        ("St. Paul Katedrali", "Londra'nın ikonik kubbeli katedrali. Kubbe turu muhteşem manzara.", "attraction", 2, "spring", 0),
    ]
    for title, desc, typ, price, season, gem in londra_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Londra"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Londra)")
    
    # ========== 7. BARSELONA MEKANLARI (10) ==========
    barselona_attractions = [
        ("Sagrada Familia", "Antoni Gaudí'nin başyapıtı. Hâlâ inşaatı devam eden eşsiz bazilika.", "attraction", 3, "spring", 0),
        ("Park Güell", "Gaudí'nin renkli mozaiklerle süslediği park. Barselona'nın simgesi.", "attraction", 2, "summer", 0),
        ("Las Ramblas", "Barselona'nın en ünlü caddesi. Sokak sanatçıları ve kafeler.", "attraction", 2, "summer", 0),
        ("Gotik Mahalle", "Dar Arnavut kaldırımlı sokaklar ve tarihi binalar.", "attraction", 2, "spring", 0),
        ("Casa Batlló", "Gaudí'nin kemikleri andıran cephesiyle ünlü binası.", "attraction", 3, "spring", 0),
        ("Camp Nou", "FC Barcelona'nın stadı. Müze ve stadyum turu.", "attraction", 3, "spring", 0),
        ("Montjuïc", "Teleferikle çıkılan tepe. Kalesi ve manzarası ünlü.", "attraction", 2, "summer", 0),
        ("Barceloneta Plajı", "Şehrin en ünlü plajı. Deniz ve kum keyfi.", "attraction", 2, "summer", 0),
        ("Palau de la Música", "Modernista mimarisinin başyapıtı. Konser salonu.", "attraction", 2, "spring", 1),
        ("Casa Milà", "La Pedrera olarak bilinen Gaudí eseri. Dalgalı cephesiyle ünlü.", "attraction", 3, "spring", 0),
    ]
    for title, desc, typ, price, season, gem in barselona_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Barselona"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Barselona)")
    
    # ========== 8. AMSTERDAM MEKANLARI (10) ==========
    amsterdam_attractions = [
        ("Van Gogh Müzesi", "Dünyanın en büyük Van Gogh koleksiyonu. Ressamın hayatına yolculuk.", "attraction", 3, "spring", 0),
        ("Anne Frank Evi", "Anne Frank'ın saklandığı ev. Duygusal bir müze.", "attraction", 2, "spring", 0),
        ("Rijksmuseum", "Hollanda'nın ulusal müzesi. Rembrandt ve Vermeer eserleri.", "attraction", 2, "fall", 0),
        ("Kanal Turu", "Amsterdam'ın kanallarında tekne turu. Şehri sudan keşfedin.", "attraction", 2, "summer", 0),
        ("Dam Meydanı", "Şehrin merkezi meydanı. Kraliyet Sarayı burada.", "attraction", 1, "spring", 0),
        ("Keukenhof", "Lale bahçeleri. Dünyanın en güzel bahçelerinden.", "attraction", 2, "spring", 1),
        ("Vondelpark", "Amsterdam'ın en büyük parkı. Bisiklet ve yürüyüş için ideal.", "attraction", 1, "summer", 0),
        ("Jordaan", "Sanat galerileri, butikler ve kafelerle dolu semt.", "attraction", 2, "spring", 0),
        ("Heineken Deneyimi", "Bira fabrikası turu. Heineken'in tarihini öğrenin.", "attraction", 3, "summer", 0),
        ("Zaanse Schans", "Yel değirmenleri ve geleneksel evler. Amsterdam yakınlarında.", "attraction", 2, "spring", 1),
    ]
    for title, desc, typ, price, season, gem in amsterdam_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Amsterdam"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Amsterdam)")
    
  
    # ========== 9. PRAG MEKANLARI (10) ==========
    prag_attractions = [
        ("Karl Köprüsü", "Prag'ın sembolü. Heykellerle süslenmiş tarihi köprü.", "attraction", 1, "spring", 0),
        ("Prag Kalesi", "Dünyanın en büyük antik kalesi. Aziz Vitus Katedrali burada.", "attraction", 2, "spring", 0),
        ("Aziz Vitus Katedrali", "Gotik mimarinin başyapıtı. Kuleye çıkıp manzarayı izleyin.", "attraction", 2, "spring", 0),
        ("Eski Şehir Meydanı", "Prag'ın kalbi. Astronomik Saat ve Tyn Kilisesi.", "attraction", 2, "summer", 0),
        ("Astronomik Saat", "Orta Çağ'dan kalma mekanik saat. Her saat başı gösteri.", "attraction", 1, "spring", 0),
        ("Altın Sokak", "Kalenin içinde renkli evler. Franz Kafka da yaşamış.", "attraction", 2, "spring", 0),
        ("Petřín Tepesi", "Teleferikle çıkılan tepe. Eyfel benzeri kule.", "attraction", 2, "summer", 0),
        ("John Lennon Duvarı", "Barış ve sevgi mesajlarıyla dolu renkli duvar.", "attraction", 1, "spring", 1),
        ("Dans Eden Bina", "Modern mimari. Frank Gehry'nin eseri.", "attraction", 2, "spring", 1),
        ("Vyšehrad Kalesi", "Daha sakin bir kale. Manzarası güzel.", "attraction", 1, "spring", 0),
    ]
    for title, desc, typ, price, season, gem in prag_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Prag"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Prag)")
    
    # ========== 10. VİYANA MEKANLARI (10) ==========
    viyana_attractions = [
        ("Schönbrunn Sarayı", "Habsburgların yazlık sarayı. Bahçeleri muhteşem.", "attraction", 2, "spring", 0),
        ("Belvedere", "Saray ve müze. Klimt'in 'Öpücük' tablosu burada.", "attraction", 2, "spring", 0),
        ("Stephansdom", "Viyana'nın sembolü katedral. Çatısındaki renkli kiremitler ünlü.", "attraction", 2, "spring", 0),
        ("Hofburg Sarayı", "Kışlık saray. Sisi Müzesi ve İspanyol Binicilik Okulu.", "attraction", 2, "spring", 0),
        ("Viyana Devlet Operası", "Dünyanın en ünlü opera binalarından.", "attraction", 3, "fall", 0),
        ("Prateluna Parkı", "Dev dönme dolabıyla ünlü eğlence parkı.", "attraction", 2, "summer", 0),
        ("Naschmarkt", "Açık hava pazarı. Dünya mutfaklarından lezzetler.", "attraction", 2, "summer", 0),
        ("Kunsthistorisches Müzesi", "Sanat tarihi müzesi. Bruegel koleksiyonu ünlü.", "attraction", 2, "fall", 0),
        ("Hundertwasserhaus", "Renkli ve eğri çizgili apartman. Viyana'nın en çok fotoğraflanan binası.", "attraction", 1, "spring", 1),
        ("Donau Kulesi", "Danube Nehri manzaralı kule. Döner restoran.", "attraction", 2, "summer", 0),
    ]
    for title, desc, typ, price, season, gem in viyana_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Viyana"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Viyana)")
    
    # ========== 11. BUDAPEŞTE MEKANLARI (10) ==========
    budapest_attractions = [
        ("Parlamento Binası", "Tuna Nehri kıyısında muhteşem bina. Gece ışıklandırması harika.", "attraction", 2, "spring", 0),
        ("Balıkçı Tabyası", "Budapeşte'nin simgesi. Manzarası muhteşem.", "attraction", 2, "spring", 0),
        ("Zincirli Köprü", "Tuna üzerindeki ilk kalıcı köprü.", "attraction", 1, "summer", 0),
        ("Matthias Kilisesi", "Gotik mimari. Renkli çatısı ünlü.", "attraction", 2, "spring", 0),
        ("Buda Kalesi", "Tepenin üstünde tarihi kale.", "attraction", 2, "spring", 0),
        ("Széchenyi Hamamı", "Termal sularıyla ünlü hamam.", "attraction", 3, "winter", 1),
        ("Aziz Stephen Bazilikası", "Budapeşte'nin en büyük kilisesi.", "attraction", 2, "spring", 0),
        ("Kahramanlar Meydanı", "Macaristan'ın büyük liderlerinin heykelleri.", "attraction", 1, "summer", 0),
        ("Tuna Nehri Turu", "Tekneyle Budapeşte'yi keşfedin.", "attraction", 2, "summer", 0),
        ("Gellert Tepesi", "Şehir manzarası için en iyi nokta.", "attraction", 1, "summer", 0),
    ]
    for title, desc, typ, price, season, gem in budapest_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Budapeşte"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Budapeşte)")
    
    # ========== 12. ATİNA MEKANLARI (10) ==========
    atina_attractions = [
        ("Akropolis", "Atina'nın simgesi. Parthenon burada.", "attraction", 2, "spring", 0),
        ("Parthenon", "Antik Yunan mimarisinin başyapıtı.", "attraction", 2, "spring", 0),
        ("Akropolis Müzesi", "Akropolis'te bulunan eserler.", "attraction", 2, "fall", 0),
        ("Zeus Tapınağı", "Devasa sütunlarıyla ünlü.", "attraction", 2, "spring", 0),
        ("Plaka", "Tarihi semt. Dar Arnavut kaldırımlı sokaklar.", "attraction", 2, "summer", 0),
        ("Likavitos Tepesi", "Atina'nın en yüksek noktası. Manzara muhteşem.", "attraction", 1, "summer", 0),
        ("Ulusal Arkeoloji Müzesi", "Yunanistan'ın en önemli müzesi.", "attraction", 2, "fall", 0),
        ("Monastiraki", "Bit pazarı ve antikacılar.", "attraction", 1, "summer", 0),
        ("Panathenaic Stadı", "İlk modern Olimpiyatların yapıldığı stadyum.", "attraction", 2, "spring", 0),
        ("Syntagma Meydanı", "Parlamento binası ve nöbet değişimi.", "attraction", 1, "summer", 0),
    ]
    for title, desc, typ, price, season, gem in atina_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Atina"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Atina)")
    
    # ========== 13. BERLİN MEKANLARI (10) ==========
    berlin_attractions = [
        ("Berlin Duvarı", "Soğuk Savaş'ın sembolü. East Side Gallery'de sanat eserleri.", "attraction", 1, "spring", 0),
        ("Brandenburg Kapısı", "Berlin'in simgesi. Barış ve birliğin sembolü.", "attraction", 1, "spring", 0),
        ("Reichstag", "Alman Parlamentosu. Cam kubbesiyle ünlü.", "attraction", 1, "spring", 0),
        ("Museum Adası", "5 müze. Pergamon Müzesi en ünlüsü.", "attraction", 2, "fall", 0),
        ("Checkpoint Charlie", "Soğuk Savaş'ta geçiş noktası.", "attraction", 1, "spring", 0),
        ("Tiergarten", "Berlin'in en büyük parkı.", "attraction", 1, "summer", 0),
        ("Berlin Katedrali", "İmparatorluk döneminden kalma ihtişamlı kilise.", "attraction", 2, "spring", 0),
        ("Holocaust Anıtı", "Yahudi soykırımı anıtı.", "attraction", 1, "spring", 0),
        ("Potsdam Meydanı", "Modern mimarinin merkezi.", "attraction", 2, "summer", 0),
        ("Berlin Hayvanat Bahçesi", "Dünyanın en çok tür barındıran hayvanat bahçesi.", "attraction", 2, "summer", 0),
    ]
    for title, desc, typ, price, season, gem in berlin_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Berlin"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Berlin)")
    
    # ========== 14. MADRİD MEKANLARI (10) ==========
    madrid_attractions = [
        ("Prado Müzesi", "Dünyanın en iyi sanat müzelerinden. Goya, Velázquez, El Greco.", "attraction", 2, "fall", 0),
        ("Kraliyet Sarayı", "Avrupa'nın en büyük kraliyet sarayı.", "attraction", 2, "spring", 0),
        ("Retiro Parkı", "Madrid'in en büyük parkı. Kristal Saray burada.", "attraction", 1, "summer", 0),
        ("Plaza Mayor", "Madrid'in ana meydanı.", "attraction", 1, "summer", 0),
        ("Santiago Bernabéu", "Real Madrid'in stadı. Müze ve stadyum turu.", "attraction", 3, "spring", 0),
        ("Puerta del Sol", "Madrid'in kalbi.", "attraction", 1, "summer", 0),
        ("Reina Sofía Müzesi", "Modern sanat müzesi. Picasso'nun 'Guernica'sı burada.", "attraction", 2, "fall", 0),
        ("Gran Vía", "Madrid'in ana caddesi.", "attraction", 2, "summer", 0),
        ("Templo de Debod", "Mısır'dan hediye edilen tapınak.", "attraction", 1, "spring", 0),
        ("Mercado de San Miguel", "Kapalı pazar.", "attraction", 2, "summer", 0),
    ]
    for title, desc, typ, price, season, gem in madrid_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Madrid"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Madrid)")
    
    # ========== 15. LİZBON MEKANLARI (10) ==========
    lisbon_attractions = [
        ("Belém Kulesi", "Lizbon'un simgesi.", "attraction", 2, "spring", 0),
        ("Jerónimos Manastırı", "Manuelin mimarisinin başyapıtı.", "attraction", 2, "spring", 0),
        ("São Jorge Kalesi", "Tepenin üstünde tarihi kale.", "attraction", 2, "spring", 0),
        ("Alfama", "Lizbon'un en eski mahallesi.", "attraction", 2, "summer", 0),
        ("Elevador de Santa Justa", "Demir asansör.", "attraction", 2, "summer", 0),
        ("Praça do Comércio", "Tagus Nehri kıyısında büyük meydan.", "attraction", 1, "summer", 0),
        ("Oceanário de Lisboa", "Dünyanın en büyük akvaryumlarından.", "attraction", 3, "fall", 0),
        ("LX Factory", "Eski fabrika alanında yaratıcı merkez.", "attraction", 2, "spring", 1),
        ("Sintra", "Lizbon yakınlarında peri masalı kasaba.", "attraction", 2, "spring", 0),
        ("Cascais", "Sahil kasabası.", "attraction", 2, "summer", 0),
    ]
    for title, desc, typ, price, season, gem in lisbon_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Lizbon"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Lizbon)")
    
    # ========== 16. DUBLİN MEKANLARI (10) ==========
    dublin_attractions = [
        ("Trinity Koleji", "Dublin Üniversitesi. Kütüphanesi ve Book of Kells ünlü.", "attraction", 2, "spring", 0),
        ("Guinness Depo", "Guinness bira fabrikası turu.", "attraction", 3, "summer", 0),
        ("Dublin Kalesi", "13. yüzyıldan kalma kale.", "attraction", 2, "spring", 0),
        ("St. Patrick Katedrali", "İrlanda'nın ulusal katedrali.", "attraction", 2, "spring", 0),
        ("Temple Bar", "Gece hayatının merkezi.", "attraction", 2, "summer", 0),
        ("Phoenix Parkı", "Avrupa'nın en büyük kapalı parkı.", "attraction", 1, "summer", 0),
        ("Kilmainham Hapishanesi", "Tarihi hapishane.", "attraction", 2, "spring", 0),
        ("Grafton Caddesi", "Dublin'in ana alışveriş caddesi.", "attraction", 2, "summer", 0),
        ("Ulusal Müze", "İrlanda arkeolojisi.", "attraction", 2, "fall", 0),
        ("Howth", "Sahil kasabası.", "attraction", 2, "summer", 0),
    ]
    for title, desc, typ, price, season, gem in dublin_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Dublin"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Dublin)")
    
    # ========== 17. KOPENHAG MEKANLARI (10) ==========
    kopenhagen_attractions = [
        ("Küçük Deniz Kızı", "Andersen'in masalının sembolü.", "attraction", 1, "spring", 0),
        ("Nyhavn", "Renkli evleriyle ünlü kanal.", "attraction", 2, "summer", 0),
        ("Tivoli Bahçeleri", "Dünyanın en eski eğlence parklarından.", "attraction", 3, "summer", 0),
        ("Amalienborg Sarayı", "Kraliyet ailesinin kışlık sarayı.", "attraction", 2, "spring", 0),
        ("Rosenborg Kalesi", "Rönesans tarzı kale.", "attraction", 2, "spring", 0),
        ("Christiansborg", "Parlamento ve kraliyet resepsiyonları.", "attraction", 2, "spring", 0),
        ("Strøget", "Avrupa'nın en uzun yaya caddesi.", "attraction", 2, "summer", 0),
        ("Christiania", "Özerk bölge.", "attraction", 2, "summer", 0),
        ("Kopenhag Hayvanat Bahçesi", "Avrupa'nın en eski hayvanat bahçelerinden.", "attraction", 2, "summer", 0),
        ("Kopenhag Havalimanı", "İskandinavya'nın en büyük havalimanı.", "transport", 2, "all", 0),
    ]
    for title, desc, typ, price, season, gem in kopenhagen_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Kopenhag"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Kopenhag)")
    
    # ========== 18. STOCKHOLM MEKANLARI (10) ==========
    stockholm_attractions = [
        ("Gamla Stan", "Eski şehir.", "attraction", 2, "summer", 0),
        ("Vasa Müzesi", "17. yüzyıldan kalma savaş gemisi.", "attraction", 2, "fall", 0),
        ("Stockholm Sarayı", "Kraliyet sarayı.", "attraction", 2, "spring", 0),
        ("Skansen", "Açık hava müzesi.", "attraction", 2, "summer", 0),
        ("Djurgården", "Yeşil alan.", "attraction", 1, "summer", 0),
        ("ABBA Müzesi", "Ünlü müzik grubu ABBA'nın müzesi.", "attraction", 3, "spring", 0),
        ("Nobel Müzesi", "Nobel ödülü hakkında.", "attraction", 2, "fall", 0),
        ("Fotografiska", "Çağdaş fotoğraf müzesi.", "attraction", 2, "spring", 0),
        ("Stockholm Metrosu", "Dünyanın en uzun sanat galerisi.", "transport", 1, "all", 0),
        ("Stockholm Havalimanı", "İsveç'in ana havalimanı.", "transport", 2, "all", 0),
    ]
    for title, desc, typ, price, season, gem in stockholm_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Stockholm"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Stockholm)")
    
    # ========== 19. OSLO MEKANLARI (10) ==========
    oslo_attractions = [
        ("Viking Gemi Müzesi", "11. yüzyıldan kalma viking gemileri.", "attraction", 2, "fall", 0),
        ("Oslo Opera Binası", "Modern mimari.", "attraction", 2, "summer", 0),
        ("Vigeland Parkı", "Gustav Vigeland'ın heykelleri.", "attraction", 1, "summer", 0),
        ("Akershus Kalesi", "13. yüzyıldan kalma kale.", "attraction", 2, "spring", 0),
        ("Karl Johans Caddesi", "Oslo'nun ana caddesi.", "attraction", 2, "summer", 0),
        ("Holmenkollen", "Kayakla atlama rampası.", "attraction", 2, "winter", 0),
        ("Munch Müzesi", "Edvard Munch'ın 'Çığlık' tablosu.", "attraction", 2, "fall", 0),
        ("Fram Müzesi", "Kutup keşif gemisi.", "attraction", 2, "spring", 0),
        ("Kon-Tiki Müzesi", "Thor Heyerdahl'ın Kon-Tiki salı.", "attraction", 2, "spring", 0),
        ("Oslo Havalimanı", "Norveç'in ana havalimanı.", "transport", 2, "all", 0),
    ]
    for title, desc, typ, price, season, gem in oslo_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Oslo"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Oslo)")
    
    # ========== 20. HELSİNKİ MEKANLARI (10) ==========
    helsinki_attractions = [
        ("Helsinki Katedrali", "Beyaz katedral.", "attraction", 1, "spring", 0),
        ("Suomenlinna", "Deniz kalesi.", "attraction", 2, "summer", 0),
        ("Temppeliaukio Kilisesi", "Kayaya oyulmuş kilise.", "attraction", 2, "spring", 0),
        ("Market Meydanı", "Açık hava pazarı.", "attraction", 1, "summer", 0),
        ("Sibelius Anıtı", "Bestecinin anıtı.", "attraction", 1, "spring", 0),
        ("Helsinki Sanat Müzesi", "Fin sanatı.", "attraction", 2, "fall", 0),
        ("Esplanadi Parkı", "Şehir merkezinde park.", "attraction", 1, "summer", 0),
        ("Linnanmäki", "Eğlence parkı.", "attraction", 2, "summer", 0),
        ("Helsinki Hayvanat Bahçesi", "Korkeasaari adasında.", "attraction", 2, "summer", 0),
        ("Helsinki Havalimanı", "Finlandiya'nın ana havalimanı.", "transport", 2, "all", 0),
    ]
    for title, desc, typ, price, season, gem in helsinki_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Helsinki"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Helsinki)")
    
    # ========== 21. TOKYO MEKANLARI (10) ==========
    tokyo_attractions = [
        ("Tokyo Kulesi", "Eyfel benzeri kule.", "attraction", 2, "spring", 0),
        ("Sensoji Tapınağı", "Tokyo'nun en eski tapınağı.", "attraction", 1, "spring", 0),
        ("Shibuya Geçidi", "Dünyanın en yoğun yaya geçidi.", "attraction", 1, "summer", 0),
        ("Imperial Sarayı", "Japon imparatorunun evi.", "attraction", 2, "spring", 0),
        ("Akihabara", "Elektronik ve anime bölgesi.", "attraction", 2, "summer", 0),
        ("Shinjuku Gyoen", "Japon bahçesi.", "attraction", 2, "spring", 0),
        ("Roppongi", "Gece hayatı ve sanat müzeleri.", "attraction", 3, "summer", 0),
        ("Odaiba", "Yapay ada.", "attraction", 2, "summer", 0),
        ("Tokyo Disney", "Disneyland ve DisneySea.", "attraction", 3, "spring", 0),
        ("Tokyo Havalimanı", "Japonya'nın ana havalimanı.", "transport", 2, "all", 0),
    ]
    for title, desc, typ, price, season, gem in tokyo_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Tokyo"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Tokyo)")
    
    # ========== 22. SEUL MEKANLARI (10) ==========
    seoul_attractions = [
        ("Gyeongbokgung Sarayı", "Joseon hanedanının ana sarayı.", "attraction", 2, "spring", 0),
        ("N Seul Kulesi", "Seul manzarası.", "attraction", 2, "summer", 0),
        ("Bukchon Köyü", "Geleneksel Kore evleri.", "attraction", 2, "spring", 0),
        ("Myeongdong", "Alışveriş caddesi.", "attraction", 2, "summer", 0),
        ("Hongdae", "Gençlik bölgesi.", "attraction", 2, "summer", 0),
        ("Insadong", "Geleneksel Kore kültürü.", "attraction", 2, "spring", 0),
        ("Dongdaemun Tasarım Plaza", "Modern mimari.", "attraction", 2, "fall", 0),
        ("Lotte World", "Kapalı eğlence parkı.", "attraction", 3, "summer", 0),
        ("Seul Metrosu", "Dünyanın en iyi metro sistemlerinden.", "transport", 1, "all", 0),
        ("Seul Havalimanı", "Incheon Uluslararası Havalimanı.", "transport", 2, "all", 0),
    ]
    for title, desc, typ, price, season, gem in seoul_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Seul"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Seul)")
    
    # ========== 23. BANGKOK MEKANLARI (10) ==========
    bangkok_attractions = [
        ("Grand Saray", "Kraliyet sarayı.", "attraction", 2, "spring", 0),
        ("Wat Arun", "Şafak Tapınağı.", "attraction", 2, "spring", 0),
        ("Wat Pho", "Yatan Buda tapınağı.", "attraction", 2, "spring", 0),
        ("Chatuchak Pazarı", "Dünyanın en büyük pazarı.", "attraction", 2, "summer", 0),
        ("Khao San Yolu", "Sırt çantalı gezginlerin merkezi.", "attraction", 2, "summer", 0),
        ("Chao Phraya Turu", "Nehir teknesiyle tapınakları keşfedin.", "attraction", 2, "summer", 0),
        ("Siam Bölgesi", "Alışveriş merkezleri.", "attraction", 3, "summer", 0),
        ("Lumphini Parkı", "Şehir merkezinde park.", "attraction", 1, "summer", 0),
        ("Asiatique", "Nehir kıyısında alışveriş.", "attraction", 2, "summer", 0),
        ("Bangkok Havalimanı", "Tayland'ın ana havalimanı.", "transport", 2, "all", 0),
    ]
    for title, desc, typ, price, season, gem in bangkok_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Bangkok"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Bangkok)")
    
    # ========== 24. SİNGAPUR MEKANLARI (10) ==========
    singapore_attractions = [
        ("Marina Bay Sands", "SkyPark ve sonsuzluk havuzu.", "attraction", 3, "summer", 0),
        ("Gardens by the Bay", "Süper ağaçlar.", "attraction", 2, "spring", 0),
        ("Sentosa Adası", "Eğlence parkları.", "attraction", 3, "summer", 0),
        ("Merlion", "Aslan balığı heykeli.", "attraction", 1, "spring", 0),
        ("Chinatown", "Çin mahallesi.", "attraction", 2, "summer", 0),
        ("Little India", "Hindistan mahallesi.", "attraction", 2, "summer", 0),
        ("Orchard Yolu", "Alışveriş caddesi.", "attraction", 3, "summer", 0),
        ("Singapore Hayvanat Bahçesi", "Dünyanın en iyi hayvanat bahçelerinden.", "attraction", 2, "spring", 0),
        ("Singapore Botanik", "UNESCO Dünya Mirası.", "attraction", 1, "spring", 0),
        ("Singapore Havalimanı", "Changi Havalimanı.", "transport", 2, "all", 0),
    ]
    for title, desc, typ, price, season, gem in singapore_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Singapur"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Singapur)")
    
    # ========== 25. DUBAİ MEKANLARI (10) ==========
    dubai_attractions = [
        ("Burj Khalifa", "Dünyanın en yüksek binası.", "attraction", 3, "winter", 0),
        ("Dubai Mall", "Dünyanın en büyük alışveriş merkezi.", "attraction", 3, "winter", 0),
        ("Palm Jumeirah", "Hurma adası.", "attraction", 3, "winter", 0),
        ("Dubai Çeşmeleri", "Işık ve su gösterisi.", "attraction", 2, "winter", 0),
        ("Atlantis", "Lüks otel ve su parkı.", "attraction", 3, "winter", 0),
        ("Dubai Kreek", "Tarihi bölge.", "attraction", 2, "winter", 0),
        ("Al Fahidi", "Tarihi mahalle.", "attraction", 2, "winter", 0),
        ("Dubai Çöl Safari", "Çölde araç safarisi.", "attraction", 3, "winter", 0),
        ("Dubai Frame", "Dev çerçeve.", "attraction", 2, "winter", 0),
        ("Dubai Havalimanı", "Dünyanın en yoğun havalimanlarından.", "transport", 2, "all", 0),
    ]
    for title, desc, typ, price, season, gem in dubai_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Dubai"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Dubai)")
    
    # ========== 26. KAHİRE MEKANLARI (10) ==========
    kahire_attractions = [
        ("Giza Piramitleri", "Dünyanın yedi harikasından.", "attraction", 2, "spring", 0),
        ("Sfenks", "Aslan gövdeli, firavun başlı heykel.", "attraction", 2, "spring", 0),
        ("Mısır Müzesi", "Tutankhamun'un hazineleri.", "attraction", 2, "fall", 0),
        ("Kahire Kalesi", "Selahaddin Eyyubi'nin kalesi.", "attraction", 2, "spring", 0),
        ("Nil Nehri Turu", "Felluka ile Nil'de yolculuk.", "attraction", 2, "summer", 0),
        ("Khan el-Khalili", "Tarihi çarşı.", "attraction", 2, "summer", 0),
        ("El-Muizz Caddesi", "Tarihi İslam Kahire.", "attraction", 2, "spring", 0),
        ("Hanging Church", "Asma Kilise.", "attraction", 1, "spring", 0),
        ("Amr ibn As Camii", "Afrika'nın en eski camisi.", "attraction", 1, "spring", 0),
        ("Kahire Havalimanı", "Mısır'ın ana havalimanı.", "transport", 2, "all", 0),
    ]
    for title, desc, typ, price, season, gem in kahire_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Kahire"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Kahire)")
    
    # ========== 27. CAPETOWN MEKANLARI (10) ==========
    capetown_attractions = [
        ("Table Mountain", "Dünyanın yeni yedi harikasından.", "attraction", 2, "summer", 0),
        ("Robben Island", "Nelson Mandela'nın hapishanesi.", "attraction", 2, "spring", 0),
        ("V&A Waterfront", "Liman bölgesi.", "attraction", 2, "summer", 0),
        ("Cape Point", "İki okyanusun buluştuğu nokta.", "attraction", 2, "summer", 0),
        ("Boulders Plajı", "Penguen kolonisi.", "attraction", 2, "summer", 0),
        ("Kirstenbosch Botanik", "Dünyanın en güzel botanik bahçelerinden.", "attraction", 2, "spring", 0),
        ("Bo-Kaap", "Renkli evleriyle ünlü mahalle.", "attraction", 1, "summer", 0),
        ("Long Street", "Gece hayatı ve restoranlar.", "attraction", 2, "summer", 0),
        ("Two Oceans Akvaryum", "Hint ve Atlas okyanusları canlıları.", "attraction", 2, "fall", 0),
        ("Capetown Havalimanı", "Güney Afrika'nın ana havalimanı.", "transport", 2, "all", 0),
    ]
    for title, desc, typ, price, season, gem in capetown_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Capetown"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Capetown)")
    
    # ========== 28. MARAKEŞ MEKANLARI (10) ==========
    marakesh_attractions = [
        ("Jemaa el-Fna", "Ana meydan.", "attraction", 2, "spring", 0),
        ("Koutoubia Camii", "Marakeş'in en büyük camisi.", "attraction", 1, "spring", 0),
        ("Bahia Sarayı", "19. yüzyıldan kalma saray.", "attraction", 2, "spring", 0),
        ("Majorelle Bahçesi", "Yves Saint Laurent'in mavi bahçesi.", "attraction", 2, "spring", 1),
        ("Saadian Mezarları", "16. yüzyıldan kalma mezarlar.", "attraction", 2, "spring", 0),
        ("Medina", "Tarihi şehir merkezi.", "attraction", 2, "summer", 0),
        ("El Badi Sarayı", "Lüks saray kalıntıları.", "attraction", 2, "spring", 0),
        ("Marakeş Müzesi", "Fas sanatı.", "attraction", 2, "fall", 0),
        ("Menara Bahçeleri", "Zeytin bahçeleri.", "attraction", 1, "summer", 0),
        ("Marakeş Havalimanı", "Fas'ın en yoğun havalimanı.", "transport", 2, "all", 0),
    ]
    for title, desc, typ, price, season, gem in marakesh_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Marakeş"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Marakeş)")
    
    # ========== 29. NAIROBİ MEKANLARI (10) ==========
    nairobi_attractions = [
        ("Nairobi Ulusal Parkı", "Şehir sınırları içinde safari.", "attraction", 2, "summer", 0),
        ("David Sheldrick Vakfı", "Fil yetimhanesi.", "attraction", 2, "spring", 0),
        ("Giraffe Merkezi", "Zürafaları besleyin.", "attraction", 2, "spring", 0),
        ("Nairobi Müzesi", "Kenya tarihi.", "attraction", 2, "fall", 0),
        ("Karen Blixen Müzesi", "'Afrika'nın Çağrısı' yazarının evi.", "attraction", 2, "spring", 0),
        ("Maasai Pazarı", "El sanatları pazarı.", "attraction", 2, "summer", 0),
        ("Uhuru Parkı", "Şehir merkezinde park.", "attraction", 1, "summer", 0),
        ("Nairobi Safari Tepesi", "Yapay tepe.", "attraction", 1, "summer", 0),
        ("Kenyatta Uluslararası", "Konferans Merkezi.", "attraction", 1, "spring", 0),
        ("Nairobi Havalimanı", "Kenya'nın ana havalimanı.", "transport", 2, "all", 0),
    ]
    for title, desc, typ, price, season, gem in nairobi_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Nairobi"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Nairobi)")
    
    # ========== 30. FAS MEKANLARI (10) ==========
    fas_attractions = [
        ("Fes", "Fas'ın kültür başkenti.", "attraction", 2, "spring", 0),
        ("Fes El Bali", "UNESCO listesinde medine.", "attraction", 2, "spring", 0),
        ("El Kabbir Camii", "Fes'in en büyük camisi.", "attraction", 1, "spring", 0),
        ("Moulay Idriss Türbesi", "Fas'ın kurucusunun mezarı.", "attraction", 1, "spring", 0),
        ("Sultan Sarayı", "Kraliyet sarayı.", "attraction", 2, "spring", 0),
        ("Fes Deri Tabakhaneleri", "Geleneksel deri boyama.", "attraction", 2, "summer", 1),
        ("Merinid Mezarları", "Tarihi mezarlar.", "attraction", 2, "spring", 0),
        ("Meknes", "Yakınlarda tarihi şehir.", "attraction", 2, "spring", 0),
        ("Volubilis", "Roma harabeleri.", "attraction", 2, "spring", 0),
        ("Fes Havalimanı", "Fas'ın önemli havalimanı.", "transport", 2, "all", 0),
    ]
    for title, desc, typ, price, season, gem in fas_attractions:
        supabase.table("attractions").insert({
            "title": title, "description": desc, "city_id": city_ids["Fas"],
            "type": typ, "price_level": price, "best_season": season, "is_hidden_gem": gem
        }).execute()
        print(f"  ✅ {title} (Fas)")
    
    # ========== TOPLULUK ROTALARI (20 adet) ==========
    community_routes = [
        ("İstanbul'un Gizli Köşeleri", "İstanbul", 2, 342, '["Yerebatan Sarnıcı", "Pierre Loti", "Balat"]', '[]'),
        ("Paris'te Romantik Hafta Sonu", "Paris", 3, 289, '["Montmartre", "Eyfel Kulesi", "Seine Turu"]', '[]'),
        ("Roma Tarih Turu", "Roma", 2, 156, '["Kolezyum", "Vatikan", "Trevi Çeşmesi"]', '[]'),
        ("Londra Keşfi", "Londra", 3, 421, '["Big Ben", "British Museum", "London Eye"]', '[]'),
        ("Barselona Sanat Turu", "Barselona", 2, 198, '["Sagrada Familia", "Park Güell", "Las Ramblas"]', '[]'),
        ("Amsterdam Kanal Turu", "Amsterdam", 2, 167, '["Van Gogh Müzesi", "Kanal Turu", "Anne Frank Evi"]', '[]'),
        ("Prag Masal Şehri", "Prag", 2, 234, '["Karl Köprüsü", "Prag Kalesi", "Astronomik Saat"]', '[]'),
        ("Viyana Sanat Turu", "Viyana", 2, 189, '["Schönbrunn Sarayı", "Belvedere", "Opera Binası"]', '[]'),
        ("Budapeşte Hamam Keyfi", "Budapeşte", 2, 176, '["Balıkçı Tabyası", "Parlamento", "Széchenyi Hamamı"]', '[]'),
        ("Atina Antik Tur", "Atina", 2, 145, '["Akropolis", "Parthenon", "Zeus Tapınağı"]', '[]'),
        ("Berlin Tarih Turu", "Berlin", 2, 198, '["Berlin Duvarı", "Brandenburg Kapısı", "Reichstag"]', '[]'),
        ("Lizbon Sahil Rotaları", "Lizbon", 2, 134, '["Belém Kulesi", "Alfama", "São Jorge Kalesi"]', '[]'),
        ("Antalya Sahil Keyfi", "Antalya", 2, 187, '["Kaleiçi", "Konyaaltı", "Düden Şelalesi"]', '[]'),
        ("Tokyo Modern Turu", "Tokyo", 2, 212, '["Akihabara", "Shibuya", "Tokyo Kulesi"]', '[]'),
        ("Bangkok Tapınak Turu", "Bangkok", 2, 156, '["Grand Saray", "Wat Arun", "Wat Pho"]', '[]'),
        ("Dubai Lüks Tatil", "Dubai", 3, 234, '["Burj Khalifa", "Palm Jumeirah", "Dubai Mall"]', '[]'),
        ("Marakeş Kültür Turu", "Marakeş", 2, 145, '["Jemaa el-Fna", "Majorelle", "Bahia Sarayı"]', '[]'),
        ("Şanlıurfa İnanç Turu", "Şanlıurfa", 2, 167, '["Balıklıgöl", "Göbeklitepe", "Urfa Kalesi"]', '[]'),
        ("Seul Kültür Turu", "Seul", 2, 123, '["Gyeongbokgung", "Bukchon", "N Kulesi"]', '[]'),
        ("Kahire Piramit Turu", "Kahire", 2, 198, '["Giza Piramitleri", "Sfenks", "Mısır Müzesi"]', '[]'),
    ]
    for title, city, days, likes, locations, comments in community_routes:
        supabase.table("community_routes").insert({
            "title": title, "city": city, "days": days, "likes": likes,
            "locations": locations, "comments": comments
        }).execute()
        print(f"✅ Topluluk rotası: {title}")
    
    # ========== ÖNE ÇIKAN ROTALAR (15 adet) - is_active OLMADAN ==========
    featured = [
        ("İstanbul", 2, 342), ("Paris", 3, 289), ("Roma", 2, 156),
        ("Londra", 3, 421), ("Barselona", 2, 198), ("Amsterdam", 2, 167),
        ("Prag", 2, 234), ("Viyana", 2, 189), ("Budapeşte", 2, 176),
        ("Atina", 2, 145), ("Berlin", 2, 198), ("Tokyo", 3, 212),
        ("Bangkok", 3, 156), ("Dubai", 2, 234), ("Antalya", 2, 187),
    ]
    for city, days, likes in featured:
        try:
            supabase.table("featured_routes").insert({
                "city_name": city, "days": days, "likes": likes
            }).execute()
            print(f"✅ Öne çıkan: {city}")
        except Exception as e:
            print(f"⚠️ Öne çıkan {city} eklenemedi: {e}")
    
    # ========== MEVSİMSEL ROTALAR (10 adet) ==========
    seasonal = [
        ("İstanbul Lale Festivali", "İstanbul", "spring", 2, "Nisan-Mayıs aylarında İstanbul lalelerle renklenir."),
        ("Paris Yaz Plajları", "Paris", "summer", 3, "Her yaz Seine Nehri kıyısında Paris Plajı kurulur."),
        ("Prag Sonbahar", "Prag", "fall", 3, "Ekim ayında Prag altın rengine bürünür."),
        ("Tokyo Kiraz Çiçekleri", "Tokyo", "spring", 3, "Mart-Nisan aylarında Tokyo'da kiraz çiçekleri açar."),
        ("Amsterdam Lale Bahçeleri", "Amsterdam", "spring", 2, "Keukenhof bahçeleri Mart-Mayıs arası açıktır."),
        ("Barselona Yaz", "Barselona", "summer", 3, "Barceloneta ve Bogatell plajları yazın dopdolu."),
        ("Antalya Yaz", "Antalya", "summer", 5, "Konyaaltı ve Lara plajlarında tatil."),
        ("Berlin Yaz", "Berlin", "summer", 3, "Berlin'de yaz ayları sokak festivalleri."),
        ("Budapeşte Kış", "Budapeşte", "winter", 3, "Kış aylarında Széchenyi Hamamı'nda termal su keyfi."),
        ("Marakeş İlkbahar", "Marakeş", "spring", 3, "Mart-Mayıs arası Marakeş'te hava mükemmel."),
    ]
    for title, city, season, days, desc in seasonal:
        supabase.table("seasonal_routes").insert({
            "title": title, "city": city, "season": season, "days": days, "description": desc
        }).execute()
        print(f"✅ Mevsimsel: {title}")
    
    # ========== BÜTÇE ROTALARI (20 adet) ==========
    budget = [
        ("Ekonomik İstanbul", "İstanbul", "economy", 3, "Topkapı Sarayı'na giriş ücretsiz, Sultanahmet'te ucuz kestane."),
        ("Ekonomik Prag", "Prag", "economy", 3, "Karl Köprüsü ücretsiz, Astronomik Saat ücretsiz."),
        ("Ekonomik Atina", "Atina", "economy", 2, "Akropolis çevresini ücretsiz gezebilirsiniz."),
        ("Ekonomik Lizbon", "Lizbon", "economy", 3, "Alfama sokakları ücretsiz, yerel pazarlarda ucuz alışveriş."),
        ("Ekonomik Budapeşte", "Budapeşte", "economy", 2, "Balıkçı Tabyası manzarası ücretsiz."),
        ("Ekonomik Berlin", "Berlin", "economy", 3, "Berlin Duvarı ücretsiz, Brandenburg Kapısı ücretsiz."),
        ("Ekonomik Bangkok", "Bangkok", "economy", 3, "Sokak yemekleri çok ucuz, tuktuk ile ucuza gezme."),
        ("Ekonomik Marakeş", "Marakeş", "economy", 2, "Jemaa el-Fna meydanı ücretsiz, yerel yemekler ekonomik."),
        ("Orta Viyana", "Viyana", "mid", 4, "Schönbrunn Sarayı, Belvedere, Opera girişleri orta bütçeli."),
        ("Orta Roma", "Roma", "mid", 3, "Kolezyum, Vatikan Müzeleri ve Pantheon girişleri orta bütçeli."),
        ("Orta Barselona", "Barselona", "mid", 3, "Sagrada Familia, Park Güell girişleri orta fiyatlı."),
        ("Orta Amsterdam", "Amsterdam", "mid", 3, "Van Gogh Müzesi, Rijksmuseum ve Anne Frank Evi."),
        ("Orta Tokyo", "Tokyo", "mid", 4, "Tokyo Kulesi, Sensoji Tapınağı, Imperial Sarayı."),
        ("Orta Dubai", "Dubai", "mid", 3, "Dubai Mall, Çöl Safari, Al Fahidi bölgesi."),
        ("Lüks Paris", "Paris", "luxury", 4, "Eyfel Kulesi'nde özel yemek, Louvre'a özel tur."),
        ("Lüks Londra", "Londra", "luxury", 4, "Buckingham Sarayı'nda çay, London Eye kabini kirala."),
        ("Lüks Roma", "Roma", "luxury", 4, "Vatikan'a özel tur, Kolezyum gecesi."),
        ("Lüks Dubai", "Dubai", "luxury", 5, "Burj Khalifa'da özel yemek, Palm Jumeirah'da lüks otel."),
        ("Lüks İstanbul", "İstanbul", "luxury", 3, "Boğaz'da özel yat turu, Çırağan Sarayı'nda konaklama."),
        ("Lüks Singapur", "Singapur", "luxury", 4, "Marina Bay Sands'de konaklama, özel sentosa turu."),
    ]
    for title, city, bud, days, desc in budget:
        supabase.table("budget_routes").insert({
            "title": title, "city": city, "budget": bud, "days": days, "description": desc
        }).execute()
        print(f"✅ Bütçe rotası: {title}")
    
    # ========== MOOD ROTALARI (20 adet) ==========
    mood = [
        ("Romantik Paris", "Paris", "romantic", 3, "Eyfel Kulesi'nde gün batımı, Montmartre'da el ele yürüyüş."),
        ("Romantik İstanbul", "İstanbul", "romantic", 2, "Boğaz'da gün batımı, Pierre Loti'de kahve."),
        ("Romantik Prag", "Prag", "romantic", 2, "Karl Köprüsü'nde el ele, Prag Kalesi'nde manzara."),
        ("Romantik Viyana", "Viyana", "romantic", 2, "Schönbrunn bahçelerinde yürüyüş, Operada gece."),
        ("Romantik Budapeşte", "Budapeşte", "romantic", 2, "Zincirli Köprü'de gece yürüyüşü."),
        ("Macera Antalya", "Antalya", "adventure", 3, "Yamaç paraşütü, rafting, tüplü dalış."),
        ("Macera Dubai", "Dubai", "adventure", 3, "Çöl safarisi, kum sörfü, skydiving."),
        ("Macera Bangkok", "Bangkok", "adventure", 3, "Muay Thai dersi, raylı ayaklıklar."),
        ("Macera Nairobi", "Nairobi", "adventure", 4, "Safari, vahşi hayvan izleme."),
        ("Macera Capetown", "Capetown", "adventure", 3, "Table Mountain tırmanışı, köpekbalığı kafes dalışı."),
        ("Kültür Roma", "Roma", "culture", 3, "Kolezyum, Vatikan Müzeleri, Roma Forumu."),
        ("Kültür Atina", "Atina", "culture", 2, "Akropolis, Parthenon, Akropolis Müzesi."),
        ("Kültür İstanbul", "İstanbul", "culture", 3, "Ayasofya, Topkapı Sarayı, Arkeoloji Müzesi."),
        ("Kültür Viyana", "Viyana", "culture", 3, "Schönbrunn, Belvedere, Hofburg."),
        ("Kültür Berlin", "Berlin", "culture", 3, "Museum Adası, Berlin Duvarı, Reichstag."),
        ("Sakin Antalya", "Antalya", "chill", 4, "Konyaaltı plajında dinlenme, gün batımı yürüyüşü."),
        ("Sakin Capetown", "Capetown", "chill", 4, "Table Mountain'da manzara, plajda dinlenme."),
        ("Sakin Helsinki", "Helsinki", "chill", 3, "Parklarda yürüyüş, sahil kenarı."),
        ("Sakin Singapur", "Singapur", "chill", 4, "Gardens by the Bay, botanik bahçeleri."),
        ("Sakin Marakeş", "Marakeş", "chill", 3, "Majorelle Bahçesi, hamam keyfi."),
    ]
    for title, city, mo, days, desc in mood:
        supabase.table("mood_routes").insert({
            "title": title, "city": city, "mood": mo, "days": days, "description": desc
        }).execute()
        print(f"✅ Mood rotası: {title}")
    
    print("=" * 60)
    print("✅ TÜM VERİLER SUPABASE'E YÜKLENDİ")
    print(f"   - 30 şehir")
    print(f"   - 300+ mekan (her şehirde 10)")
    print(f"   - 20 topluluk rotası")
    print(f"   - 15 öne çıkan rota")
    print(f"   - 10 mevsimsel rota")
    print(f"   - 20 bütçe rotası")
    print(f"   - 20 mood rotası")
    print("=" * 60)
    print("\n🚀 Şimdi uygulamayı başlatabilirsiniz:")
    print("   streamlit run streamlit_app.py")

# ============================================
# ÇALIŞTIR
# ============================================

if __name__ == "__main__":
    init_supabase_data()