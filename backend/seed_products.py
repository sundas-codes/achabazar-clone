"""
seed_products.py

Admin me 58 sample products ek saath daalne ke liye.

Kaise chalana hai (backend folder me, venv chalu hona chahiye):
    python seed_products.py

Dobara chalane se duplicate products nahi banenge.
Photos is script me nahi hain, wo baad me admin se lagani hain.
"""
import os
from decimal import Decimal

# (category, name, price, discount_price, stock, description)
PRODUCTS = [
    # Breakfast
    ("Bread", "Sandwich Bread 400g", "160", None, 30, "Soft white sliced bread"),
    ("Bread", "Brown Bread 450g", "200", "180", 25, "Healthy whole wheat bread"),
    ("Cereal", "Corn Flakes 500g", "750", "690", 30, "Crispy breakfast corn flakes"),
    ("Cereal", "Oats 500g", "600", None, 35, "Healthy rolled oats for porridge"),
    # Drinks
    ("Energy Drinks", "Energy Drink Can 250ml", "220", "200", 60, "Instant energy boost drink"),
    ("Energy Drinks", "Sports Drink 500ml", "150", None, 50, "Refreshing drink after exercise"),
    ("Juice", "Orange Juice 1L", "320", "290", 40, "Fresh tasting orange juice"),
    ("Juice", "Mango Juice 1L", "300", None, 45, "Sweet and thick mango juice"),
    ("Coffee", "Instant Coffee 100g", "950", "880", 25, "Rich and smooth instant coffee"),
    ("Coffee", "3-in-1 Coffee Mix (20 sachets)", "700", None, 30, "Coffee, creamer and sugar in one sachet"),
    ("Tea", "Black Tea 475g", "1000", "950", 40, "Strong and aromatic black tea"),
    ("Tea", "Green Tea (25 bags)", "450", None, 35, "Light and healthy green tea bags"),
    # Milk & Dairy
    ("Diary", "Fresh Milk 1L", "280", None, 50, "Pure fresh full cream milk"),
    ("Diary", "Yogurt (Dahi) 1kg", "320", "300", 30, "Thick and creamy fresh yogurt"),
    ("Ice-cream", "Vanilla Ice Cream 1L", "650", "600", 20, "Creamy classic vanilla ice cream"),
    ("Ice-cream", "Chocolate Cones (6 pack)", "420", None, 25, "Chocolate ice cream cones"),
    ("Butter & Ghee", "Butter 200g", "520", None, 30, "Fresh salted butter"),
    ("Butter & Ghee", "Desi Ghee 1kg", "2200", "2050", 20, "Pure desi ghee with rich aroma"),
    # Jam & Jelly
    ("Jelly", "Strawberry Jelly Mix 80g", "90", "80", 70, "Easy dessert jelly crystals"),
    ("Jelly", "Orange Jelly Mix 80g", "90", None, 60, "Fruity orange jelly crystals"),
    ("Jam", "Mixed Fruit Jam 450g", "480", "440", 30, "Sweet jam made from mixed fruits"),
    ("Jam", "Strawberry Jam 400g", "520", None, 25, "Smooth strawberry jam"),
    # Beauty & health
    ("Men", "Men's Face Wash 100ml", "450", "400", 40, "Deep cleaning face wash for men"),
    ("Men", "Men's Shaving Foam 200ml", "380", None, 35, "Smooth shave with soft foam"),
    ("women", "Women's Face Cream 50g", "600", "550", 30, "Moisturizing daily face cream"),
    ("women", "Women's Shampoo 400ml", "700", None, 35, "Gentle shampoo for silky hair"),
    # Pet care
    ("Cat care", "Cat Food Tuna 400g", "650", "600", 30, "Tasty tuna wet food for cats"),
    ("Cat care", "Cat Litter 5kg", "1400", None, 20, "Absorbs smell, easy to clean"),
    ("Dog care", "Dog Food Chicken 1kg", "1200", "1100", 25, "Nutritious chicken dry food for dogs"),
    ("Dog care", "Dog Chew Bones (5 pack)", "500", None, 40, "Chew bones for healthy teeth"),
    # Household tools
    ("Cleaner", "Floor Cleaner 1L", "450", "400", 40, "Powerful floor cleaning liquid"),
    ("Cleaner", "Glass Cleaner 500ml", "320", None, 35, "Streak free shine for glass"),
    ("Air Freshner", "Room Air Freshener 300ml", "380", "340", 45, "Long lasting fresh fragrance"),
    ("Air Freshner", "Car Air Freshener Gel", "150", None, 60, "Small gel freshener for cars"),
    ("Laundry", "Washing Powder 1kg", "520", "480", 50, "Removes tough stains"),
    ("Laundry", "Fabric Softener 1L", "600", None, 30, "Soft and fragrant clothes"),
    ("Pest control", "Insect Spray 400ml", "550", "500", 35, "Kills flies and mosquitoes fast"),
    ("Pest control", "Cockroach Gel 20g", "280", None, 40, "Effective cockroach killing gel"),
    ("Cleaning tools", "Floor Mop", "800", "750", 20, "Strong mop for daily cleaning"),
    ("Cleaning tools", "Kitchen Sponge (6 pack)", "180", None, 70, "Soft scrub sponges for dishes"),
    ("Water filler", "Water Filter Cartridge", "1500", "1400", 15, "Replacement cartridge for water filter"),
    ("Water filler", "Water Storage Jug 5L", "450", None, 25, "Clean plastic jug with tap"),
    # Biscuits & Cakes
    ("Cakes", "Chocolate Cake 500g", "900", "850", 15, "Soft and rich chocolate cake"),
    ("Cakes", "Vanilla Cupcakes (6 pack)", "500", None, 20, "Sweet cupcakes with vanilla cream"),
    ("Biscuits", "Cream Biscuits 120g", "60", "55", 100, "Crunchy biscuits with sweet cream"),
    ("Biscuits", "Digestive Biscuits 250g", "220", None, 60, "Whole wheat tea time biscuits"),
    # Cooking Essentials
    ("Oil", "Cooking Oil 5L", "3200", "3050", 25, "Pure cooking oil for daily use"),
    ("Oil", "Olive Oil 500ml", "1800", None, 20, "Extra virgin olive oil"),
    ("Flour", "Whole Wheat Flour 10kg", "1800", "1700", 25, "Fine atta for soft rotis"),
    ("Flour", "Gram Flour (Besan) 1kg", "380", None, 40, "Pure besan for pakoras and curry"),
    # Fruits & Vegetables
    ("Fresh Vagetables", "Tomato 1kg", "120", "100", 80, "Fresh red tomatoes for cooking and salad"),
    ("Fresh Vagetables", "Potato 1kg", "90", None, 100, "Fresh potatoes, good for every dish"),
    ("Dry Fruits", "Almonds 250g", "900", "850", 30, "Crunchy raw almonds, rich in protein"),
    ("Dry Fruits", "Cashews 250g", "1100", None, 25, "Premium whole cashew nuts"),
    ("Fresh fruits", "Red Apples 1kg", "350", "300", 40, "Fresh juicy red apples, sold per kg"),
    ("Fresh fruits", "Banana 1 Dozen", "180", None, 60, "Sweet ripe bananas, one dozen"),
    ("Baby food", "Infant Rice Cereal 400g", "650", "600", 20, "Easy to digest cereal for babies"),
    ("Baby food", "Apple Fruit Puree 120g", "220", None, 35, "Smooth apple puree for babies"),
]

