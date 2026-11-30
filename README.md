# Campus Food Finder (캠퍼스 푸드 파인더) 🍲

> A mobile-friendly web application designed for international students in Korea to easily find affordable, delicious meals near campus that match their dietary preferences (Halal, Vegan, Vegetarian, No Pork, No Beef, Pescatarian).

---

## 📖 Background & Problem
Many international students studying in South Korea struggle when looking for food around their university:
- **Language Barriers**: Most local diner menus are written purely in Korean without descriptions or ingredient details.
- **Dietary Restrictions**: Students following Halal, Vegan, Vegetarian, No Pork, or No Beef diets frequently face accidental meat consumption or confusion over Korean cooking ingredients (e.g., pork broth in Kimchi stew, fish cake in Tteokbokki).
- **Student Budget**: Students need quick, affordable daily meals (under ₩6,000–₩8,000 KRW).

**Campus Food Finder** solves these challenges by providing English translations, pronunciation guides, ingredient/allergen breakdowns, dietary preference filtering, and an interactive "Show to Waiter" flashcard generator.

---

## ✨ Core Features

1. **Dual-Language Menu Translations & Pronunciation**
   - Clear Korean Hangul names alongside natural English translations and phonetic Romanization (e.g. *Hak-sik Chae-sik Bi-bim-bap*).
   - Dish descriptions highlighting flavor profiles, serving styles, and spice heat.

2. **Dietary & Religious Preference Filters**
   - ☪️ **Halal-Friendly**: Certified Halal kitchens or strictly pork-free poultry/beef meals.
   - 🌿 **100% Vegan & 🥗 Vegetarian**: Plant-based options with zero meat or fish broth.
   - 🚫🐷 **No Pork**: Specially tagged to protect students who avoid pork in Korean dining.
   - 🚫🐮 **No Beef**: Options for students who do not consume beef.
   - 🐟 **Pescatarian**: Seafood & vegetable-only dishes.

3. **Student Budget & Distance Sorting**
   - Budget Saver tags (e.g. meals under ₩5,500 KRW).
   - Real-time conversion estimates to USD.
   - Walking distance in minutes from key campus gates (Student Union, Main Gate, Back Gate, Dormitories).

4. **Interactive Campus Map**
   - Visual map of eateries surrounding the campus district with opening hours, ordering kiosk types, and English support indicators.

5. **Order Helper & Korean Survival Phrasebook**
   - **Custom Flashcard Generator**: Select any dish and dietary request (e.g., "돼지고기 빼주세요 / Please remove pork") to generate an instant large-text card to show restaurant cashiers or kitchen staff.
   - Kiosk step-by-step navigation instructions.
   - Essential Korean dining phrases (water self-service, free banchan refills, apron requests).

6. **Community Reviews & Add a Dish**
   - International students can leave reviews, star ratings, and dietary tips.
   - Add new hidden gems to the local SQLite database.

---

## 🛠️ Tech Stack

- **Frontend & App Framework**: [Streamlit](https://streamlit.io/)
- **Programming Language**: Python 3.10+
- **Database**: Python Built-in `sqlite3` (`campus_food.db`)
- **Data Processing**: Pandas

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/<YOUR_USERNAME>/campus-food-finder.git
cd campus-food-finder
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the application
```bash
streamlit run app.py
```
Then open `http://localhost:8501` in your web browser.

---

## 📂 Project Structure
```
campus-food-finder/
├── app.py             # Main Streamlit application and database logic
├── campus_food.db     # SQLite3 local database (seeded with restaurants & menus)
├── requirements.txt   # Python dependencies
├── .gitignore         # Git ignore rules
└── README.md          # Project documentation
```

---

## 📄 License
This project is open-source and available under the [MIT License](LICENSE).
