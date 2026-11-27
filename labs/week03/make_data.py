"""Make the CSX Eats data for Lab 3.

CSX Eats is a fictional food-delivery app in Bangkok. Everything in it is made up:
names are random combinations of common first and last names, and every e-mail
address ends in @example.com.

The script writes 9 CSV files to labs/week03/data/raw/ (Git ignores that folder):

    districts.csv      the 50 districts of Bangkok
    customers.csv      20,000 customers
    restaurants.csv    1,200 restaurants
    riders.csv         600 riders
    menu_items.csv     18,000 menu items (15 per restaurant)
    orders.csv         one week of orders, Monday 2 to Sunday 8 November 2026
    order_items.csv    what was in each order
    payments.csv       one payment for each delivered order
    new_orders.csv     orders from the morning of 9 November (Part E)

The same seed always gives the same files, so everyone gets the same answers.
Run it from the top folder of the repo:

    python labs/week03/make_data.py
"""

import argparse
import csv
import datetime as dt
from pathlib import Path
import random

OUT = Path(__file__).resolve().parent / "data" / "raw"
FIRST_DAY = dt.date(2026, 11, 2)  # a Monday
DAYS = 7
ORDERS_PER_DAY = 10_500           # on an average day; Friday to Sunday are busier
DAY_FACTOR = [0.92, 0.90, 0.94, 0.97, 1.10, 1.18, 1.12]  # Monday ... Sunday

# The 50 districts of Bangkok, in the official order (district codes 1001-1050),
# with how busy each one is for the app (1 = quiet, 5 = very busy).
DISTRICTS = [
    ("Phra Nakhon", 4), ("Dusit", 3), ("Nong Chok", 1), ("Bang Rak", 5), ("Bang Khen", 3),
    ("Bang Kapi", 4), ("Pathum Wan", 5), ("Pom Prap Sattru Phai", 3), ("Phra Khanong", 4),
    ("Min Buri", 2), ("Lat Krabang", 2), ("Yan Nawa", 4), ("Samphanthawong", 3),
    ("Phaya Thai", 4), ("Thon Buri", 3), ("Bangkok Yai", 3), ("Huai Khwang", 5),
    ("Khlong San", 3), ("Taling Chan", 2), ("Bangkok Noi", 3), ("Bang Khun Thian", 2),
    ("Phasi Charoen", 3), ("Nong Khaem", 2), ("Rat Burana", 2), ("Bang Phlat", 3),
    ("Din Daeng", 4), ("Bueng Kum", 3), ("Sathon", 5), ("Bang Sue", 4), ("Chatuchak", 5),
    ("Bang Kho Laem", 3), ("Prawet", 3), ("Khlong Toei", 5), ("Suan Luang", 4),
    ("Chom Thong", 3), ("Don Mueang", 3), ("Ratchathewi", 5), ("Lat Phrao", 4),
    ("Watthana", 5), ("Bang Khae", 3), ("Lak Si", 3), ("Sai Mai", 2), ("Khan Na Yao", 2),
    ("Saphan Sung", 2), ("Wang Thonglang", 3), ("Khlong Sam Wa", 1), ("Bang Na", 4),
    ("Thawi Watthana", 2), ("Thung Khru", 2), ("Bang Bon", 2),
]

