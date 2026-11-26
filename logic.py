"""Menu search, cart validation, order totals, sales reports, and help rules."""
from datetime import date, datetime
import re
from data import load_data, save_data

DISCOUNTS = {"CAFE10": 10}
# Phrases handle everyday wording; keywords cover short questions.
FAQ = [
    {
        "keywords": {"budget", "budgets", "afford", "spend", "spending", "limit"},
        "phrases": {"how much can i spend", "spending limit", "stay under"},
        "answer": (
            "Set an optional budget in Your Order. The total includes tax and any delivery "
            "fee. Checkout blocks totals above your limit. Reduce quantities, remove an item, "
            "or choose free pickup to spend less."
        ),
    },
    {
        "keywords": {"delivery", "deliver", "delivered", "pickup", "collect", "collection", "fee", "fees"},
        "phrases": {"pick up", "take away", "takeaway", "bring it"},
        "answer": (
            "Pickup is free. Simulated delivery adds $3.99 after tax. Choose either option in "
            "Your Order; the total updates as you change it. No real deliveries are "
            "dispatched."
        ),
    },
    {
        "keywords": {"stock", "available", "availability", "unavailable", "sold", "left", "remaining", "quantity", "quantities"},
        "phrases": {"sells out", "sold out", "how many", "in stock", "what s available"},
        "answer": (
            "The menu shows current availability beside each item. Sold-out items cannot be "
            "added. You can order up to 10 of each item, within available stock. Checkout "
            "checks stock again before saving the order."
        ),
    },
    {
        "keywords": {"discount", "discounts", "code", "coupon", "coupons", "promo", "cafe10"},
        "phrases": {"save money", "promotion code"},
        "answer": (
            "Use CAFE10 in Your Order for 10% off the items subtotal, before tax. Delivery is "
            "not discounted. Leave the code blank if you do not want to use it."
        ),
    },
    {
        "keywords": {"receipt", "receipts", "history", "previous", "past"},
        "phrases": {"order history", "old order", "my orders", "order number"},
        "answer": (
            "Checkout saves an order number and receipt. Open Sales report & history, then "
            "select an order number to see it again. Refreshing a receipt never places "
            "another order."
        ),
    },
    {
        "keywords": {"allergy", "allergies", "allergic", "dietary", "instructions", "note", "notes"},
        "phrases": {"special request", "special instructions"},
        "answer": (
            "Add up to 300 characters of special instructions in Your Order. They are saved "
            "with your receipt. This is a demonstration; confirm allergies and dietary "
            "requirements directly with a real cafe."
        ),
    },
    {
        "keywords": {"tax", "taxes", "total", "totals", "price", "cost"},
        "phrases": {"how much is", "final amount"},
        "answer": (
            "The total starts with item prices, subtracts any CAFE10 discount, adds 7% "
            "demonstration tax, then adds $3.99 only for simulated delivery. Review the full "
            "breakdown in Your Order. Select Update total if it has not refreshed."
        ),
    },
    {
        "keywords": {"remove", "delete", "change", "edit", "update"},
        "phrases": {"change my order", "edit my order"},
        "answer": (
            "Before checkout, open Your Order to change quantities or remove items. Select "
            "Update after changing a quantity; setting it to 0 removes that item. Saved "
            "orders cannot be edited or cancelled in this demonstration."
        ),
    },
    {
        "keywords": {"start", "begin", "ordering"},
        "phrases": {"how to order", "how do i order", "place an order"},
        "answer": (
            "Browse the menu, add items, and open Your Order. Choose pickup or simulated "
            "delivery, check the total, then select Place demo order. Your receipt will be "
            "saved in order history. No payment is collected."
        ),
    },
]


