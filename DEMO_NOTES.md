# My seven-minute demonstration

I will rehearse this walkthrough with the final app. Before resetting demonstration data, I will back up `cafe_data.json`. My starting data should show two Croissants available so I can demonstrate an inventory limit. I am responsible for meeting the presentation timing and competition rules.

- **0:00–0:40:** I will introduce Rendezvous and the local café ordering problem. I will show Home and explain that Python/Flask handles requests, Jinja builds the pages, and CSS controls the appearance.
- **0:40–1:30:** I will open Help and show the instructions and connection to the assigned topic. I will ask “How much can I spend?”, then a question about budget and delivery together. I will also show the fallback for an unsupported question.
- **1:30–2:20:** I will browse Drinks and Food, show Cold Brew as sold out, and add two Croissants. I will explain the browser quantity limits and the server's stock checks.
- **2:20–3:10:** I will open Your Order, change a quantity, demonstrate removal, and add a Latte. I will enter CAFE10 and a short instruction, show the automatic total, and explain the manual Update total fallback and integer-cent calculations.
- **3:10–4:00:** I will select simulated delivery and show the $3.99 fee. I will set a $1 budget and attempt checkout to demonstrate the budget block. Then I will raise the limit enough to continue.
- **4:00–4:50:** I will place the demo order and show its number, time, instructions, fulfillment choice, and totals. I will refresh the receipt to show that it does not place another order, then return to the menu to show reduced inventory.
- **4:50–5:45:** I will open Sales Report, apply date and category filters, and compare quantity and revenue sorting. I will explain gross item revenue, full-order revenue, and low-stock information.
- **5:45–6:30:** I will show `app.py`, `logic.py`, and `data.py`. I will trace one request through validation and saving, pointing out a loop, conditional, function, list, dictionary, and named variable.
- **6:30–7:00:** I will show my test results, setup instructions, credits checklist, and AI disclosure. I will explain that this is an offline demonstration with no real payments or deliveries, and that a transactional database would be a future improvement.

## My practice answers to likely judge questions

1. **Why three Python files?** My routes handle web requests, my logic module handles decisions and calculations, and my data module reads and saves the menu and orders.
2. **Why store cents?** In my program, 459 means $4.59. Integer arithmetic avoids binary floating-point rounding surprises.
3. **How do you calculate tax?** My program applies 7% demonstration tax to the discounted subtotal and rounds half a cent upward using integer division.
4. **What data structures do you use?** My menu and orders are lists of dictionaries. My cart dictionary maps item ID strings to whole-number quantities.
5. **Where is a loop?** My search loops through menu items, and checkout loops through ordered items when subtracting stock.
6. **Where is a conditional?** My checkout checks whether the total exceeds the budget and returns an error if it does.
7. **Why validate on the server?** Browser restrictions can be bypassed, so my Python code checks format, quantity limits, current inventory, and budget again.
8. **What happens if stock changes?** My checkout reloads inventory and refuses an order if a requested quantity is no longer available.
9. **Why is receipt refresh safe?** My checkout saves the order and redirects to a GET URL that only reads the saved receipt.
10. **Does data survive restart?** My orders and inventory are saved in `cafe_data.json`. My session carts survive only if I keep the same secret key.
11. **How does the help box work?** My guide normalizes punctuation and case, scores whole-word and phrase matches, and returns up to three relevant topics. It suggests supported topics when nothing matches. It does not call an external AI service.
12. **How does the discount work?** My CAFE10 entry selects a 10% discount from a dictionary. It discounts items before tax and does not discount delivery.
13. **What does the category report mean?** My report selects orders containing that category. Summary revenue covers those complete orders, while item sales cover only matching items before discounts, tax, and fees.
14. **What are the limitations?** My project is a single-server local demo. A real business would need authentication, a transactional database, CSRF protection, and real payment and delivery systems.
15. **How was AI used?** I used AI assistance with code, documentation, and testing. My disclosure explains the scope. I am responsible for understanding and verifying the work before presenting it.
