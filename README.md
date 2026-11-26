# Rendezvous Cafe

My project, Rendezvous Cafe, is a Python + Flask + Jinja local-business digital ordering demonstration for FBLA Introduction to Programming, 2026–27. Plain CSS supplies the café appearance. Local JavaScript adds quantity buttons and automatic total previews. All ordering forms also work without JavaScript, and no external online service is required after installation. I set my café concept in Cumming, Georgia. My application is a simulation, with no payments or real fulfillment.

## Install and run

To run my project locally:

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create an environment: `python3 -m venv .venv` (Windows: `py -m venv .venv`).
4. Activate it: macOS/Linux `source .venv/bin/activate`; Windows `.venv\Scripts\activate`.
5. Install the only direct dependency: `python -m pip install -r requirements.txt`. This setup step needs internet unless Flask is already installed or supplied offline.
6. Run `python app.py`.
7. Visit `http://127.0.0.1:5001`. After installation the program works offline. Stop with Ctrl+C.

Optional: set environment variable `CAFE_SECRET_KEY` to a private random string before starting to keep signed browser carts valid across restarts. Otherwise a random temporary key is generated at launch; saved orders and stock still survive restarts. Debug mode is off.

## Features and topic mapping

My application addresses the assigned topic in these ways:

- Browse and search lists of product dictionaries by name/category. Sold-out labels and available stock explain limits.
- Manage session cart quantities (1–10 each; update to 0 or remove). Server checks both whole-number format and meaningful limits even if browser checks are bypassed.
- Save pickup/delivery settings, a 300-character instructions note, optional budget, and CAFE10 discount. Totals refresh automatically as these choices change. Update total remains available as a manual fallback. Checkout always validates the form's current values.
- Integer cents avoid floating-point money errors. CAFE10 subtracts 10% of subtotal, then 7% demonstration tax applies to discounted items. Delivery adds 399 cents after tax. Percentage results round half a cent upward. These are project rules, not a claim about Georgia tax law.
- Checkout checks stock again, blocks overspending, subtracts inventory, and stores one JSON snapshot containing order details and stock. POST redirects to a numbered receipt so refresh cannot submit a purchase.
- Sales Report filters inclusive dates and category, sorts item sales by gross revenue or quantity, identifies the best seller by quantity, and lists current stock of 5 or fewer.
- Category filtering selects matching orders. Summary revenue is their complete checkout totals. Item revenue covers only matching items, before discount/tax/fees; labels explain this distinction.
- Help & Contact contains instructions, the event-topic explanation, and offline help that ranks keyword and phrase matches, answers up to three matching topics, and suggests supported topics when no match is found. The Our Story page explains my café concept without invented business claims.

## Project structure

I organize my project into these files:

- `app.py`: Flask routes, forms, session access, template responses.
- `logic.py`: validation, search, quantities, cents totals, checkout, report analysis, FAQ rules.
- `data.py`: starting menu dictionaries and JSON read/write functions.
- `templates/base.html`: shared navigation and feedback; other templates supply page content. `_totals.html` shares cost labels; `_order_preview.html` shares total and budget feedback between ordinary page loads and live previews.
- `static/`: existing CSS/photos plus `features.css` for new controls. Font imports removed for offline operation; system serif/sans-serif fonts are used.
- `static/ordering.js`: quantity controls, automatic total previews, unsaved-quantity feedback, and navigation keyboard handling. The root `script.js` is a legacy file and is not loaded.
- `cafe_data.json`: created on the first successful order, never required for first launch. Keep this file to preserve sales and inventory. Back it up before changing it. Invalid JSON raises an error instead of silently resetting history.
- `test_app.py`: standard-library unittest + Flask test client; isolated temporary data.
- `DEMO_NOTES.md`, `AI_Use.md`, `TEST_RESULTS.md`: presentation preparation, disclosure, validation evidence.
- `IMAGE_CREDITS.md`: per-file image-source status and credits still needed.
- `COMPLETE_UPDATED_FILES.md`: historical source snapshots; use the actual project files for current code.

Run tests with `python -m unittest -v test_app`. Tests never consume real demo stock. To deliberately reset the demonstration, stop the app and move `cafe_data.json` to a backup location before restarting.

## Libraries, Templates & Credits

- Flask 3.1.2: https://flask.palletsprojects.com/ (BSD-3-Clause), only direct dependency.
- Flask's installed dependencies: Werkzeug (HTTP utilities), Jinja2 (templates), MarkupSafe (escaping), itsdangerous (signed sessions), Click (CLI), Blinker (signals). Their versions are resolved by Flask's package metadata; see `python -m pip freeze` for the installed set. Standard Python modules include json, pathlib, datetime, re, os, secrets, tempfile, and unittest.
- My repository contains the café identity, HTML/CSS, and image files. I used AI assistance to revise the templates and other parts of the project, as documented in AI_Use.md. These revisions did not add an external HTML template.
- I found my nine product photos on Pexels and my hero image through Google Images. I still need to document the exact photo pages, creators, hero permission, and logo origin. I track each file in `IMAGE_CREDITS.md`. I do not treat Google as the image creator. I also need to credit any external CSS, tutorial, or template sources I used.
- An earlier version of my CSS named Fraunces, Inter, and Montserrat through Google Fonts. The current heading stack is Iowan Old Style, Palatino Linotype, Book Antiqua, Palatino, then serif. The body stack is Avenir Next, Avenir, Segoe UI, then sans-serif. No external font requests or font files are bundled. If font files are later added, record their source and license here.

## Known limitations

My current version is a single-process local classroom demo. My JSON storage has no multi-worker locking or database transactions. Run one server; simultaneous checkout is outside the supported demo. Reports and numbered receipts have no authentication and are visible to anyone who can access the local server. There is no CSRF protection, payment gateway, address collection, delivery dispatch, refund/cancellation flow, or inventory restocking screen. Delivery is a fee simulation only. Do not enter real personal information. Budget and checkout validation are server-side. Automatic previews only calculate: they do not save settings, reduce stock, or place orders. Use Update total to save choices or recover if automatic refresh fails. Help ranks whole-word and phrase matches; it is rule-based and may misunderstand unsupported questions. Timestamp uses the computer's local time; dates in reports use that same clock. Inventory and price administration require editing data while stopped. I still need to confirm the official event requirements and complete my asset credits. My implementation and test results do not guarantee an FBLA score.
