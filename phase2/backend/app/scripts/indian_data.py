"""
Indian restaurant data building blocks for realistic seed generation.

Coordinates are approximate locality centers; the seeder jitters them slightly
so restaurants spread across each area instead of stacking on one point.
"""

# (locality, latitude, longitude) per city
CITY_LOCALITIES = {
    "Bangalore": [
        ("Koramangala", 12.9352, 77.6245),
        ("Indiranagar", 12.9719, 77.6412),
        ("Whitefield", 12.9698, 77.7500),
        ("HSR Layout", 12.9116, 77.6389),
        ("Jayanagar", 12.9250, 77.5938),
        ("Electronic City", 12.8452, 77.6602),
        ("Bellandur", 12.9259, 77.6649),
        ("MG Road", 12.9756, 77.6068),
        ("BTM Layout", 12.9166, 77.6101),
        ("Marathahalli", 12.9591, 77.6974),
    ],
    "Mumbai": [
        ("Bandra", 19.0596, 72.8295),
        ("Andheri", 19.1136, 72.8697),
        ("Powai", 19.1176, 72.9060),
        ("Colaba", 18.9067, 72.8147),
        ("Juhu", 19.1075, 72.8263),
    ],
    "Delhi": [
        ("Connaught Place", 28.6315, 77.2167),
        ("Hauz Khas", 28.5494, 77.2001),
        ("Saket", 28.5245, 77.2066),
        ("Dwarka", 28.5921, 77.0460),
        ("Rajouri Garden", 28.6492, 77.1200),
    ],
    "Hyderabad": [
        ("Banjara Hills", 17.4156, 78.4347),
        ("Jubilee Hills", 17.4310, 78.4070),
        ("Gachibowli", 17.4401, 78.3489),
        ("Madhapur", 17.4483, 78.3915),
    ],
    "Chennai": [
        ("T. Nagar", 13.0418, 80.2341),
        ("Anna Nagar", 13.0850, 80.2101),
        ("Adyar", 13.0012, 80.2565),
        ("Velachery", 12.9791, 80.2209),
    ],
    "Pune": [
        ("Koregaon Park", 18.5362, 73.8939),
        ("Viman Nagar", 18.5679, 73.9143),
        ("Baner", 18.5590, 73.7868),
        ("Kothrud", 18.5074, 73.8077),
    ],
    "Kolkata": [
        ("Park Street", 22.5535, 88.3520),
        ("Salt Lake", 22.5867, 88.4173),
        ("Ballygunge", 22.5260, 88.3650),
    ],
    "Ahmedabad": [
        ("Satellite", 23.0300, 72.5100),
        ("Navrangpura", 23.0383, 72.5614),
        ("Bopal", 23.0300, 72.4700),
    ],
    "Jaipur": [
        ("Malviya Nagar", 26.8505, 75.8060),
        ("Vaishali Nagar", 26.9120, 75.7400),
        ("C-Scheme", 26.9090, 75.7980),
    ],
}

CUISINES = [
    "North Indian", "South Indian", "Chinese", "Italian", "Cafe",
    "Fast Food", "Biryani", "Mughlai", "Street Food", "Continental",
    "Bengali", "Gujarati", "Desserts", "Seafood", "Multi-cuisine",
]

# Name fragments to build realistic-sounding Indian restaurant names
NAME_PREFIX = [
    "Meghana", "Empire", "Truffles", "Paradise", "Nandhana", "Imperial",
    "Royal", "Spice", "Anand", "Sri Krishna", "Madras", "Punjabi",
    "Bombay", "Calcutta", "Hyderabadi", "Tandoori", "Coastal", "Urban",
    "The Green", "Mango", "Saffron", "Curry", "Biryani", "Masala",
]
NAME_SUFFIX = [
    "Foods", "Restaurant", "Kitchen", "Darshini", "Bhavan", "House",
    "Cafe", "Biryani House", "Dhaba", "Grill", "Corner", "Junction",
    "Express", "Treat", "Garden", "Adda", "Point", "Hub",
]

