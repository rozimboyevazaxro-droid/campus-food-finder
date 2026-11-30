"""
Campus Food Finder (캠퍼스 푸드 파인더)
All-in-One Streamlit Web App for International Students in Korea
Built with Python, Streamlit, and SQLite3
"""

import sqlite3
import pandas as pd
import streamlit as st
from datetime import datetime

# ==========================================
# 1. DATABASE SETUP & INITIALIZATION (sqlite3)
# ==========================================
DB_FILE = "campus_food.db"

def get_db_connection():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Restaurants table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS restaurants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name_kr TEXT NOT NULL,
        name_en TEXT NOT NULL,
        category TEXT NOT NULL,
        campus_zone TEXT NOT NULL,
        address TEXT NOT NULL,
        distance_mins INTEGER NOT NULL,
        lat REAL NOT NULL,
        lon REAL NOT NULL,
        price_tier TEXT NOT NULL,
        kiosk_support TEXT NOT NULL,
        opening_hours TEXT NOT NULL,
        description TEXT
    );
    """)

    # Menu items table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS menu_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        restaurant_id INTEGER NOT NULL,
        name_kr TEXT NOT NULL,
        name_en TEXT NOT NULL,
        pronunciation TEXT NOT NULL,
        price INTEGER NOT NULL,
        category TEXT NOT NULL,
        image_url TEXT NOT NULL,
        description TEXT NOT NULL,
        ingredients TEXT NOT NULL,
        allergens TEXT NOT NULL,
        spiciness INTEGER NOT NULL,
        is_halal_friendly INTEGER DEFAULT 0,
        is_vegetarian INTEGER DEFAULT 0,
        is_vegan INTEGER DEFAULT 0,
        contains_pork INTEGER DEFAULT 0,
        contains_beef INTEGER DEFAULT 0,
        contains_seafood INTEGER DEFAULT 0,
        order_tip TEXT,
        FOREIGN KEY (restaurant_id) REFERENCES restaurants (id)
    );
    """)

    # Reviews table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        menu_item_id INTEGER NOT NULL,
        author_name TEXT NOT NULL,
        author_country TEXT NOT NULL,
        dietary_type TEXT NOT NULL,
        rating INTEGER NOT NULL,
        comment TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (menu_item_id) REFERENCES menu_items (id)
    );
    """)

    # Favorites table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS favorites (
        item_id INTEGER PRIMARY KEY
    );
    """)

    # Seed sample data if table is empty
    cursor.execute("SELECT COUNT(*) FROM restaurants;")
    if cursor.fetchone()[0] == 0:
        seed_sample_data(cursor)

    conn.commit()
    conn.close()

