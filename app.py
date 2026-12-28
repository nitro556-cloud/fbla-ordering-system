"""Flask routes for the Rendezvous café ordering demonstration."""
import os
import secrets

from flask import (
    Flask,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from data import load_data
from logic import (
    answer_question,
    build_report,
    calculate_total,
    change_quantity,
    find_item,
    get_cart_items,
    money,
    parse_settings,
    place_order,
    search_menu,
)

app = Flask(__name__)
# Set a stable key in the environment to keep carts valid across restarts.
app.secret_key = os.environ.get("CAFE_SECRET_KEY") or secrets.token_hex(32)
app.config["MAX_CONTENT_LENGTH"] = 16384
app.jinja_env.filters["money"] = money


@app.route("/")
def home():
    """Show the café home page and ordering guide."""
    return render_template("index.html")


@app.route("/menu")
def menu_page():
    """Show menu items matching the search and category filters."""
    query = request.args.get("q", "")
    category = request.args.get("category", "")
    if category not in ("", "Drinks", "Food"):
        category = ""

    menu = search_menu(load_data()["menu"], query)
    if category:
        menu = [item for item in menu if item["category"] == category]

    return render_template("menu.html", menu=menu, query=query, category=category)


@app.route("/add-to-cart", methods=["POST"])
def add_to_cart():
    """Add a quantity after checking the item, per-item limit, and stock."""
    cart = session.get("cart", {})
    menu = load_data()["menu"]
    item_id = request.form.get("item_id", "")
    quantity = request.form.get("quantity", "")
    error = change_quantity(cart, menu, item_id, quantity, adding=True)
    session["cart"] = cart

    if error:
        flash(error, "error")
    else:
        item = find_item(menu, item_id)
        flash(f"Added {int(quantity)} × {item['name']} to your order.", "success")

    return redirect(
        url_for(
            "menu_page",
            q=request.form.get("q", ""),
            category=request.form.get("category", ""),
        )
    )


@app.route("/cart")
def cart_page():
    """Show cart items, saved choices, and the current total."""
    settings = session.get("settings") or parse_settings({})[0]
    items = get_cart_items(session.get("cart", {}), load_data()["menu"])
    return render_template(
        "cart.html",
        cart_items=items,
        settings=settings,
        totals=calculate_total(items, settings),
    )


@app.route("/cart-preview", methods=["POST"])
def cart_preview():
    """Calculate a preview without saving choices, inventory, or an order."""
    settings, error = parse_settings(request.form)
    items = get_cart_items(session.get("cart", {}), load_data()["menu"])
    totals = None if error else calculate_total(items, settings)
    preview = render_template(
        "_order_preview.html",
        totals=totals,
        settings=settings,
        preview_error=error,
    )
    status = 400 if error else 200
    return jsonify(preview_html=preview, error=error), status


@app.route("/update-cart", methods=["POST"])
def update_cart():
    """Replace an item's quantity; zero removes it from the cart."""
    cart = session.get("cart", {})
    error = change_quantity(
        cart,
        load_data()["menu"],
        request.form.get("item_id", ""),
        request.form.get("quantity", ""),
    )
    session["cart"] = cart
    flash(error or "Quantity updated.", "error" if error else "success")
    return redirect(url_for("cart_page"))


@app.route("/remove-from-cart", methods=["POST"])
def remove_from_cart():
    """Remove a cart item and confirm the result."""
    cart = session.get("cart", {})
    item_id = request.form.get("item_id", "")
    if item_id in cart:
        cart.pop(item_id)
        flash("Item removed.")
    else:
        flash("Choose an item in your cart to remove.", "error")
    session["cart"] = cart
    return redirect(url_for("cart_page"))


@app.route("/checkout", methods=["POST"])
@app.route("/cart-settings", methods=["POST"], endpoint="save_settings")
def checkout():
    """Save checkout choices, or use them to place an order."""
    settings, error = parse_settings(request.form)
    if error:
        flash(error, "error")
        items = get_cart_items(session.get("cart", {}), load_data()["menu"])
        return render_template(
            "cart.html",
            cart_items=items,
            settings=settings,
            totals=None,
        ), 400

    session["settings"] = settings
    if request.path == "/cart-settings":
        flash("Settings saved. Review your updated total below.")
        return redirect(url_for("cart_page"))

    order, error = place_order(session.get("cart", {}), settings)
    if error:
        flash(error, "error")
        return redirect(url_for("cart_page"))

    session["cart"] = {}
    session.pop("settings", None)
    return redirect(url_for("receipt_page", number=order["number"]))


@app.route("/receipt/<int:number>")
def receipt_page(number):
    """Read a saved receipt without submitting another order."""
    for order in load_data()["orders"]:
        if order["number"] == number:
            return render_template("receipt.html", order=order)
    abort(404)


@app.route("/receipt")
def old_receipt():
    """Keep the legacy receipt link pointing to order history."""
    return redirect(url_for("report_page"))


@app.route("/report")
def report_page():
    """Show sales matching the selected dates, category, and sort order."""
    state = load_data()
    report, error = build_report(state["orders"], state["menu"], request.args)
    status = 400 if error else 200
    return render_template(
        "report.html",
        report=report,
        error=error,
        filters=request.args,
    ), status


@app.route("/help", methods=["GET", "POST"])
@app.route("/contact", methods=["GET", "POST"])
def contact_page():
    """Show ordering instructions and answer submitted help questions."""
    question = request.form.get("question", "")[:300]
    answer = answer_question(question) if request.method == "POST" else ""
    return render_template("contact.html", question=question, answer=answer)


@app.route("/story")
def story_page():
    """Show the story behind the Rendezvous project."""
    return render_template("story.html")


if __name__ == "__main__":
    app.run(debug=False, port=5001)