# Ye products home page par "Featured" me dikhenge
FEATURED = {
    "Red Apples 1kg",
    "Almonds 250g",
    "Fresh Milk 1L",
    "Orange Juice 1L",
    "Whole Wheat Flour 10kg",
    "Cooking Oil 5L",
    "Chocolate Cake 500g",
    "Tomato 1kg",
}

# Agar tumne category ki spelling theek kar li ho, to ye naam bhi try honge
ALIASES = {
    "diary": ["dairy"],
    "fresh vagetables": ["fresh vegetables"],
    "air freshner": ["air freshener"],
}


def main():
    import django

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    django.setup()

    from products.models import Category, Product

    def find_category(name):
        """Category dhoondo: pehle jaisa likha hai, phir aur spellings."""
        for candidate in [name] + ALIASES.get(name.lower(), []):
            category = Category.objects.filter(name__iexact=candidate).first()
            if category:
                return category
        return None

    created = 0
    already = 0
    missing = set()

    for cat_name, name, price, discount, stock, description in PRODUCTS:
        category = find_category(cat_name)
        if category is None:
            missing.add(cat_name)
            continue

        _, was_created = Product.objects.get_or_create(
            category=category,
            name=name,
            defaults={
                "description": description,
                "price": Decimal(price),
                "discount_price": Decimal(discount) if discount else None,
                "stock": stock,
                "is_featured": name in FEATURED,
            },
        )
        if was_created:
            created += 1
        else:
            already += 1

    print("-" * 40)
    print(f"Naye products bane      : {created}")
    print(f"Pehle se maujood the    : {already}")
    if missing:
        print("Ye categories nahi mili (admin me naam check karo):")
        for cat_name in sorted(missing):
            print(f"   - {cat_name}")
    print("-" * 40)


if __name__ == "__main__":
    main()