def money(cents):
    """Format integer cents as a dollar string for templates; return text."""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}${cents // 100}.{cents % 100:02d}"


def find_item(menu, item_id):
    """Find an item by its submitted ID in a menu list; return item or None."""
    for item in menu:
        if str(item["id"]) == str(item_id):
            return item
    return None


def search_menu(menu, query):
    """Search menu names and categories using text; return matching items."""
    query = query.strip().lower()
    results = []
    for item in menu:
        searchable_text = f"{item['name']} {item['category']}".lower()
        if query in searchable_text:
            results.append(item)
    return results


def change_quantity(cart, menu, item_id, quantity_text, adding=False):
    """Validate a submitted quantity and change cart; return an error or None."""
    item = find_item(menu, item_id)
    if item is None:
        return "Choose an existing menu item."
    # Check length before int() so extremely long user input is harmless.
    if not re.fullmatch(r"[0-9]{1,2}", quantity_text):
        return "Quantity must be a whole number from 1 to 10 (0 removes an item when updating)."
    quantity = int(quantity_text)
    key = str(item["id"])
    if adding:
        if quantity == 0:
            return "Add at least 1 item."
        quantity += cart.get(key, 0)
    if quantity > 10:
        return "The limit is 10 per item."
    if quantity == 0:
        cart.pop(key, None)
        return None
    if item["stock"] == 0:
        return item["name"] + " is sold out."
    if quantity > item["stock"]:
        return "Only " + str(item["stock"]) + " " + item["name"] + " left."
    cart[key] = quantity
    return None


def get_cart_items(cart, menu):
    """Copy menu details into cart rows without changing the menu."""
    items = []
    for item in menu:
        quantity = cart.get(str(item["id"]), 0)
        if quantity > 0:
            entry = dict(item)
            entry["quantity"] = quantity
            items.append(entry)
    return items


def parse_settings(form):
    """Validate checkout settings from a form; return settings and an error."""
    fulfillment = form.get("fulfillment", "pickup")
    instructions = form.get("instructions", "").strip()
    code = form.get("discount_code", "").strip().upper()
    budget_text = form.get("budget", "").strip()
    settings = {
        "fulfillment": fulfillment,
        "instructions": instructions,
        "discount_code": code,
        "budget_text": budget_text,
        "budget": None,
    }
    if fulfillment not in ("pickup", "delivery"):
        return settings, "Choose pickup or delivery."
    if len(instructions) > 300:
        return settings, "Instructions must be 300 characters or fewer."
    if code and code not in DISCOUNTS:
        return settings, "Unknown discount code. Use CAFE10 or leave it blank."
    if budget_text:
        if not re.fullmatch(r"[0-9]{1,6}(\.[0-9]{1,2})?", budget_text):
            return settings, "Budget must be a nonnegative dollar amount with at most two decimals."
        parts = budget_text.split(".")
        cents = int(parts[0]) * 100
        if len(parts) == 2:
            cents += int(parts[1].ljust(2, "0"))
        settings["budget"] = cents
    return settings, None


def calculate_total(items, settings):
    """Calculate item subtotal, discount, 7% tax, fee, and total in cents."""
    subtotal = 0
    for item in items:
        subtotal += item["price"] * item["quantity"]
    percent = DISCOUNTS.get(settings.get("discount_code", ""), 0)
    # Add 50 before integer division to round half a cent upward.
    discount = (subtotal * percent + 50) // 100
    tax = ((subtotal - discount) * 7 + 50) // 100
    delivery_fee = 399 if settings.get("fulfillment") == "delivery" else 0
    return {
        "subtotal": subtotal,
        "discount": discount,
        "tax": tax,
        "delivery_fee": delivery_fee,
        "total": subtotal - discount + tax + delivery_fee,
    }


def place_order(cart, settings):
    """Recheck cart and budget, persist stock and order; return order and error."""
    state = load_data()
    if not cart:
        return None, "Your cart is empty. Add an item before checkout."
    for item_id, quantity in cart.items():
        item = find_item(state["menu"], item_id)
        if item is None or type(quantity) is not int or quantity < 1 or quantity > 10:
            return None, "Your cart contains an invalid item or quantity. Please update it."
        if quantity > item["stock"]:
            return None, item["name"] + " no longer has enough stock. Reduce or remove it."
    items = get_cart_items(cart, state["menu"])
    totals = calculate_total(items, settings)
    if settings["budget"] is not None and totals["total"] > settings["budget"]:
        return None, "Budget exceeded. Reduce quantities, remove an item, or choose pickup."
    order = {
        "number": len(state["orders"]) + 1,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "items": items,
        **totals,
        **settings,
    }
    for item in items:
        find_item(state["menu"], item["id"])["stock"] -= item["quantity"]
    state["orders"].append(order)
    try:
        save_data(state)
    except OSError:
        return None, "Could not save the order. Your cart is unchanged; please try again."
    return order, None


def answer_question(question):
    """Rank matching help topics and answer up to three parts of a question."""
    words = re.findall(r"[a-z0-9]+", question.lower().replace("’", "'"))
    word_set = set(words)
    normalized = " " + " ".join(words) + " "
    matches = []

    for topic in FAQ:
        score = len(word_set & topic["keywords"])
        for phrase in topic["phrases"]:
            if " " + phrase + " " in normalized:
                score += 3
        if score:
            matches.append((score, topic["answer"]))

    if not matches:
        return "Try asking about budget, delivery, stock, discount codes, receipts, instructions, or changing your order. You can also read the steps below."

    # A specific phrase outranks incidental words; ties keep the topic order.
    matches.sort(key=lambda match: match[0], reverse=True)
    return "\n\n".join(answer for score, answer in matches[:3])


def build_report(orders, menu, filters):
    """Filter orders by date/category and sort item sales; return report data/error."""
    start = filters.get("start", "")
    end = filters.get("end", "")
    category = filters.get("category", "")
    sort = filters.get("sort", "revenue")
    try:
        if start:
            date.fromisoformat(start)
        if end:
            date.fromisoformat(end)
    except ValueError:
        return None, "Use valid dates in YYYY-MM-DD format."
    if start and end and start > end:
        return None, "Start date must be on or before end date."
    if category not in ("", "Drinks", "Food") or sort not in ("revenue", "quantity"):
        return None, "Choose a listed category and sort option."
    selected = []
    sales = {}
    revenue = 0
    for order in orders:
        day = order["timestamp"][:10]
        if (start and day < start) or (end and day > end):
            continue
        matching = []
        for item in order["items"]:
            if category and item["category"] != category:
                continue
            matching.append(item)
            row = sales.setdefault(item["name"], {
                "name": item["name"],
                "quantity": 0,
                "revenue": 0,
            })
            row["quantity"] += item["quantity"]
            row["revenue"] += item["price"] * item["quantity"]
        if matching:
            selected.append(order)
            revenue += order["total"]
    rows = list(sales.values())
    if sort == "quantity":
        rows.sort(key=sales_quantity, reverse=True)
    else:
        rows.sort(key=sales_revenue, reverse=True)
    best = None
    if rows:
        best = max(rows, key=sales_quantity)
    low_stock = []
    for item in menu:
        if item["stock"] <= 5 and (not category or item["category"] == category):
            low_stock.append(item)
    report = {
        "orders": selected,
        "revenue": revenue,
        "sales": rows,
        "best": best,
        "low_stock": low_stock,
    }
    return report, None


def sales_quantity(row):
    """Read a sales row dictionary and return its quantity for sorting."""
    return row["quantity"]


def sales_revenue(row):
    """Read a sales row dictionary and return its gross cents for sorting."""
    return row["revenue"]