def seed_sample_data(cursor):
    # Sample restaurants near campus
    restaurants_data = [
        (1, "학생식당 (학식)", "Campus Student Cafeteria", "Student Cafeteria", "Student Union (학생회관)", "Student Center 1F", 2, 37.5898, 127.0325, "₩", "Kiosk (English UI)", "11:00 - 19:00", "Cheapest meals right on campus! Clear dietary icons on daily digital menu boards."),
        (2, "김밥천국 정문점", "Gimbap Cheonguk (Main Gate)", "Bunsik & Fast Casual", "Main Gate (정문)", "Seoul Campus Main Gate 35m", 3, 37.5905, 127.0340, "₩", "Counter / Verbal Order", "07:00 - 22:30", "Classic Korean 24/7-style diner. Over 40 budget menu items. Quick & friendly."),
        (3, "시골뚝배기 찌개마을", "Sigol Ttukbaegi Stew House", "Korean Traditional", "Back Gate (후문)", "Haengbok-ro 14, 1F", 5, 37.5875, 127.0310, "₩₩", "Kiosk (Korean & English)", "10:30 - 21:00", "Homestyle bubbling hot stews served in clay pots with unlimited rice & 4 side dishes."),
        (4, "초록나물 비건키친", "Green Sprouts Vegan Bowl", "Vegetarian & Healthy", "West Gate / Library", "Daehak-gil 82", 4, 37.5885, 127.0295, "₩₩", "Kiosk (English / Chinese)", "11:00 - 20:00", "100% plant-based Korean bibimbap, tofu steaks, and mushroom broths. Zero meat cross-contamination."),
        (5, "살람 할랄 코리안 키친", "Salam Halal Korean Kitchen", "Halal Korean", "International Dormitory", "Global Hall B1, Room 102", 3, 37.5915, 127.0318, "₩₩", "Kiosk (Multilingual)", "11:00 - 20:30", "Halal-certified chicken & beef Korean BBQ plates, Dakgalbi, and mild Kimchi stews."),
        (6, "홍릉 손칼국수 & 만두", "Hongneung Handcut Noodles", "Noodles & Dumplings", "North Gate (북문)", "Bukmun-gil 19", 6, 37.5920, 127.0355, "₩", "Counter Order", "10:00 - 20:00", "Warm comforting handmade knife-cut noodle soup. Anchovy & shellfish clean broths."),
        (7, "라화쿵푸 마라탕", "Lahuakungfu Mala Tang", "Chinese / Asian", "Main Gate (정문)", "Daehak-ro 52, 2F", 4, 37.5908, 127.0348, "₩₩", "Self-Selection Weighing Station", "11:00 - 22:00", "Pick your own exact veggies, noodles, and meats! Perfect to control what ingredients go into your soup."),
        (8, "한쌍 돈까스 & 카레", "Hanssang Katsu & Curry", "Japanese / Cutlet", "Subway Station Exit 2", "Station Blvd 10", 7, 37.5862, 127.0330, "₩₩", "Kiosk (English UI)", "11:00 - 21:00", "Crispy pork and cheese katsu sets with shredded cabbage and warming miso soup.")
    ]

    cursor.executemany("""
    INSERT INTO restaurants (id, name_kr, name_en, category, campus_zone, address, distance_mins, lat, lon, price_tier, kiosk_support, opening_hours, description)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, restaurants_data)

    # Sample menu items
    menu_items_data = [
        (
            1, 1, "학식 채식 버섯비빔밥", "Cafeteria Vegan Mushroom Bibimbap", "Hak-sik Chae-sik Beo-seot Bi-bim-bap",
            4900, "Rice Bowl",
            "https://images.unsplash.com/photo-1590301157890-4810ed352733?auto=format&fit=crop&w=800&q=80",
            "Warm steamed rice topped with sautéed shiitake, bean sprouts, carrots, spinach, zucchini, and sweet gochujang paste.",
            "White rice, Shiitake mushrooms, Zucchini, Carrots, Spinach, Bean sprouts, Sesame oil, Gochujang",
            "Soy, Sesame", 1, 1, 1, 1, 0, 0, 0,
            "100% plant-based dish served in student cafeteria. Sauce is served on the side so you can adjust spice!"
        ),
        (
            2, 1, "학식 왕돈까스 세트", "Student Giant Pork Cutlet Set", "Hak-sik Wang-don-kka-seu",
            5500, "Cutlet",
            "https://images.unsplash.com/photo-1604908177453-7462950a6a3b?auto=format&fit=crop&w=800&q=80",
            "Crispy golden breaded pork tenderloin cutlet with demi-glace gravy sauce, rice scoop, and cabbage salad.",
            "Pork cutlet, Breadcrumbs, Wheat flour, Egg, Cabbage, Demiglace sauce",
            "Pork, Wheat, Egg, Soy, Milk", 0, 0, 0, 0, 1, 0, 0,
            "Classic Korean university comfort food. Very huge portion for 5,500 KRW!"
        ),
        (
            3, 2, "야채김밥", "Vegetable Gimbap Roll", "Ya-chae Gim-bap",
            3800, "Gimbap & Roll",
            "https://images.unsplash.com/photo-1617196034796-73dfa7b1fd56?auto=format&fit=crop&w=800&q=80",
            "Seaweed rice roll tightly filled with seasoned carrots, crunchy cucumber, pickled yellow radish, and braised burdock root.",
            "Roasted seaweed, Steamed rice, Carrots, Cucumber, Danmuji (radish), Burdock root, Sesame oil",
            "Sesame, Soy", 0, 1, 1, 1, 0, 0, 0,
            "Notice: Standard gimbap sometimes includes egg or ham. This version is prepared purely with vegetables."
        ),
        (
            4, 2, "참치마요 김밥", "Tuna Mayo Gimbap Roll", "Cham-chi Ma-yo Gim-bap",
            4500, "Gimbap & Roll",
            "https://images.unsplash.com/photo-1579871494447-9811cf80d66c?auto=format&fit=crop&w=800&q=80",
            "Savory canned tuna mixed with sweet creamy mayo, perilla leaves, yellow radish, egg strip, and carrot inside seaweed rice.",
            "Tuna (Skipjack), Mayonnaise, Perilla leaf, Egg, Radish, Rice, Seaweed",
            "Fish, Egg, Soy, Sesame", 0, 1, 0, 0, 0, 0, 1,
            "No pork and no beef! Ideal quick grab-and-go meal for Pescatarians and students who avoid pork."
        ),
        (
            5, 2, "치즈 라볶이", "Cheese Rabokki (Ramen + Tteokbokki)", "Chi-jeu Ra-bbok-ki",
            6000, "Bunsik",
            "https://images.unsplash.com/photo-1628294895950-9805252327bc?auto=format&fit=crop&w=800&q=80",
            "Chewy Korean rice cakes simmered with ramen noodles in sweet spicy red sauce, crowned with melted mozzarella.",
            "Rice cakes, Ramen noodles, Fish cakes (Eomuk), Cabbage, Mozzarella cheese, Red pepper paste",
            "Fish, Wheat, Milk, Soy", 2, 0, 0, 0, 0, 0, 1,
            "Contains fish cake. If you don't eat fish cake, ask: '오뎅 빼주세요' (O-deng ppae-ju-se-yo)."
        ),
        (
            6, 3, "맑은 순두부찌개", "Mild White Soft Tofu Stew", "Mal-geun Sun-du-bu Jji-gae",
            7500, "Stew & Soup",
            "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=800&q=80",
            "Silky soft uncurdled tofu cooked in clear kelp and clam broth with enoki mushrooms, zucchini, and a fresh egg.",
            "Soft tofu, Clams, Zucchini, Enoki mushroom, Egg, Green onion, Kelp broth",
            "Soy, Shellfish, Egg", 0, 1, 0, 0, 0, 0, 1,
            "Non-spicy white broth! No red pepper flakes. Very comforting for sensitive stomachs."
        ),
        (
            7, 3, "돼지 김치찌개", "Classic Pork Kimchi Stew", "Dwae-ji Gim-chi Jji-gae",
            7500, "Stew & Soup",
            "https://images.unsplash.com/photo-1563245372-f21724e3856d?auto=format&fit=crop&w=800&q=80",
            "Deeply fermented sour kimchi stew simmered with tender pork shoulder chunks, firm tofu, and scallions in rich broth.",
            "Aged Kimchi, Pork shoulder, Tofu, Onion, Chili powder, Garlic, Anchovy dash",
            "Pork, Soy, Fish", 2, 0, 0, 0, 1, 0, 0,
            "Contains pork! If you avoid pork, note that standard Kimchi Jjigae in Korea often has pork broth."
        ),
        (
            8, 3, "구수한 차돌 된장찌개", "Beef Brisket Soybean Paste Stew", "Cha-dol Doen-jang Jji-gae",
            8000, "Stew & Soup",
            "https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=800&q=80",
            "Traditional Korean fermented soybean stew with thinly shaved beef brisket, potatoes, tofu, zucchini, and mild green chili.",
            "Doenjang (fermented soybean paste), Beef brisket, Tofu, Zucchini, Potato, Mushroom",
            "Beef, Soy", 1, 0, 0, 0, 0, 1, 0,
            "No pork! Rich umami flavor. Comes with a hot stone bowl of purple multigrain rice."
        ),
        (
            9, 4, "전통 나물 비빔밥 (비건)", "Heritage 7-Namul Vegan Bibimbap", "Na-mul Bi-bim-bap",
            8500, "Rice Bowl",
            "https://images.unsplash.com/photo-1553163147-622ab57be1c7?auto=format&fit=crop&w=800&q=80",
            "Seven seasonal Korean wild greens, roasted tofu crumbles, perilla seeds, and barley-brown rice. Dedicated vegan cookware.",
            "Gosari (bracken), Bellflower root, Spinach, Bean sprouts, Wild chives, Seasoned tofu, Barley rice",
            "Soy, Sesame", 1, 1, 1, 1, 0, 0, 0,
            "100% Vegan kitchen. Completely free from fish sauce, anchovy extract, and egg."
        ),
        (
            10, 4, "들깨 순두부 탕", "Wild Perilla Seed Soft Tofu Pot", "Deul-kkae Sun-du-bu",
            8500, "Stew & Soup",
            "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=800&q=80",
            "Creamy, nutty perilla seed soup with silken organic tofu, king oyster mushrooms, and sweet pumpkin slice.",
            "Ground perilla seed powder, Silken tofu, Oyster mushrooms, Pumpkin, Vegetable stock",
            "Soy, Sesame", 0, 1, 1, 1, 0, 0, 0,
            "Super cozy, nutty, and 0% spicy. Wonderful for cold Korean winter days!"
        ),
        (
            11, 5, "할랄 치킨 춘천 닭갈비 덮밥", "Halal Spicy Chicken Dakgalbi Rice", "Halal Chun-cheon Dak-gal-bi",
            8900, "Rice Bowl",
            "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?auto=format&fit=crop&w=800&q=80",
            "Halal certified chicken thighs stir-fried with sweet potato slices, cabbage, and Korean spicy-sweet glaze over fragrant rice.",
            "Halal chicken, Cabbage, Sweet potato, Tteok (rice cake), Korean chili paste (Halal certified)",
            "Chicken, Soy", 2, 1, 0, 0, 0, 0, 0,
            "100% Halal Certified Kitchen! No pork cross-contamination whatsoever."
        ),
        (
            12, 5, "할랄 소고기 불고기 정식", "Halal Beef Bulgogi Set Meal", "Halal So-bul-go-gi Jeong-sik",
            9500, "Korean Traditional",
            "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=800&q=80",
            "Tender Halal sirloin beef marinated in sweet soy sauce, pear puree, and sesame oil, served with warm rice and clear soup.",
            "Halal beef, Onion, Scallions, Carrots, Sweet soy sauce, Pear juice, Sesame",
            "Beef, Soy, Sesame", 0, 1, 0, 0, 0, 1, 0,
            "Sweet and savory, zero chili heat (mild). Certified Halal meat with dedicated halal tableware."
        ),
        (
            13, 6, "바지락 손칼국수", "Handcut Clam Noodle Soup", "Ba-ji-rak Son-kal-guk-su",
            7500, "Noodles & Dumplings",
            "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&w=800&q=80",
            "Chewy handmade wheat noodles in refreshing sea clam and zucchini broth. Served in a giant bowl.",
            "Wheat noodles, Fresh Manila clams, Zucchini, Potato, Scallion, Anchovy-kelp stock",
            "Wheat, Shellfish, Fish", 0, 1, 0, 0, 0, 0, 1,
            "No meat (no pork, no beef). Clean oceanic taste. Comes with fresh cabbage kimchi on side."
        ),
        (
            14, 6, "고기 김치 손만두 (6개)", "Handmade Pork & Kimchi Dumplings", "Gim-chi Son-man-du",
            6000, "Noodles & Dumplings",
            "https://images.unsplash.com/photo-1496116218417-1a781b1c416c?auto=format&fit=crop&w=800&q=80",
            "Steamed oversized dumplings filled with minced pork, chopped spicy kimchi, tofu, glass noodles, and leeks.",
            "Pork, Kimchi, Tofu, Dangmyeon (glass noodles), Garlic, Wheat wrapper",
            "Pork, Wheat, Soy", 1, 0, 0, 0, 1, 0, 0,
            "Contains pork and kimchi. Very filling as a side or light meal."
        ),
        (
            15, 7, "셀프 마라탕 (내 맘대로 DIY)", "Custom DIY Mala Tang Hotpot Bowl", "Ma-ra-tang",
            8500, "Noodles & Dumplings",
            "https://images.unsplash.com/photo-1582878826629-29b7ad1cdc43?auto=format&fit=crop&w=800&q=80",
            "Pick whatever vegetables, tofu varieties, mushrooms, noodles, and halal chicken or beef you want! Price based on bowl weight.",
            "User's choice: Bok choy, Enoki, Lotus root, Glass noodles, Tofu skin, Quail eggs, Broth",
            "Customizable (Peanut sauce used in base - notify staff if allergic)", 2, 1, 0, 0, 0, 0, 0,
            "Best choice if you have strict diets because you control every single item placed in your bowl! Level 0 to 4 spice."
        ),
        (
            16, 8, "치즈 카츠 정식", "Mozzarella Cheese Katsu Set", "Chi-jeu Ka-cheu Jeong-sik",
            9000, "Cutlet",
            "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=800&q=80",
            "Thick pork loin wrapped around stretchy natural mozzarella, deep-fried to golden perfection. Includes rice, salad & soup.",
            "Pork loin, Mozzarella cheese, Japanese panko, Wheat flour, Egg, Katsu sauce",
            "Pork, Milk, Wheat, Egg, Soy", 0, 0, 0, 0, 1, 0, 0,
            "Crispy cheese pull favorite among college students! Contains pork."
        )
    ]

    cursor.executemany("""
    INSERT INTO menu_items (
        id, restaurant_id, name_kr, name_en, pronunciation, price, category, image_url,
        description, ingredients, allergens, spiciness, is_halal_friendly, is_vegetarian,
        is_vegan, contains_pork, contains_beef, contains_seafood, order_tip
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, menu_items_data)

    # Sample student reviews
    reviews_data = [
        (1, 1, "Amina K.", "Uzbekistan", "Halal-friendly", 5, "Best budget food on campus! 4,900 won is a lifesaver. The gochujang is served separately so it's not spicy at all if you don't add much.", "2026-10-24 12:30"),
        (2, 4, "Lucas M.", "France", "Pescatarian", 5, "I love this tuna gimbap! Fresh perilla leaf gives it such an authentic aroma. Cheap, filling, and completely pork-free.", "2026-11-01 13:15"),
        (3, 9, "Priya S.", "India", "Vegetarian", 5, "Finally a 100% vegetarian Korean restaurant where I don't have to worry about hidden anchovy or beef powder. The wild herbs are delicious!", "2026-11-03 18:40"),
        (4, 11, "Tariq H.", "Malaysia", "Halal-friendly", 5, "Alhamdulillah! Real halal Korean dakgalbi near the dorms. The auntie knows international students well and is very welcoming.", "2026-11-05 19:10"),
        (5, 7, "John D.", "USA", "General", 4, "Super authentic kimchi stew, but definitely make note that it has pork chunks! Great spicy kick for rainy days.", "2026-11-07 14:00")
    ]

    cursor.executemany("""
    INSERT INTO reviews (id, menu_item_id, author_name, author_country, dietary_type, rating, comment, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, reviews_data)

    cursor.execute("INSERT OR IGNORE INTO favorites (item_id) VALUES (1);")
    cursor.execute("INSERT OR IGNORE INTO favorites (item_id) VALUES (11);")


# ==========================================
# 2. STREAMLIT CONFIG & CUSTOM CSS
# ==========================================
st.set_page_config(
    page_title="Campus Food Finder | 캠퍼스 푸드 파인더",
    page_icon="🍲",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize DB
init_db()

# Custom responsive CSS
st.markdown("""
<style>
    .hero-banner {
        background: linear-gradient(135deg, #FF6B35 0%, #F78C6B 50%, #4ECDC4 100%);
        padding: 24px 28px;
        border-radius: 16px;
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 4px 14px rgba(0,0,0,0.08);
    }
    .hero-banner h1 {
        color: white !important;
        font-size: 2.2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .hero-banner p {
        color: #F8F9FA !important;
        font-size: 1.05rem;
        margin: 6px 0 0 0;
        opacity: 0.95;
    }

    .badge {
        display: inline-block;
        padding: 4px 9px;
        font-size: 0.78rem;
        font-weight: 600;
        border-radius: 12px;
        margin-right: 5px;
        margin-bottom: 5px;
    }
    .badge-halal { background-color: #E8F5E9; color: #2E7D32; border: 1px solid #A5D6A7; }
    .badge-vegan { background-color: #F1F8E9; color: #33691E; border: 1px solid #AED581; }
    .badge-vegetarian { background-color: #E0F2F1; color: #00695C; border: 1px solid #80CBC4; }
    .badge-nopork { background-color: #EDE7F6; color: #512DA8; border: 1px solid #D1C4E9; }
    .badge-nobeef { background-color: #FCE4EC; color: #880E4F; border: 1px solid #F8BBD0; }
    .badge-budget { background-color: #FFF3E0; color: #E65100; border: 1px solid #FFE0B2; font-weight: 700; }
    .badge-pork-alert { background-color: #FFEBEE; color: #C62828; border: 1px solid #FFCDD2; font-weight: 700; }

    .order-flashcard {
        background: #FFFFFF;
        border: 3px solid #FF6B35;
        border-radius: 14px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 6px 18px rgba(255, 107, 53, 0.15);
        margin: 10px 0;
    }
    .order-hangul {
        font-size: 2rem;
        font-weight: 800;
        color: #1A1A1A;
        line-height: 1.3;
        margin-bottom: 6px;
    }
    .order-romaja {
        font-size: 1.1rem;
        color: #757575;
        font-style: italic;
        margin-bottom: 8px;
    }
    .order-english {
        font-size: 1.15rem;
        font-weight: 600;
        color: #FF6B35;
    }

    .metric-chip {
        background: #F8F9FA;
        border-radius: 10px;
        padding: 10px 14px;
        border: 1px solid #E9ECEF;
        text-align: center;
    }

    .footer-note {
        text-align: center;
        color: #888888;
        font-size: 0.85rem;
        margin-top: 40px;
        padding: 15px 0;
        border-top: 1px solid #EEEEEE;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. HELPER FUNCTIONS & DB OPERATIONS
# ==========================================
def fetch_menu_items(filters):
    conn = get_db_connection()
    query = """
    SELECT m.*, r.name_kr as rest_name_kr, r.name_en as rest_name_en,
           r.campus_zone, r.address, r.distance_mins, r.kiosk_support
    FROM menu_items m
    JOIN restaurants r ON m.restaurant_id = r.id
    WHERE 1=1
    """
    params = []

    # Search keyword
    if filters.get("search"):
        kw = f"%{filters['search'].strip()}%"
        query += """ AND (
            m.name_kr LIKE ? OR m.name_en LIKE ? OR m.ingredients LIKE ? OR
            r.name_kr LIKE ? OR r.name_en LIKE ? OR m.description LIKE ?
        )"""
        params.extend([kw, kw, kw, kw, kw, kw])

    # Max price
    if filters.get("max_price"):
        query += " AND m.price <= ?"
        params.append(filters["max_price"])

    # Max spiciness
    if filters.get("max_spiciness") is not None:
        query += " AND m.spiciness <= ?"
        params.append(filters["max_spiciness"])

    # Dietary preferences
    dietary = filters.get("dietary")
    if dietary == "Halal-friendly":
        query += " AND m.is_halal_friendly = 1"
    elif dietary == "Vegan":
        query += " AND m.is_vegan = 1"
    elif dietary == "Vegetarian":
        query += " AND (m.is_vegetarian = 1 OR m.is_vegan = 1)"
    elif dietary == "No Pork":
        query += " AND m.contains_pork = 0"
    elif dietary == "No Beef":
        query += " AND m.contains_beef = 0"
    elif dietary == "Pescatarian (Seafood)":
        query += " AND m.contains_pork = 0 AND m.contains_beef = 0"

    # Campus Zone
    if filters.get("zone") and filters["zone"] != "All Campus Zones":
        query += " AND r.campus_zone LIKE ?"
        params.append(f"%{filters['zone']}%")

    # Category
    if filters.get("category") and filters["category"] != "All Categories":
        query += " AND m.category = ?"
        params.append(filters["category"])

    # Sort
    sort_by = filters.get("sort_by", "Price (Low to High)")
    if sort_by == "Price (Low to High)":
        query += " ORDER BY m.price ASC"
    elif sort_by == "Price (High to Low)":
        query += " ORDER BY m.price DESC"
    elif sort_by == "Distance (Closest first)":
        query += " ORDER BY r.distance_mins ASC"
    elif sort_by == "Least Spicy first":
        query += " ORDER BY m.spiciness ASC"

    cursor = conn.cursor()
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def fetch_restaurants():
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM restaurants ORDER BY distance_mins ASC;", conn)
    conn.close()
    return df

def fetch_item_reviews(item_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM reviews WHERE menu_item_id = ? ORDER BY id DESC;", (item_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def add_review(item_id, author_name, author_country, dietary_type, rating, comment):
    conn = get_db_connection()
    cursor = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute("""
    INSERT INTO reviews (menu_item_id, author_name, author_country, dietary_type, rating, comment, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?);
    """, (item_id, author_name, author_country, dietary_type, rating, comment, now_str))
    conn.commit()
    conn.close()

def add_new_restaurant_and_menu(rest_data, menu_data):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO restaurants (name_kr, name_en, category, campus_zone, address, distance_mins, lat, lon, price_tier, kiosk_support, opening_hours, description)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, (
        rest_data['name_kr'], rest_data['name_en'], rest_data['category'],
        rest_data['campus_zone'], rest_data['address'], rest_data['distance_mins'],
        rest_data['lat'], rest_data['lon'], rest_data['price_tier'],
        rest_data['kiosk_support'], rest_data['opening_hours'], rest_data['description']
    ))
    rest_id = cursor.lastrowid

    cursor.execute("""
    INSERT INTO menu_items (
        restaurant_id, name_kr, name_en, pronunciation, price, category, image_url,
        description, ingredients, allergens, spiciness, is_halal_friendly, is_vegetarian,
        is_vegan, contains_pork, contains_beef, contains_seafood, order_tip
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, (
        rest_id, menu_data['name_kr'], menu_data['name_en'], menu_data['pronunciation'],
        menu_data['price'], menu_data['category'], menu_data['image_url'],
        menu_data['description'], menu_data['ingredients'], menu_data['allergens'],
        menu_data['spiciness'], menu_data['is_halal_friendly'], menu_data['is_vegetarian'],
        menu_data['is_vegan'], menu_data['contains_pork'], menu_data['contains_beef'],
        menu_data['contains_seafood'], menu_data['order_tip']
    ))
    conn.commit()
    conn.close()

def get_favorites():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT item_id FROM favorites;")
    rows = cursor.fetchall()
    conn.close()
    return {row[0] for row in rows}

def toggle_favorite(item_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM favorites WHERE item_id = ?;", (item_id,))
    if cursor.fetchone():
        cursor.execute("DELETE FROM favorites WHERE item_id = ?;", (item_id,))
    else:
        cursor.execute("INSERT INTO favorites (item_id) VALUES (?);", (item_id,))
    conn.commit()
    conn.close()

def get_spice_display(level):
    if level == 0:
        return "🟢 Mild (No spice)"
    elif level == 1:
        return "🟡 Light (🌶️ Little kick)"
    elif level == 2:
        return "🟠 Medium (🌶️🌶️ Shin Ramyun level)"
    elif level == 3:
        return "🔴 Spicy (🌶️🌶️🌶️ Hot)"
    else:
        return "🔥 Fiery (🌶️🌶️🌶️🌶️ Buldak level)"


# ==========================================
# 4. SIDEBAR: FILTERS & NAVIGATION
# ==========================================
st.sidebar.markdown("## 🔍 Find Your Meal")
st.sidebar.caption("Filter by dietary preference, price & campus zone")

# Search Bar
search_term = st.sidebar.text_input("🔎 Search menu, ingredient, or place", placeholder="e.g. Bibimbap, Tofu, Tuna, 김밥")

# Dietary preference filter
dietary_filter = st.sidebar.selectbox(
    "🥗 Dietary Requirement",
    [
        "Any Diet (모든 음식)",
        "Halal-friendly (할랄 친화 / 돼지고기 없음)",
        "Vegan (비건 / 순수 채식)",
        "Vegetarian (락토오보 채식)",
        "No Pork (돼지고기 제외 - No Pork!)",
        "No Beef (소고기 제외 - No Beef)",
        "Pescatarian (Seafood) (해산물 / 생선)"
    ]
)
dietary_code = dietary_filter.split(" (")[0]
if dietary_code == "Any Diet":
    dietary_code = None

# Price Range Slider
st.sidebar.markdown("### 💰 Budget Limit")
max_price = st.sidebar.slider(
    "Maximum Price (KRW)",
    min_value=3000,
    max_value=12000,
    value=10000,
    step=500,
    help="Under ₩6,000 = Super budget cafeteria meal | ₩6,000 - ₩9,000 = Standard student meal"
)
st.sidebar.caption(f"Showing meals up to **₩{max_price:,}** (approx. ${max_price/1350:.2f} USD)")

# Spiciness Slider
st.sidebar.markdown("### 🌶️ Spiciness Level")
spice_labels = {
    0: "0: Non-spicy (안 매움)",
    1: "1: Mild (약간 매움)",
    2: "2: Korean Standard (신라면)",
    3: "3: Very Spicy (매운맛)",
    4: "4: Fiery / Extreme (불닭)"
}
max_spice = st.sidebar.select_slider(
    "Max Spice Tolerance",
    options=[0, 1, 2, 3, 4],
    value=3,
    format_func=lambda x: spice_labels[x]
)

# Campus Zone Filter
campus_zone = st.sidebar.selectbox(
    "📍 Campus Location",
    [
        "All Campus Zones",
        "Student Union (학생회관)",
        "Main Gate (정문)",
        "Back Gate (후문)",
        "International Dormitory",
        "West Gate / Library",
        "Subway Station Exit 2"
    ]
)

# Food Category Filter
food_category = st.sidebar.selectbox(
    "🍱 Food Category",
    [
        "All Categories",
        "Rice Bowl",
        "Stew & Soup",
        "Noodles & Dumplings",
        "Gimbap & Roll",
        "Bunsik",
        "Cutlet",
        "Korean Traditional"
    ]
)

# Sort Order
sort_by = st.sidebar.selectbox(
    "⚡ Sort Results By",
    [
        "Price (Low to High)",
        "Distance (Closest first)",
        "Least Spicy first",
        "Price (High to Low)"
    ]
)

st.sidebar.divider()
st.sidebar.markdown("### 💡 Quick Tip for Students")
st.sidebar.info("""
**Drinking Water:** In almost all Korean student diners, water and pickled radishes/kimchi are **Self-Service (물은 셀프)**. Look for the stainless steel cup dispenser!
""")


# ==========================================
# 5. MAIN PAGE CONTENT & TABS
# ==========================================

# Hero Banner
st.markdown("""
<div class="hero-banner">
    <h1>🍲 Campus Food Finder | 캠퍼스 푸드 파인더</h1>
    <p>English menu translations, ingredient breakdowns, dietary filters & cheap campus eats for international students in Korea.</p>
</div>
""", unsafe_allow_html=True)

# Top navigation tabs
tab_browse, tab_map, tab_kiosk, tab_favorites, tab_contribute = st.tabs([
    "🍽️ Browse Dishes (메뉴 탐색)",
    "🗺️ Campus Map & Eateries (캠퍼스 식당)",
    "🗣️ Order Helper & Survival Korean (주문 가이드)",
    "⭐ Saved Favorites (내 찜 목록)",
    "➕ Add Restaurant / Review (학생 참여)"
])


# =========================================================
# TAB 1: BROWSE DISHES & INTERACTIVE CARDS
# =========================================================
with tab_browse:
    filter_params = {
        "search": search_term,
        "dietary": dietary_code,
        "max_price": max_price,
        "max_spiciness": max_spice,
        "zone": campus_zone,
        "category": food_category,
        "sort_by": sort_by
    }

    menu_list = fetch_menu_items(filter_params)
    favorites_set = get_favorites()

    # Active filters indicators
    active_chips = []
    if dietary_code:
        active_chips.append(f"🥗 {dietary_code}")
    if max_price < 12000:
        active_chips.append(f"💰 Max ₩{max_price:,}")
    if max_spice < 4:
        active_chips.append(f"🌶️ Spice ≤ {max_spice}")
    if campus_zone != "All Campus Zones":
        active_chips.append(f"📍 {campus_zone}")
    if food_category != "All Categories":
        active_chips.append(f"🍱 {food_category}")

    col_stats_1, col_stats_2, col_stats_3 = st.columns([2, 1, 1])
    with col_stats_1:
        st.markdown(f"### Found **{len(menu_list)}** matching meals")
        if active_chips:
            st.caption("Active filters: " + " • ".join(active_chips))
    with col_stats_2:
        if menu_list:
            avg_cost = sum(item['price'] for item in menu_list) / len(menu_list)
            st.markdown(f"<div class='metric-chip'>Avg Price: <b>₩{int(avg_cost):,}</b> (~${avg_cost/1350:.2f})</div>", unsafe_allow_html=True)
    with col_stats_3:
        if menu_list:
            min_cost = min(item['price'] for item in menu_list)
            st.markdown(f"<div class='metric-chip'>Cheapest: <b>₩{min_cost:,}</b> (~${min_cost/1350:.2f})</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if not menu_list:
        st.warning("😕 No dishes found matching your exact filter criteria. Try expanding the price range or relaxing dietary/spice constraints.")
    else:
        # Render cards in 2 columns for clean responsive mobile-desktop layout
        for i in range(0, len(menu_list), 2):
            col1, col2 = st.columns(2)
            for col, item in zip([col1, col2], menu_list[i:i+2]):
                with col:
                    with st.container(border=True):
                        # Top Image & Price overlay
                        sub_img_col, sub_info_col = st.columns([1, 1.2])

                        with sub_img_col:
                            try:
                                st.image(item["image_url"], use_container_width=True)
                            except Exception:
                                st.image("https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=800&q=80", use_container_width=True)

                        with sub_info_col:
                            is_fav = item["id"] in favorites_set
                            fav_icon = "❤️" if is_fav else "🤍"

                            top_title_col, top_fav_col = st.columns([3, 1])
                            with top_title_col:
                                st.markdown(f"#### {item['name_en']}")
                            with top_fav_col:
                                if st.button(fav_icon, key=f"fav_{item['id']}", help="Add/Remove from favorites"):
                                    toggle_favorite(item["id"])
                                    st.rerun()

                            # Korean Hangul & Romanization
                            st.markdown(f"**{item['name_kr']}** &nbsp;•&nbsp; *({item['pronunciation']})*")
                            st.markdown(f"### <span style='color:#FF6B35;'>₩{item['price']:,}</span> <small style='color:#888; font-size:0.85rem;'>(~${item['price']/1350:.2f} USD)</small>", unsafe_allow_html=True)

                            # Location & Distance
                            st.caption(f"📍 **{item['rest_name_en']}** ({item['rest_name_kr']})  \n🚶 **{item['distance_mins']} mins** from {item['campus_zone']}")

                        # Dietary Badges Row
                        badge_html = ""
                        if item["is_vegan"]:
                            badge_html += "<span class='badge badge-vegan'>🌿 100% Vegan</span>"
                        elif item["is_vegetarian"]:
                            badge_html += "<span class='badge badge-vegetarian'>🥗 Vegetarian</span>"

                        if item["is_halal_friendly"]:
                            badge_html += "<span class='badge badge-halal'>☪️ Halal Friendly</span>"

                        if item["contains_pork"] == 0:
                            badge_html += "<span class='badge badge-nopork'>🚫🐷 No Pork</span>"
                        else:
                            badge_html += "<span class='badge badge-pork-alert'>⚠️ Contains Pork</span>"

                        if item["contains_beef"] == 0:
                            badge_html += "<span class='badge badge-nobeef'>🚫🐮 No Beef</span>"

                        if item["price"] <= 5500:
                            badge_html += "<span class='badge badge-budget'>💰 Budget Saver (Under ₩5.5k)</span>"

                        st.markdown(badge_html, unsafe_allow_html=True)

                        # Description
                        st.write(item["description"])

                        # Expandable details: Ingredients, Allergy, and Order Flashcard
                        with st.expander("🔍 Ingredients, Allergens & Order Guide"):
                            st.markdown(f"**🍲 Main Ingredients:** {item['ingredients']}")
                            st.markdown(f"**⚠️ Common Allergens:** {item['allergens']}")
                            st.markdown(f"**🌶️ Spiciness:** {get_spice_display(item['spiciness'])}")
                            st.markdown(f"**🤖 Kiosk / Staff:** {item['kiosk_support']}")

                            if item.get("order_tip"):
                                st.info(f"💡 **Student Tip:** {item['order_tip']}")

                            # The Order Flashcard widget for showing to cashiers
                            card_dish_kr = item['name_kr']
                            card_dish_pron = item['pronunciation']
                            card_dish_en = item['name_en']
                            st.markdown(f"""
                            <div class="order-flashcard">
                                <div style="font-size:0.85rem; color:#888; margin-bottom:4px;">📱 Show this screen to the restaurant staff or kiosk:</div>
                                <div class="order-hangul">"{card_dish_kr} 하나 주세요"</div>
                                <div class="order-romaja">"{card_dish_pron}, ha-na ju-se-yo"</div>
                                <div class="order-english">Please give me one {card_dish_en}</div>
                            </div>
                            """, unsafe_allow_html=True)

                            # Student Reviews Section for this item
                            st.markdown("---")
                            st.markdown("##### 💬 Student Reviews & Dietary Notes")
                            reviews = fetch_item_reviews(item["id"])
                            if reviews:
                                for rev in reviews:
                                    stars = "⭐" * rev["rating"]
                                    st.markdown(f"**{rev['author_name']}** ({rev['author_country']}) • {rev['dietary_type']} &nbsp; {stars}  \n*\"{rev['comment']}\"* <small style='color:#999;'>({rev['created_at']})</small>", unsafe_allow_html=True)
                            else:
                                st.caption("No reviews yet. Be the first international student to review this dish!")

                            # Quick Review Form
                            with st.form(key=f"quick_rev_{item['id']}"):
                                q_col1, q_col2, q_col3 = st.columns([1, 1, 1])
                                with q_col1:
                                    r_name = st.text_input("Your Name / Nickname", value="Student", key=f"rname_{item['id']}")
                                with q_col2:
                                    r_country = st.text_input("Your Country", value="Exchange Student", key=f"rcountry_{item['id']}")
                                with q_col3:
                                    r_diet = st.selectbox("Your Diet", ["General", "Halal", "Vegetarian", "Vegan", "No Pork", "Pescatarian"], key=f"rdiet_{item['id']}")

                                r_col_stars, r_col_comment = st.columns([1, 3])
                                with r_col_stars:
                                    r_rating = st.slider("Rating", 1, 5, 5, key=f"rrating_{item['id']}")
                                with r_col_comment:
                                    r_comment = st.text_input("Quick tip for other students", placeholder="e.g. Auntie was super nice, kimchi on side was mild!", key=f"rcomment_{item['id']}")

                                submitted = st.form_submit_button("Post Review")
                                if submitted:
                                    if r_comment.strip():
                                        add_review(item["id"], r_name, r_country, r_diet, r_rating, r_comment)
                                        st.success("Thank you! Review added.")
                                        st.rerun()
                                    else:
                                        st.error("Please enter a short comment before submitting.")


# =========================================================
# TAB 2: CAMPUS MAP & RESTAURANT DIRECTORY
# =========================================================
with tab_map:
    st.markdown("### 🗺️ Nearby Campus Restaurants & Cafeterias")
    st.caption("All eateries are located within a 2 to 7-minute walk from campus classrooms & dorms.")

    df_rests = fetch_restaurants()

    # Map display
    st.map(df_rests[["lat", "lon"]], zoom=15)

    st.markdown("#### 📍 Restaurant Directory")

    for _, rest in df_rests.iterrows():
        with st.container(border=True):
            col_r1, col_r2, col_r3 = st.columns([2, 1.5, 1])
            with col_r1:
                st.markdown(f"### {rest['name_en']}")
                st.markdown(f"**{rest['name_kr']}** &nbsp;•&nbsp; `{rest['category']}`")
                st.write(rest["description"])
            with col_r2:
                st.markdown(f"📍 **Zone:** {rest['campus_zone']}")
                st.markdown(f"🚶 **Distance:** {rest['distance_mins']} mins walk")
                st.markdown(f"🕒 **Hours:** {rest['opening_hours']}")
                st.markdown(f"🤖 **Ordering:** {rest['kiosk_support']}")
            with col_r3:
                st.markdown(f"**Price Tier:** `{rest['price_tier']}`")
                st.markdown(f"**Address:**  \n{rest['address']}")

            # List dishes available at this restaurant
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("SELECT name_kr, name_en, price, is_halal_friendly, is_vegan, is_vegetarian, contains_pork FROM menu_items WHERE restaurant_id = ?;", (rest['id'],))
            rest_items = cur.fetchall()
            conn.close()

            if rest_items:
                st.markdown("**Sample Dishes Available Here:**")
                dish_pills = []
                for d in rest_items:
                    diet_tag = ""
                    if d[3]:
                        diet_tag = "☪️ "
                    elif d[4]:
                        diet_tag = "🌿 "
                    elif d[5]:
                        diet_tag = "🥗 "
                    elif d[6] == 0:
                        diet_tag = "🚫🐷 "
                    dish_pills.append(f"{diet_tag}**{d[1]}** ({d[0]} - ₩{d[2]:,})")
                st.markdown(" • ".join(dish_pills))


# =========================================================
# TAB 3: ORDER HELPER & SURVIVAL KOREAN
# =========================================================
with tab_kiosk:
    st.markdown("### 🗣️ Restaurant Survival Korean & Kiosk Guide")
    st.write("Overcome language barriers at Korean kiosks and verbal counters with these must-know phrases and dynamic request generator.")

    # Interactive Custom Request Generator
    st.markdown("#### 🛠️ Generate Your Custom Order Request Card")
    st.caption("Select what you want to order and your dietary restriction to create an instant flashcard to show the restaurant staff:")

    col_g1, col_g2, col_g3 = st.columns(3)
    with col_g1:
        dish_choice = st.selectbox(
            "Select Dish",
            ["비빔밥 (Bibimbap)", "김밥 (Gimbap)", "된장찌개 (Doenjang Stew)", "순두부찌개 (Soft Tofu Stew)", "볶음밥 (Fried Rice)", "라면 (Ramen)", "마라탕 (Mala Tang)"]
        )
    with col_g2:
        custom_request = st.selectbox(
            "Select Dietary Adjustment",
            [
                "돼지고기 빼주세요 (Please remove pork)",
                "고기 아예 빼주세요 / 채식주의자예요 (I'm vegetarian, no meat at all)",
                "안 맵게 해주세요 (Please make it non-spicy)",
                "덜 맵게 해주세요 (Please make it less spicy)",
                "계란 빼주세요 (Please remove egg)",
                "오뎅/생선 빼주세요 (Please remove fish cake/seafood)",
                "땅콩 알레르기 있어요 (I have a peanut allergy)"
            ]
        )
    with col_g3:
        dining_type = st.selectbox("Dine-in or Takeout?", ["먹고 갈게요 (For here / Dine-in)", "포장해 주세요 (To go / Takeout)"])

    dish_name_kr = dish_choice.split(" (")[0]
    dish_name_en = dish_choice.split(" (")[1].replace(")", "")
    req_kr = custom_request.split(" (")[0]
    req_en = custom_request.split(" (")[1].replace(")", "")
    din_kr = dining_type.split(" (")[0]
    din_en = dining_type.split(" (")[1].replace(")", "")

    flashcard_html = f"""
    <div class="order-flashcard">
        <div style="font-size:0.9rem; color:#666; margin-bottom:8px;">📱 Show this card to the cashier or kitchen staff:</div>
        <div class="order-hangul" style="font-size: 2.2rem; color: #111;">
            "안녕하세요! <b>{dish_name_kr}</b> 하나랑,<br><span style="color:#D32F2F;">{req_kr}</span>.<br><b>{din_kr}</b>!"
        </div>
        <div class="order-romaja" style="margin-top:12px; font-size:1.15rem; color:#666;">
            "An-nyeong-ha-se-yo! {dish_name_en} ha-na-rang, {req_kr}, {din_kr}!"
        </div>
        <div class="order-english" style="margin-top:8px; font-size:1.1rem; color:#FF6B35; font-weight:600;">
            "Hello! One {dish_name_en}, {req_en}, {din_en}!"
        </div>
    </div>
    """
    st.markdown(flashcard_html, unsafe_allow_html=True)

    st.markdown("---")

    # Essential Survival Phrases Grid
    st.markdown("#### 📚 Everyday Korean Restaurant Survival Phrases")

    phrases = [
        {"kr": "물은 어디서 가져가나요?", "romaja": "Mul-eun eo-di-seo ga-jyeo-ga-na-yo?", "en": "Where can I get drinking water?", "note": "Water is almost always self-service in Korean diners."},
        {"kr": "반찬 더 주실 수 있나요?", "romaja": "Ban-chan deo ju-sil su iss-na-yo?", "en": "Could I please have more side dishes?", "note": "Side dish refills (kimchi, danmuji) are completely free!"},
        {"kr": "앞치마 있나요?", "romaja": "Ap-chi-ma iss-na-yo?", "en": "Do you have an apron?", "note": "Essential when eating red stews or noodle soups to protect clothes."},
        {"kr": "영수증 버려주세요.", "romaja": "Yeong-su-jeung beo-ryeo-ju-se-yo.", "en": "Please throw away the receipt.", "note": "Common phrase after paying at counter."},
        {"kr": "화장실이 어디예요?", "romaja": "Hwa-jang-sil-i eo-di-ye-yo?", "en": "Where is the restroom?", "note": "Often requires a key or keypad passcode hung near the door."},
        {"kr": "와이파이 비밀번호가 뭐예요?", "romaja": "Wa-i-pa-i bi-mil-beon-ho-ga mwo-ye-yo?", "en": "What is the Wi-Fi password?", "note": "Usually written on the napkin box or wall poster."}
    ]

    p_col1, p_col2 = st.columns(2)
    for idx, p in enumerate(phrases):
        target_col = p_col1 if idx % 2 == 0 else p_col2
        with target_col:
            with st.container(border=True):
                st.markdown(f"##### {p['kr']}")
                st.markdown(f"*({p['romaja']})*")
                st.markdown(f"**Meaning:** {p['en']}")
                st.caption(f"💡 {p['note']}")

    st.markdown("---")

    # Kiosk navigation guide
    st.markdown("#### 🤖 How to Conquer Korean Touchscreen Kiosks")
    k_col1, k_col2, k_col3 = st.columns(3)
    with k_col1:
        st.markdown("""
        **Step 1: Language & Dining Mode**
        - Look at the top corner for **`English`** or a 🌐 globe icon.
        - Choose **`매장 (Dine-in)`** or **`포장 (Takeout)`**.
        """)
    with k_col2:
        st.markdown("""
        **Step 2: Choose Item & Options**
        - Tap the picture of your dish.
        - Check optional checkboxes (e.g. 밥 추가: Extra rice, 덜 맵게: Less spicy).
        - Tap **`담기 (Add to cart)`**.
        """)
    with k_col3:
        st.markdown("""
        **Step 3: Payment & Waiting**
        - Tap **`결제하기 (Checkout)`**.
        - Insert your debit/credit card or scan T-Money / KakaoPay.
        - Keep the receipt with your **`주문번호 (Order Number)`**!
        """)


# =========================================================
# TAB 4: SAVED FAVORITES (BOOKMARKS)
# =========================================================
with tab_favorites:
    st.markdown("### ⭐ Your Saved Favorite Dishes")
    st.caption("Bookmark dishes you want to try or regular go-to meals for quick reference.")

    fav_ids = get_favorites()
    if not fav_ids:
        st.info("You haven't bookmarked any dishes yet! Click the 🤍 heart icon on any dish in the Browse tab to save it here.")
    else:
        conn = get_db_connection()
        placeholders = ",".join("?" for _ in fav_ids)
        query = f"""
        SELECT m.*, r.name_kr as rest_name_kr, r.name_en as rest_name_en, r.campus_zone, r.distance_mins
        FROM menu_items m
        JOIN restaurants r ON m.restaurant_id = r.id
        WHERE m.id IN ({placeholders});
        """
        cursor = conn.cursor()
        cursor.execute(query, list(fav_ids))
        fav_items = [dict(row) for row in cursor.fetchall()]
        conn.close()

        st.markdown(f"You have **{len(fav_items)}** saved dishes:")

        for item in fav_items:
            with st.container(border=True):
                fc1, fc2, fc3, fc4 = st.columns([1, 2, 1.5, 0.8])
                with fc1:
                    try:
                        st.image(item["image_url"], use_container_width=True)
                    except Exception:
                        st.image("https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=800&q=80", use_container_width=True)
                with fc2:
                    st.markdown(f"#### {item['name_en']}")
                    st.markdown(f"**{item['name_kr']}** *({item['pronunciation']})*")
                    st.write(item["description"])
                with fc3:
                    st.markdown(f"### ₩{item['price']:,}")
                    st.caption(f"📍 **{item['rest_name_en']}**  \n🚶 {item['distance_mins']} mins from {item['campus_zone']}")
                    st.markdown(get_spice_display(item['spiciness']))
                with fc4:
                    if st.button("Remove ❌", key=f"del_fav_{item['id']}"):
                        toggle_favorite(item['id'])
                        st.rerun()


# =========================================================
# TAB 5: CONTRIBUTE A RESTAURANT / DISH (SQLITE WRITE)
# =========================================================
with tab_contribute:
    st.markdown("### ➕ Help Fellow International Students!")
    st.write("Found a great affordable restaurant or halal/vegan-friendly gem near campus? Submit it to the campus database so other international students can find it.")

    with st.form("contribute_form", clear_on_submit=True):
        st.markdown("#### 1. Restaurant Information")
        cf_r1, cf_r2, cf_r3 = st.columns(3)
        with cf_r1:
            new_rest_kr = st.text_input("Restaurant Name (Korean)", placeholder="e.g. 맛있는 밥집")
            new_rest_en = st.text_input("Restaurant Name (English)", placeholder="e.g. Delicious Rice House")
        with cf_r2:
            new_rest_cat = st.selectbox("Category", ["Korean Traditional", "Bunsik & Fast Casual", "Student Cafeteria", "Halal Korean", "Vegetarian & Healthy", "Chinese / Asian", "Noodles & Dumplings", "Japanese / Cutlet"])
            new_rest_zone = st.selectbox("Campus Zone", ["Main Gate (정문)", "Back Gate (후문)", "Student Union (학생회관)", "International Dormitory", "West Gate / Library", "Subway Station Exit 2"])
        with cf_r3:
            new_rest_dist = st.slider("Walking Time (Minutes)", 1, 15, 3)
            new_rest_kiosk = st.selectbox("Ordering System", ["Kiosk (English UI)", "Kiosk (Korean Only)", "Counter / Verbal Order", "Self-Selection Weighing Station"])

        new_rest_addr = st.text_input("Address / Location Tip", placeholder="e.g. Behind the Student Union building, 2nd floor")
        new_rest_desc = st.text_area("Restaurant Overview", placeholder="Describe why this place is good for international students...")

        st.markdown("#### 2. Featured Dish Details")
        cf_d1, cf_d2, cf_d3 = st.columns(3)
        with cf_d1:
            new_dish_kr = st.text_input("Dish Name (Korean)", placeholder="e.g. 두부 비빔밥")
            new_dish_en = st.text_input("Dish Name (English)", placeholder="e.g. Tofu Bibimbap")
            new_dish_pron = st.text_input("Pronunciation", placeholder="e.g. Du-bu Bi-bim-bap")
        with cf_d2:
            new_dish_price = st.number_input("Price (KRW)", min_value=1000, max_value=30000, value=7000, step=500)
            new_dish_cat = st.selectbox("Dish Type", ["Rice Bowl", "Stew & Soup", "Noodles & Dumplings", "Gimbap & Roll", "Bunsik", "Cutlet", "Korean Traditional"])
            new_dish_img = st.text_input("Image URL (Unsplash or direct image link)", value="https://images.unsplash.com/photo-1590301157890-4810ed352733?auto=format&fit=crop&w=800&q=80")
        with cf_d3:
            new_dish_spice = st.slider("Spiciness Level (0: None, 4: Very Spicy)", 0, 4, 1)
            new_dish_ingredients = st.text_input("Key Ingredients", placeholder="e.g. Tofu, rice, spinach, sesame oil, gochujang")
            new_dish_allergens = st.text_input("Allergens", placeholder="e.g. Soy, Sesame")

        st.markdown("#### 3. Dietary Properties")
        diet_c1, diet_c2, diet_c3, diet_c4, diet_c5, diet_c6 = st.columns(6)
        with diet_c1:
            is_halal = st.checkbox("☪️ Halal Friendly")
        with diet_c2:
            is_veg = st.checkbox("🥗 Vegetarian")
        with diet_c3:
            is_vegan = st.checkbox("🌿 100% Vegan")
        with diet_c4:
            has_pork = st.checkbox("🐷 Contains Pork")
        with diet_c5:
            has_beef = st.checkbox("🐮 Contains Beef")
        with diet_c6:
            has_seafood = st.checkbox("🐟 Contains Seafood")

        new_dish_desc = st.text_area("Dish Description", placeholder="e.g. Rich and delicious rice bowl with freshly fried tofu.")
        new_dish_tip = st.text_input("Special Ordering Tip", placeholder="e.g. You can ask for sauce on the side.")

        btn_submit = st.form_submit_button("Submit to Campus Database 🚀")

        if btn_submit:
            if not new_rest_kr or not new_rest_en or not new_dish_kr or not new_dish_en:
                st.error("Please fill in both the Korean and English names for the restaurant and dish.")
            else:
                rest_obj = {
                    "name_kr": new_rest_kr,
                    "name_en": new_rest_en,
                    "category": new_rest_cat,
                    "campus_zone": new_rest_zone,
                    "address": new_rest_addr or "Near Campus",
                    "distance_mins": new_rest_dist,
                    "lat": 37.5890 + (len(new_rest_kr) * 0.0002),
                    "lon": 127.0320 + (len(new_rest_en) * 0.0002),
                    "price_tier": "₩" if new_dish_price <= 7000 else "₩₩",
                    "kiosk_support": new_rest_kiosk,
                    "opening_hours": "10:30 - 20:30",
                    "description": new_rest_desc or "Student recommended place."
                }
                menu_obj = {
                    "name_kr": new_dish_kr,
                    "name_en": new_dish_en,
                    "pronunciation": new_dish_pron or new_dish_en,
                    "price": new_dish_price,
                    "category": new_dish_cat,
                    "image_url": new_dish_img,
                    "description": new_dish_desc or "Delicious student meal.",
                    "ingredients": new_dish_ingredients or "Various fresh ingredients",
                    "allergens": new_dish_allergens or "None declared",
                    "spiciness": new_dish_spice,
                    "is_halal_friendly": 1 if is_halal else 0,
                    "is_vegetarian": 1 if is_veg else 0,
                    "is_vegan": 1 if is_vegan else 0,
                    "contains_pork": 1 if has_pork else 0,
                    "contains_beef": 1 if has_beef else 0,
                    "contains_seafood": 1 if has_seafood else 0,
                    "order_tip": new_dish_tip or "Enjoy your meal!"
                }
                add_new_restaurant_and_menu(rest_obj, menu_obj)
                st.success("🎉 Success! The restaurant and dish have been added to the local SQLite database. Check the Browse tab to see it live!")


# ==========================================
# 6. FOOTER
# ==========================================
st.markdown("""
<div class="footer-note">
    Campus Food Finder (캠퍼스 푸드 파인더) • Designed for International Students in Korea<br>
    Powered by Streamlit & SQLite3 • Exchange student budget & dietary companion
</div>
""", unsafe_allow_html=True)