FIRST_NAMES = [
    "Somchai", "Somsak", "Somkiat", "Anan", "Arthit", "Boonmee", "Chaiwat", "Chatchai",
    "Ekkachai", "Kittipong", "Kittisak", "Nattapong", "Niran", "Pichai", "Prasert",
    "Sakchai", "Sombat", "Suchart", "Surasak", "Thanakorn", "Thanawat", "Theerapong",
    "Wichai", "Wirat", "Yuthana", "Pongsakorn", "Jirayu", "Krit", "Phakin", "Tanapat",
    "Siriporn", "Somsri", "Sunisa", "Supaporn", "Suda", "Wanida", "Pranee", "Malee",
    "Kanokwan", "Kannika", "Nattaya", "Nicha", "Pimchanok", "Ploy", "Praewa", "Rattana",
    "Sasithorn", "Thida", "Waraporn", "Yupin", "Chanida", "Arisa", "Benjamas", "Duangjai",
    "Jintana", "Kamonwan", "Lalita", "Nanthida", "Orapin", "Patcharee",
]
LAST_NAMES = [
    "Srisuk", "Saelim", "Saetang", "Rattanakul", "Wongsawat", "Chaiyaporn", "Thongdee",
    "Jaidee", "Boonyarit", "Sukjai", "Kaewmanee", "Phromma", "Inthasorn", "Suwannarat",
    "Chantarasombat", "Kongkaew", "Pattanapong", "Siriwat", "Thanomsak", "Wattanakul",
    "Yodsaneha", "Buranasiri", "Charoenchai", "Duangdee", "Hongthong", "Intarachai",
    "Jantarat", "Kamolrat", "Limthong", "Meesuk", "Nakprasert", "Ongart", "Panyadee",
    "Rakkhit", "Sangthong", "Tangsiri", "Udomsak", "Vongsa", "Wiriya", "Yimyam",
]

PREFIXES = [
    "Baan", "Krua", "Raan", "Jay", "Pa", "Lung", "Mae", "Khun", "Sabai", "Aroi",
    "Happy", "Golden", "Little", "Urban", "Siam", "Lucky", "Corner", "Old Town",
    "Riverside", "Moon", "Sunny", "Green", "Red Door", "Blue Bowl", "Noi", "Yai",
    "Hidden", "Daily", "Grand", "Soi 9",
]