# Cuisine -> popular dishes (used in descriptions, reviews, and "popular dishes")
CUISINE_DISHES = {
    "North Indian": ["Butter Chicken", "Paneer Tikka", "Dal Makhani", "Naan", "Rogan Josh"],
    "South Indian": ["Masala Dosa", "Idli", "Uttapam", "Filter Coffee", "Vada"],
    "Chinese": ["Hakka Noodles", "Manchurian", "Dumplings", "Fried Rice", "Chilli Chicken"],
    "Italian": ["Margherita Pizza", "Pasta Alfredo", "Lasagna", "Risotto", "Tiramisu"],
    "Cafe": ["Cappuccino", "Cold Coffee", "Brownie", "Croissant", "Cheesecake"],
    "Fast Food": ["Burger", "French Fries", "Wrap", "Sandwich", "Nuggets"],
    "Biryani": ["Chicken Biryani", "Mutton Biryani", "Veg Biryani", "Egg Biryani", "Kebab"],
    "Mughlai": ["Mutton Korma", "Chicken Changezi", "Seekh Kebab", "Mughlai Paratha", "Nihari"],
    "Street Food": ["Pani Puri", "Bhel Puri", "Vada Pav", "Pav Bhaji", "Chaat"],
    "Continental": ["Grilled Chicken", "Caesar Salad", "Steak", "Mushroom Soup", "Garlic Bread"],
    "Bengali": ["Fish Curry", "Kosha Mangsho", "Mishti Doi", "Luchi", "Rasgulla"],
    "Gujarati": ["Dhokla", "Thepla", "Undhiyu", "Khandvi", "Gujarati Thali"],
    "Desserts": ["Gulab Jamun", "Rasmalai", "Ice Cream", "Jalebi", "Kulfi"],
    "Seafood": ["Fish Fry", "Prawn Curry", "Crab Masala", "Grilled Pomfret", "Squid"],
    "Multi-cuisine": ["Paneer Butter Masala", "Biryani", "Noodles", "Pizza", "Thali"],
}

POSITIVE_REVIEWS = [
    "The {dish} here is absolutely amazing, best in {locality}!",
    "Authentic {cuisine} food and the service was super quick.",
    "Loved the {dish}, will definitely come back with family.",
    "Great ambience and the {dish} was delicious. Highly recommend.",
    "Best {cuisine} place in {city}. The {dish} is a must-try.",
    "Fresh, tasty, and reasonably priced. The {dish} stole the show.",
    "Perfect spot for a weekend meal. Staff was very friendly.",
]
NEUTRAL_REVIEWS = [
    "Good {dish} but a bit overpriced for the portion.",
    "Decent {cuisine} food, though the service was slow.",
    "The {dish} was okay, nothing extraordinary.",
    "Nice place but it gets very crowded during weekends.",
    "Average experience. The {dish} could have been better.",
]
NEGATIVE_REVIEWS = [
    "The {dish} was bland and the service was disappointing.",
    "Too expensive for what you get. Won't visit again.",
    "Long wait and the {cuisine} food was below average.",
    "The {dish} was cold when served. Not a good experience.",
    "Noisy and cramped, and the {dish} lacked flavor.",
]

INDIAN_FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Arjun", "Reyansh", "Krishna", "Ishaan",
    "Ananya", "Diya", "Aadhya", "Saanvi", "Pari", "Anika", "Navya",
    "Rahul", "Priya", "Sneha", "Karthik", "Deepak", "Meera", "Rohan",
    "Nisha", "Vikram", "Pooja", "Sanjay", "Divya", "Akshay", "Kavya",
]
INDIAN_LAST_NAMES = [
    "Sharma", "Verma", "Reddy", "Nair", "Iyer", "Patel", "Gupta",
    "Rao", "Kumar", "Singh", "Shetty", "Hegde", "Menon", "Bhat",
    "Joshi", "Desai", "Pillai", "Chopra", "Malhotra", "Banerjee",
]
