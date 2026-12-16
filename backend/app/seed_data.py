"""Curated Indian food data.

Nutrition values are approximate values per 100 g (or 100 ml for drinks) for
typical home-style preparations. They are estimates, not lab measurements.
"""

FOODS = [
    {
        "name": "Roti",
        "category": "Bread",
        "description": "Whole wheat flatbread cooked on a hot pan. A staple Indian bread.",
        "aliases": [("hi", "रोटी"), ("gu", "રોટલી"), ("en", "Chapati")],
        "ingredients": [
            ("Whole wheat flour", "2 cups"),
            ("Water", "as needed"),
            ("Salt", "a pinch"),
        ],
        "nutrition": {"calories": 297, "protein": 10.5, "carbs": 51.0, "fat": 7.2, "fiber": 6.0, "sugar": 2.0, "sodium": 300},
        "allergens": [("Gluten", "Contains wheat flour in the standard recipe")],
        "recipe": {
            "title": "Soft Whole Wheat Roti",
            "cooking_time": 20,
            "instructions": (
                "1. Mix whole wheat flour and salt. Add water slowly and knead into a soft dough.\n"
                "2. Cover and rest for 10 minutes.\n"
                "3. Divide into small balls and roll into thin circles.\n"
                "4. Cook on a hot tawa until brown spots appear on both sides.\n"
                "5. Serve hot with dal or sabzi."
            ),
        },
    },
    {
        "name": "Dal",
        "category": "Lentil dish",
        "description": "Cooked lentils, usually toor or moong dal, tempered with spices.",
        "aliases": [("hi", "दाल"), ("gu", "દાળ"), ("en", "Dal Tadka")],
        "ingredients": [
            ("Toor dal", "1 cup"),
            ("Onion", "1 medium"),
            ("Tomato", "1 medium"),
            ("Ghee", "1 spoon"),
            ("Cumin seeds", "1 spoon"),
            ("Turmeric", "a pinch"),
            ("Red chilli", "1"),
        ],
        "nutrition": {"calories": 116, "protein": 7.5, "carbs": 15.0, "fat": 3.5, "fiber": 4.5, "sugar": 2.5, "sodium": 350},
        "allergens": [
            ("Milk", "Ghee is a dairy product and is used in the tempering; verify or omit for dairy allergy"),
        ],
        "recipe": {
            "title": "Simple Dal Tadka",
            "cooking_time": 35,
            "instructions": (
                "1. Wash and pressure cook toor dal with water, turmeric and salt until soft.\n"
                "2. Heat ghee in a pan. Add cumin seeds and let them crackle.\n"
                "3. Add chopped onion, tomato and red chilli. Cook until soft.\n"
                "4. Pour the tempering into the dal and mix well.\n"
                "5. Simmer for 5 minutes and garnish with coriander."
            ),
        },
    },
    {
        "name": "Rice",
        "category": "Grain dish",
        "description": "Plain steamed rice, usually served with dal and sabzi.",
        "aliases": [("hi", "चावल"), ("gu", "ભાત"), ("en", "Steamed Rice")],
        "ingredients": [("Rice", "1 cup"), ("Water", "2 cups")],
        "nutrition": {"calories": 130, "protein": 2.7, "carbs": 28.0, "fat": 0.3, "fiber": 0.4, "sugar": 0.1, "sodium": 1},
        "allergens": [],
        "recipe": {
            "title": "Plain Steamed Rice",
            "cooking_time": 20,
            "instructions": (
                "1. Wash rice 2 to 3 times.\n"
                "2. Boil rice with water and a little salt until soft.\n"
                "3. Drain extra water and let it rest for 5 minutes.\n"
                "4. Fluff with a fork and serve."
            ),
        },
    },
    {
        "name": "Sabzi",
        "category": "Vegetable dish",
        "description": "Dry or semi-dry Indian vegetable preparation with spices.",
        "aliases": [("hi", "सब्ज़ी"), ("gu", "શાક"), ("en", "Mixed Vegetable Sabzi")],
        "ingredients": [
            ("Mixed vegetables", "2 cups"),
            ("Onion", "1 medium"),
            ("Tomato", "1 medium"),
            ("Oil", "2 spoons"),
            ("Cumin seeds", "1 spoon"),
            ("Turmeric", "a pinch"),
            ("Red chilli powder", "a pinch"),
        ],
        "nutrition": {"calories": 90, "protein": 2.5, "carbs": 10.0, "fat": 5.0, "fiber": 3.0, "sugar": 4.0, "sodium": 300},
        "allergens": [],
        "recipe": {
            "title": "Mixed Vegetable Sabzi",
            "cooking_time": 25,
            "instructions": (
                "1. Heat oil and add cumin seeds.\n"
                "2. Add chopped onion and cook until golden.\n"
                "3. Add tomato, turmeric, chilli powder and salt.\n"
                "4. Add chopped vegetables and mix well.\n"
                "5. Cover and cook on low heat until tender."
            ),
        },
    },
    {
        "name": "Salad",
        "category": "Salad",
        "description": "Fresh chopped raw vegetables, often called kachumber salad.",
        "aliases": [("hi", "सलाद"), ("gu", "કાચું કચુંબર"), ("en", "Kachumber Salad")],
        "ingredients": [
            ("Cucumber", "1"),
            ("Tomato", "1"),
            ("Onion", "1 small"),
            ("Lemon juice", "1 spoon"),
            ("Salt", "a pinch"),
        ],
        "nutrition": {"calories": 45, "protein": 1.2, "carbs": 7.0, "fat": 1.2, "fiber": 1.8, "sugar": 3.5, "sodium": 200},
        "allergens": [],
        "recipe": {
            "title": "Kachumber Salad",
            "cooking_time": 10,
            "instructions": (
                "1. Chop cucumber, tomato and onion into small pieces.\n"
                "2. Add lemon juice and salt.\n"
                "3. Mix well and serve fresh."
            ),
        },
    },
    {
        "name": "Gujarati Thali",
        "category": "Meal",
        "description": "A full Gujarati meal plate with roti, dal, rice, sabzi, salad and often sweet and buttermilk. Scan each dish separately for better estimates.",
        "aliases": [("hi", "गुजराती थाली"), ("gu", "ગુજરાતી થાળી")],
        "ingredients": [
            ("Whole wheat flour", "for roti"),
            ("Toor dal", "1 cup"),
            ("Rice", "1 cup"),
            ("Mixed vegetables", "2 cups"),
            ("Cucumber, tomato, onion", "for salad"),
            ("Ghee or oil", "for cooking"),
        ],
        "nutrition": {"calories": 150, "protein": 4.5, "carbs": 22.0, "fat": 4.5, "fiber": 2.5, "sugar": 3.0, "sodium": 250},
        "allergens": [
            ("Gluten", "Roti in the thali contains wheat"),
            ("Milk", "Ghee, curd or buttermilk may be served; verify"),
        ],
        "recipe": {
            "title": "Gujarati Thali (plate guide)",
            "cooking_time": 60,
            "instructions": (
                "1. Prepare roti from whole wheat dough.\n"
                "2. Cook dal and temper it with ghee and spices.\n"
                "3. Boil rice.\n"
                "4. Cook a vegetable sabzi.\n"
                "5. Chop a fresh salad.\n"
                "6. Serve each item in its own bowl and scan items separately for accurate estimates."
            ),
        },
    },
    {
        "name": "Dhokla",
        "category": "Snack",
        "description": "Soft steamed savoury cake made from gram flour, a popular Gujarati snack.",
        "aliases": [("hi", "ढोकला"), ("gu", "ઢોકળાં"), ("en", "Khaman Dhokla")],
        "ingredients": [
            ("Gram flour", "1 cup"),
            ("Yogurt", "2 spoons"),
            ("Water", "1/2 cup"),
            ("Eno fruit salt", "1 spoon"),
            ("Mustard seeds", "1 spoon"),
            ("Oil", "1 spoon"),
        ],
        "nutrition": {"calories": 160, "protein": 6.0, "carbs": 22.0, "fat": 5.0, "fiber": 3.0, "sugar": 2.0, "sodium": 380},
        "allergens": [("Milk", "Yogurt is used in many recipes; some versions use water instead")],
        "recipe": {
            "title": "Khaman Dhokla",
            "cooking_time": 30,
            "instructions": (
                "1. Mix gram flour, yogurt, water and salt into a smooth batter.\n"
                "2. Add fruit salt and mix gently.\n"
                "3. Pour into a greased plate and steam for 15 minutes.\n"
                "4. Temper mustard seeds in oil and pour over the dhokla.\n"
                "5. Cut into pieces and serve with chutney."
            ),
        },
    },
    {
        "name": "Idli",
        "category": "Breakfast",
        "description": "Soft steamed cakes made from fermented rice and urad dal batter.",
        "aliases": [("hi", "इडली"), ("gu", "ઇડલી")],
        "ingredients": [("Rice", "2 cups"), ("Urad dal", "1 cup"), ("Salt", "to taste")],
        "nutrition": {"calories": 130, "protein": 4.0, "carbs": 26.0, "fat": 0.6, "fiber": 1.0, "sugar": 0.2, "sodium": 150},
        "allergens": [],
        "recipe": {
            "title": "South Indian Idli",
            "cooking_time": 20,
            "instructions": (
                "1. Soak rice and urad dal separately for 4 to 6 hours.\n"
                "2. Grind to a smooth batter and ferment overnight.\n"
                "3. Add salt and mix well.\n"
                "4. Pour into idli moulds and steam for 10 to 12 minutes."
            ),
        },
    },
    {
        "name": "Masala Dosa",
        "category": "Breakfast",
        "description": "Thin crispy rice crepe filled with spiced potato.",
        "aliases": [("hi", "मसाला डोसा"), ("gu", "મસાલા ઢોસા")],
        "ingredients": [
            ("Rice", "2 cups"),
            ("Urad dal", "1/2 cup"),
            ("Potato", "2 medium"),
            ("Onion", "1 medium"),
            ("Oil", "for cooking"),
        ],
        "nutrition": {"calories": 190, "protein": 4.5, "carbs": 28.0, "fat": 7.0, "fiber": 2.0, "sugar": 1.5, "sodium": 300},
        "allergens": [],
        "recipe": {
            "title": "Masala Dosa",
            "cooking_time": 30,
            "instructions": (
                "1. Use fermented rice and urad dal batter.\n"
                "2. Boil and mash potatoes. Saute onion and spices, then mix with potato.\n"
                "3. Spread batter on a hot pan in a thin circle.\n"
                "4. Add oil, place the filling in the centre and fold.\n"
                "5. Serve with chutney and sambar."
            ),
        },
    },
    {
        "name": "Paneer Butter Masala",
        "category": "Curry",
        "description": "Creamy tomato-based curry with paneer cubes.",
        "aliases": [("hi", "पनीर बटर मसाला"), ("gu", "પનીર બટર મસાલા")],
        "ingredients": [
            ("Paneer", "200 g"),
            ("Tomato", "3 medium"),
            ("Butter", "2 spoons"),
            ("Cream", "2 spoons"),
            ("Onion", "1 medium"),
            ("Ginger garlic paste", "1 spoon"),
            ("Spices", "to taste"),
        ],
        "nutrition": {"calories": 220, "protein": 7.0, "carbs": 9.0, "fat": 16.0, "fiber": 1.5, "sugar": 5.0, "sodium": 400},
        "allergens": [("Milk", "Contains paneer, butter and cream (dairy)")],
        "recipe": {
            "title": "Paneer Butter Masala",
            "cooking_time": 35,
            "instructions": (
                "1. Cook tomato and onion with ginger garlic paste until soft.\n"
                "2. Blend into a smooth puree.\n"
                "3. Heat butter, add spices and the puree. Cook until thick.\n"
                "4. Add paneer cubes and a little water. Simmer for 5 minutes.\n"
                "5. Add cream and mix well."
            ),
        },
    },
    {
        "name": "Samosa",
        "category": "Snack",
        "description": "Fried pastry pocket filled with spiced potato.",
        "aliases": [("hi", "समोसा"), ("gu", "સમોસા")],
        "ingredients": [
            ("Maida flour", "1 cup"),
            ("Potato", "2 medium"),
            ("Peas", "1/4 cup"),
            ("Oil", "for frying"),
            ("Spices", "to taste"),
        ],
        "nutrition": {"calories": 260, "protein": 5.5, "carbs": 32.0, "fat": 12.0, "fiber": 2.0, "sugar": 1.0, "sodium": 450},
        "allergens": [("Gluten", "Pastry is made from wheat flour (maida)")],
        "recipe": {
            "title": "Potato Samosa",
            "cooking_time": 40,
            "instructions": (
                "1. Mix flour, oil and water into a firm dough.\n"
                "2. Saute potato, peas and spices for the filling.\n"
                "3. Roll the dough, cut into halves and form cones. Fill with potato.\n"
                "4. Seal the edges and deep fry until golden brown."
            ),
        },
    },
    {
        "name": "Masala Chai",
        "category": "Drink",
        "description": "Indian milk tea brewed with ginger, cardamom and other spices.",
        "aliases": [("hi", "मसाला चाय"), ("gu", "મસાલા ચા"), ("en", "Chai")],
        "ingredients": [
            ("Water", "1 cup"),
            ("Milk", "1 cup"),
            ("Tea leaves", "2 spoons"),
            ("Sugar", "1 spoon"),
            ("Ginger and cardamom", "to taste"),
        ],
        "nutrition": {"calories": 55, "protein": 1.6, "carbs": 8.0, "fat": 1.8, "fiber": 0.0, "sugar": 7.5, "sodium": 25},
        "allergens": [("Milk", "Contains milk (dairy)")],
        "recipe": {
            "title": "Masala Chai",
            "cooking_time": 10,
            "instructions": (
                "1. Boil water with crushed ginger and cardamom.\n"
                "2. Add tea leaves and boil for 1 minute.\n"
                "3. Add milk and sugar. Boil until it rises.\n"
                "4. Strain into cups and serve hot."
            ),
        },
    },
    {
        "name": "Khichdi",
        "category": "Rice dish",
        "description": "Light one-pot dish of rice and lentils, easy to digest.",
        "aliases": [("hi", "खिचड़ी"), ("gu", "ખીચડી")],
        "ingredients": [
            ("Rice", "1/2 cup"),
            ("Moong dal", "1/2 cup"),
            ("Ghee", "1 spoon"),
            ("Cumin seeds", "1 spoon"),
            ("Turmeric", "a pinch"),
        ],
        "nutrition": {"calories": 120, "protein": 4.5, "carbs": 20.0, "fat": 2.5, "fiber": 2.0, "sugar": 1.0, "sodium": 200},
        "allergens": [("Milk", "Ghee is used in tempering; omit for dairy allergy")],
        "recipe": {
            "title": "Moong Dal Khichdi",
            "cooking_time": 25,
            "instructions": (
                "1. Wash rice and moong dal.\n"
                "2. Heat ghee, add cumin seeds and turmeric.\n"
                "3. Add rice, dal, water and salt.\n"
                "4. Pressure cook for 3 whistles until soft.\n"
                "5. Serve hot with a spoon of ghee."
            ),
        },
    },
    {
        "name": "Poha",
        "category": "Breakfast",
        "description": "Flattened rice cooked with onion, turmeric and spices.",
        "aliases": [("hi", "पोहा"), ("gu", "પોહા"), ("en", "Kanda Poha")],
        "ingredients": [
            ("Flattened rice (poha)", "2 cups"),
            ("Onion", "1 medium"),
            ("Turmeric", "a pinch"),
            ("Mustard seeds", "1 spoon"),
            ("Peanuts", "2 spoons"),
            ("Lemon juice", "1 spoon"),
        ],
        "nutrition": {"calories": 150, "protein": 3.5, "carbs": 27.0, "fat": 3.5, "fiber": 1.5, "sugar": 1.5, "sodium": 280},
        "allergens": [("Peanuts", "Peanuts are a common garnish and may be present")],
        "recipe": {
            "title": "Kanda Poha",
            "cooking_time": 15,
            "instructions": (
                "1. Rinse poha in water and drain.\n"
                "2. Heat oil, add mustard seeds and peanuts.\n"
                "3. Add onion and turmeric, cook until soft.\n"
                "4. Add poha and salt. Mix gently and cover for 2 minutes.\n"
                "5. Add lemon juice and coriander."
            ),
        },
    },
    {
        "name": "Thepla",
        "category": "Bread",
        "description": "Gujarati flatbread made with whole wheat flour, methi leaves and spices.",
        "aliases": [("hi", "थेपला"), ("gu", "થેપલા"), ("en", "Methi Thepla")],
        "ingredients": [
            ("Whole wheat flour", "2 cups"),
            ("Methi leaves", "1/2 cup"),
            ("Yogurt", "2 spoons"),
            ("Oil", "2 spoons"),
            ("Turmeric and chilli powder", "to taste"),
        ],
        "nutrition": {"calories": 250, "protein": 7.0, "carbs": 40.0, "fat": 7.0, "fiber": 4.0, "sugar": 1.5, "sodium": 350},
        "allergens": [
            ("Gluten", "Contains wheat flour"),
            ("Milk", "Yogurt is used in the dough; verify"),
        ],
        "recipe": {
            "title": "Methi Thepla",
            "cooking_time": 25,
            "instructions": (
                "1. Mix flour, chopped methi, yogurt, oil, spices and salt.\n"
                "2. Knead into a soft dough with a little water.\n"
                "3. Roll into thin circles.\n"
                "4. Cook on a hot tawa with a little oil until golden on both sides."
            ),
        },
    },
    {
        "name": "Undhiyu",
        "category": "Vegetable dish",
        "description": "Traditional Gujarati mixed vegetable dish with beans and spices.",
        "aliases": [("hi", "उंधियू"), ("gu", "ઊંધિયું")],
        "ingredients": [
            ("Mixed vegetables", "3 cups"),
            ("Surti papdi beans", "1 cup"),
            ("Oil", "3 spoons"),
            ("Green garlic and spices", "to taste"),
            ("Coriander chutney", "2 spoons"),
        ],
        "nutrition": {"calories": 140, "protein": 3.0, "carbs": 15.0, "fat": 8.0, "fiber": 4.0, "sugar": 3.0, "sodium": 320},
        "allergens": [],
        "recipe": {
            "title": "Undhiyu",
            "cooking_time": 50,
            "instructions": (
                "1. Chop vegetables and beans. Mix with coriander chutney and spices.\n"
                "2. Heat oil and add green garlic.\n"
                "3. Add vegetables and cook covered on low heat until tender.\n"
                "4. Garnish with coriander and serve with puri."
            ),
        },
    },
]