# cuisine: (share of restaurants in %, name parts, the 15 menu items with a base price in THB)
CUISINES = {
    "Thai street food": (14, ["Kra Pao", "Pad Thai", "Khao Pad", "Street Wok", "Tam Sang", "Kai Jiao"], [
        ("Pad Kra Pao Moo Sap", 60), ("Pad Kra Pao Gai", 60), ("Pad Thai Goong", 80),
        ("Khao Pad Goong", 70), ("Pad See Ew", 65), ("Rad Na", 65), ("Khao Kai Jiao", 45),
        ("Pad Pak Bung", 60), ("Tom Yum Goong", 120), ("Kai Jiao Moo Sap", 55),
        ("Khao Pad Pu", 90), ("Pad Prik Gaeng", 65), ("Moo Ping", 40), ("Sticky Rice", 15),
        ("Thai Iced Tea", 35)]),
    "Isan": (10, ["Som Tam", "Gai Yang", "Isan Zaap", "Larb", "Jim Jum", "Tum Sua"], [
        ("Som Tam Thai", 50), ("Som Tam Poo Pla Ra", 55), ("Larb Moo", 70), ("Nam Tok Moo", 75),
        ("Gai Yang", 120), ("Kor Moo Yang", 90), ("Sticky Rice", 15), ("Tum Sua", 60),
        ("Sai Krok Isan", 60), ("Suea Rong Hai", 180), ("Larb Gai", 70), ("Tom Saeb", 90),
        ("Jim Jum Set", 199), ("Pla Pao", 250), ("Thai Iced Tea", 35)]),
    "Noodles": (10, ["Boat Noodles", "Ba Mee", "Kuay Teow", "Yen Ta Fo", "Khao Soi", "Noodle Bar"], [
        ("Boat Noodles", 40), ("Kuay Teow Tom Yum", 60), ("Ba Mee Moo Daeng", 60),
        ("Yen Ta Fo", 60), ("Beef Boat Noodles", 55), ("Khao Soi Gai", 80), ("Kuay Jab", 60),
        ("Sukiyaki Haeng", 70), ("Ba Mee Pu", 90), ("Kuay Teow Kua Gai", 60),
        ("Kuay Teow Lui Suan", 70), ("Wonton Soup", 55), ("Pad Mama", 55),
        ("Iced Lemon Tea", 30), ("Pork Crackling", 25)]),
    "Rice dishes": (10, ["Khao Man Gai", "Khao Kha Moo", "Khao Moo Daeng", "Jok", "Khao Gaeng", "Rice Box"], [
        ("Khao Man Gai", 50), ("Khao Man Gai Tod", 55), ("Khao Kha Moo", 60),
        ("Khao Moo Daeng", 60), ("Khao Moo Krob", 65), ("Khao Na Ped", 80), ("Khao Mok Gai", 75),
        ("Jok Moo", 45), ("Khao Tom Goong", 70), ("Khao Gaeng Kiew Wan", 65),
        ("Khao Kluk Kapi", 75), ("Khao Pad Sapparot", 85), ("Kai Palo", 65), ("Clear Soup", 20),
        ("Chrysanthemum Tea", 25)]),
    "Seafood": (6, ["Talay", "Seafood House", "Goong Pao", "Pla Pao", "Hoy Tod", "Fisherman"], [
        ("Goong Ob Woon Sen", 180), ("Pla Kapong Neung Manao", 350), ("Poo Pad Pong Kari", 320),
        ("Hoy Tod", 90), ("Goong Chae Nam Pla", 160), ("Tod Mun Goong", 150),
        ("Pla Muek Yang", 140), ("Hoy Malaeng Phu Ob", 180), ("Tom Yum Talay", 180),
        ("Yum Talay", 160), ("Khao Pad Talay", 90), ("Goong Pao", 300), ("Pla Tod Kamin", 220),
        ("Seafood Sauce", 20), ("Coconut Juice", 45)]),
    "Japanese": (9, ["Sushi Bar", "Ramen", "Izakaya", "Donburi", "Tonkatsu", "Bento"], [
        ("Salmon Sashimi", 220), ("Tonkatsu Set", 199), ("Chicken Teriyaki Don", 149),
        ("Gyudon", 159), ("Tonkotsu Ramen", 189), ("Shoyu Ramen", 169), ("California Roll", 139),
        ("Gyoza", 89), ("Karaage", 119), ("Katsu Curry", 179), ("Unagi Don", 329),
        ("Miso Soup", 39), ("Edamame", 59), ("Matcha Latte", 79), ("Green Tea", 29)]),
    "Korean": (7, ["Chicken & Beer", "Bibimbap", "K-Kitchen", "Tteokbokki", "Korean BBQ", "Seoul Bowl"], [
        ("Bibimbap", 169), ("Kimchi Fried Rice", 139), ("Korean Fried Chicken", 229),
        ("Tteokbokki", 129), ("Jjajangmyeon", 149), ("Bulgogi Rice Bowl", 179),
        ("Sundubu Jjigae", 159), ("Kimbap", 119), ("Japchae", 139), ("Ramyeon", 99),
        ("Kimchi", 49), ("Pajeon", 139), ("Corn Cheese", 99), ("Banana Milk", 45),
        ("Iced Barley Tea", 35)]),
    "Western": (6, ["Bistro", "Steak House", "Pasta Bar", "Diner", "Kitchen", "Trattoria"], [
        ("Spaghetti Carbonara", 189), ("Spaghetti Kee Mao", 159), ("Margherita Pizza", 259),
        ("Caesar Salad", 159), ("Fish and Chips", 229), ("Grilled Chicken Steak", 199),
        ("Pork Chop", 219), ("Mushroom Soup", 99), ("Garlic Bread", 69), ("Lasagna", 229),
        ("French Fries", 79), ("Club Sandwich", 149), ("Beef Steak", 399), ("Lemonade", 59),
        ("Iced Americano", 65)]),
    "Burgers": (6, ["Burger", "Burger Bar", "Smash Burger", "Grill", "Burger Shack", "Patty"], [
        ("Classic Cheeseburger", 189), ("Double Beef Burger", 259), ("Crispy Chicken Burger", 179),
        ("Bacon Burger", 229), ("Mushroom Swiss Burger", 219), ("Fish Burger", 169),
        ("Veggie Burger", 169), ("Chicken Wings", 149), ("Onion Rings", 89), ("French Fries", 79),
        ("Cheese Fries", 109), ("Hot Dog", 129), ("Milkshake", 99), ("Cola", 35),
        ("Iced Tea", 35)]),
    "Cafe & bakery": (9, ["Cafe", "Bakery", "Coffee", "Toast", "Brew", "Oven"], [
        ("Croissant", 75), ("Butter Toast", 59), ("Chocolate Cake", 115), ("Cheesecake", 125),
        ("Banana Cake", 65), ("Iced Latte", 75), ("Cappuccino", 70), ("Iced Thai Tea", 55),
        ("Iced Cocoa", 65), ("Matcha Frappe", 89), ("Brownie", 69), ("Kanom Krok", 45),
        ("Mango Sticky Rice", 120), ("Egg Tart", 39), ("Honey Toast", 149)]),
    "Halal": (4, ["Halal Kitchen", "Roti", "Khao Mok", "Kebab", "Biryani", "Massaman"], [
        ("Khao Mok Gai", 75), ("Massaman Gai", 90), ("Roti Kai", 45), ("Roti Gaeng", 60),
        ("Mataba", 60), ("Beef Noodle Soup", 70), ("Oxtail Soup", 150), ("Satay Gai", 60),
        ("Lamb Biryani", 180), ("Chicken Kebab", 120), ("Hummus with Pita", 110),
        ("Pad Kra Pao Neua", 80), ("Lamb Curry", 170), ("Iced Milk Tea", 40),
        ("Roti Banana", 50)]),
    "Vegetarian": (3, ["Veggie", "Jay Kitchen", "Green Bowl", "Plant Kitchen", "Tofu House", "Salad Bar"], [
        ("Jay Pad Kra Pao", 60), ("Tofu Tom Yum", 70), ("Mixed Vegetable Stir-fry", 60),
        ("Mushroom Larb", 60), ("Green Curry Tofu", 70), ("Pad Thai Jay", 65),
        ("Vegetable Spring Rolls", 60), ("Vegan Khao Soi", 80), ("Tofu Satay", 70),
        ("Brown Rice", 20), ("Fruit Salad", 60), ("Soy Milk", 25), ("Vegan Burger", 169),
        ("Avocado Salad", 129), ("Kombucha", 79)]),
    "Chinese": (6, ["Dim Sum", "Noodle House", "Duck Rice", "Wonton", "Teahouse", "Wok"], [
        ("Dim Sum Platter", 159), ("Shrimp Dumplings", 89), ("Char Siu Bao", 59),
        ("Fried Rice with Pork", 70), ("Roast Duck Rice", 120), ("Mapo Tofu", 110),
        ("Sweet and Sour Pork", 130), ("Wonton Noodles", 70), ("Congee with Pork", 55),
        ("Steamed Chicken Rice", 60), ("Salted Egg Pork", 130), ("Spring Rolls", 79),
        ("Kana Moo Krob", 99), ("Hot Tea", 20), ("Soy Bean Milk", 25)]),
}

# Orders per hour of the day (Bangkok time): a lunch peak and a dinner peak.
HOUR_WEIGHT = [1.0, 0.6, 0.3, 0.2, 0.2, 0.4, 1.2, 2.5, 3.5, 3.0, 3.5, 7.0,
               9.0, 6.0, 3.5, 3.0, 3.5, 5.5, 8.5, 8.0, 6.0, 4.0, 2.5, 1.8]


def write_csv(name: str, header: list[str], rows: list) -> None:
    path = OUT / name
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"[make_data] {name:<17} {len(rows):>7,} rows")


def money(x: int) -> str:
    return f"{x}.00"


def round5(x: float) -> int:
    return max(10, int(5 * round(x / 5)))


def day_text(d: dt.date) -> str:
    return d.isoformat()


def random_date(rng: random.Random, first: dt.date, last: dt.date) -> dt.date:
    return first + dt.timedelta(days=rng.randint(0, (last - first).days))


def main() -> None:
    parser = argparse.ArgumentParser(description="Make the CSX Eats CSV files for Lab 3.")
    parser.add_argument("--seed", type=int, default=4211, help="same seed, same data (default 4211)")
    seed = parser.parse_args().seed
    OUT.mkdir(parents=True, exist_ok=True)

    # 1. Districts
    write_csv("districts.csv", ["district_id", "name"],
              [(i, name) for i, (name, _) in enumerate(DISTRICTS, start=1)])
    district_ids = list(range(1, len(DISTRICTS) + 1))
    district_weight = [w for _, w in DISTRICTS]

    # 2. Customers. The last 12 sign up a second time with the same e-mail address,
    #    written with capital letters (a problem for an optional challenge).
    rng = random.Random(f"{seed}:customers")
    customers, emails, cust_district, cust_weight = [], set(), {}, []
    n_customers, n_twice = 20_000, 12
    for cid in range(1, n_customers - n_twice + 1):
        first, last = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
        while True:
            email = f"{first}.{last}{rng.randint(1, 999)}@example.com".lower()
            if email not in emails:
                break
        emails.add(email)
        district = rng.choices(district_ids, weights=district_weight)[0]
        signed_up = random_date(rng, dt.date(2023, 1, 1), dt.date(2026, 10, 31))
        customers.append((cid, f"{first} {last}", email, district, day_text(signed_up)))
    for cid in range(n_customers - n_twice + 1, n_customers + 1):
        _, name, email, district, _ = customers[rng.randrange(len(customers))]
        user, domain = email.split("@")
        email_again = ".".join(part.capitalize() for part in user.split(".")) + "@" + domain
        signed_up = random_date(rng, dt.date(2026, 6, 1), dt.date(2026, 10, 31))
        customers.append((cid, name, email_again, district, day_text(signed_up)))
    for c in customers:
        cust_district[c[0]] = c[3]
        cust_weight.append(rng.lognormvariate(0, 0.9))
    write_csv("customers.csv", ["customer_id", "full_name", "email", "district_id", "signed_up_on"],
              customers)

    # 3. Restaurants and their menus
    rng = random.Random(f"{seed}:restaurants")
    cuisines = list(CUISINES)
    names_left = {c: [f"{p} {core}" for p in PREFIXES for core in CUISINES[c][1]] for c in cuisines}
    for c in cuisines:
        rng.shuffle(names_left[c])
    restaurants, menu, rest_pop, rest_district, rest_items = [], [], [], {}, {}
    for rid in range(1, 1_201):
        cuisine = rng.choices(cuisines, weights=[CUISINES[c][0] for c in cuisines])[0]
        name = names_left[cuisine].pop()
        district = rng.choices(district_ids, weights=district_weight)[0]
        opened = random_date(rng, dt.date(2015, 1, 1), dt.date(2026, 9, 30))
        restaurants.append((rid, name, cuisine, district, day_text(opened)))
        rest_pop.append(rng.lognormvariate(0, 1.0))
        rest_district[rid] = district
        items = []
        for j, (item, base) in enumerate(CUISINES[cuisine][2]):
            item_id = (rid - 1) * 15 + j + 1
            price = round5(base * rng.uniform(0.85, 1.20))
            menu.append((item_id, rid, item, money(price)))
            items.append((item_id, price))
        rest_items[rid] = items
    write_csv("restaurants.csv", ["restaurant_id", "name", "cuisine", "district_id", "opened_on"],
              restaurants)
    write_csv("menu_items.csv", ["item_id", "restaurant_id", "name", "price_thb"], menu)

    # 4. Riders
    rng = random.Random(f"{seed}:riders")
    riders, rider_weight = [], []
    for rid in range(1, 601):
        first, last = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
        vehicle = rng.choices(["motorbike", "bicycle", "car"], weights=[92, 5, 3])[0]
        joined = random_date(rng, dt.date(2022, 1, 1), dt.date(2026, 10, 31))
        riders.append((rid, f"{first} {last}", vehicle, day_text(joined)))
        rider_weight.append(rng.uniform(0.5, 1.5))
    write_csv("riders.csv", ["rider_id", "full_name", "vehicle", "joined_on"], riders)

    # 5. One week of orders, with their items and payments
    customer_ids = [c[0] for c in customers]
    rider_ids = [r[0] for r in riders]
    restaurant_ids = [r[0] for r in restaurants]
    by_district = {d: ([], []) for d in district_ids}
    for rid, pop in zip(restaurant_ids, rest_pop):
        by_district[rest_district[rid]][0].append(rid)
        by_district[rest_district[rid]][1].append(pop)
    item_weight = [15 - j for j in range(15)]  # the first dishes on a menu sell best

    orders, order_items, payments = [], [], []
    order_id, payment_id = 100_000, 500_000
    for day_no in range(DAYS):
        day = FIRST_DAY + dt.timedelta(days=day_no)
        rng = random.Random(f"{seed}:orders:{day}")
        n = round(ORDERS_PER_DAY * DAY_FACTOR[day.weekday()] * rng.uniform(0.98, 1.02))
        start = dt.datetime.combine(day, dt.time())
        times = sorted(start + dt.timedelta(hours=h, seconds=rng.randrange(3600))
                       for h in rng.choices(range(24), weights=HOUR_WEIGHT, k=n))
        who = rng.choices(customer_ids, weights=cust_weight, k=n)
        for ordered_at, cid in zip(times, who):
            order_id += 1
            home = cust_district[cid]
            local_ids, local_pop = by_district[home]
            if local_ids and rng.random() < 0.65:
                rid = rng.choices(local_ids, weights=local_pop)[0]
            else:
                rid = rng.choices(restaurant_ids, weights=rest_pop)[0]
            if rest_district[rid] == home:
                fee = rng.choice([15, 20, 25])
            else:
                fee = rng.choice([25, 30, 35, 40, 45])
            if rng.random() < 0.12:
                fee = 0  # free-delivery promotion
            cancelled = rng.random() < 0.035
            rider = "" if cancelled else rng.choices(rider_ids, weights=rider_weight)[0]
            k = rng.choices([1, 2, 3, 4], weights=[45, 30, 17, 8])[0]
            chosen = set()
            while len(chosen) < k:
                chosen.add(rng.choices(range(15), weights=item_weight)[0])
            food = 0
            for j in sorted(chosen):
                item_id, price = rest_items[rid][j]
                qty = rng.choices([1, 2, 3], weights=[78, 18, 4])[0]
                order_items.append((order_id, item_id, qty, money(price)))
                food += qty * price
            status = "cancelled" if cancelled else "delivered"
            orders.append((order_id, cid, rid, rider, f"{ordered_at:%Y-%m-%d %H:%M:%S}", status, money(fee)))
            if not cancelled:
                payment_id += 1
                method = rng.choices(["promptpay", "card", "wallet", "cash"], weights=[42, 24, 20, 14])[0]
                wait = rng.randint(25 * 60, 55 * 60) if method == "cash" else rng.randint(10, 90)
                paid_at = ordered_at + dt.timedelta(seconds=wait)
                payments.append((payment_id, order_id, method, money(food + fee), f"{paid_at:%Y-%m-%d %H:%M:%S}"))
    write_csv("orders.csv", ["order_id", "customer_id", "restaurant_id", "rider_id", "ordered_at",
                             "status", "delivery_fee_thb"], orders)
    write_csv("order_items.csv", ["order_id", "item_id", "quantity", "unit_price_thb"], order_items)
    write_csv("payments.csv", ["payment_id", "order_id", "method", "amount_thb", "paid_at"], payments)

    # 6. Part E: 30 new orders from the morning of Monday 9 November.
    #    Order 17 in the file has a customer ID that is not in customers.csv.
    rng = random.Random(f"{seed}:new_orders")
    new_orders = []
    start = dt.datetime(2026, 11, 9, 7, 0)
    for i in range(1, 31):
        order_id += 1
        cid = 20_417 if i == 17 else rng.choice(customer_ids)
        rid = rng.choice(restaurant_ids)
        ordered_at = start + dt.timedelta(minutes=4 * i, seconds=rng.randrange(60))
        new_orders.append((order_id, cid, rid, rng.choice(rider_ids), f"{ordered_at:%Y-%m-%d %H:%M:%S}",
                           "delivered", money(rng.choice([15, 20, 25, 30]))))
    write_csv("new_orders.csv", ["order_id", "customer_id", "restaurant_id", "rider_id", "ordered_at",
                                 "status", "delivery_fee_thb"], new_orders)
    print(f"[make_data] done: {OUT} (seed {seed})")


if __name__ == "__main__":
    main()
