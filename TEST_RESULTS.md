# Test results — November 26, 2026

My automated test command: `.venv/bin/python -m unittest -v test_app`

My current project result: **19 tests passed, 0 failures, 0 errors**. My tests use Flask's test client and isolated temporary JSON files, leaving demonstration orders and inventory untouched. JavaScript syntax is checked with `node --check static/ordering.js`.

| Requested behavior | Result |
| --- | --- |
| Empty-cart checkout | Passed; no order saved |
| Sold-out item and quantity above stock | Passed |
| Zero, negative, decimal, huge, nonnumeric quantities | Passed; invalid additions rejected; zero update removes |
| Missing/invalid item fields and removal | Passed; friendly feedback, no crash |
| Per-item limit and accumulated additions | Passed; maximum 10 |
| Budget exceeded, malformed budget, exact budget | Passed |
| Pickup versus delivery | Passed; $4.91 pickup, $8.90 delivery for one Latte |
| Valid/invalid discount | Passed; discounted delivery Latte is $8.41 |
| Instructions and fulfillment validation | Passed; instructions saved, >300 characters rejected |
| Stock rechecked after another customer purchases | Passed |
| Stock decreases and survives restart | Passed; a fresh Python process reads saved stock and orders |
| Receipt refresh | Passed; unchanged receipt, no additional order |
| Report date/category filters and sorting | Passed; tested distinct quantity/revenue rankings, inclusive dates, invalid dates |
| Every main navigation destination and static asset | Passed; all return 200 |
| Help phrasing and fallback | Passed; availability, budgets, pickup, receipts, editing, getting started, multi-topic questions, fallback, and HTML escaping |
| Live total preview | Passed; current discounts, fulfillment fees, budget remaining, and invalid settings; no settings, orders, or inventory are saved |
| Help discovery and topic explanation | Passed; direct Help navigation, suggested questions, and home-page ordering instructions |
| Settings preview and rendered checkout actions | Passed |
| Storage write failure | Passed; cart retained and stock unchanged |

My AI-assisted browser verification used headless Chrome and passed automatic delivery, discount, and budget updates; invalid-input feedback; rapid edits; simulated network failure followed by the manual Update total fallback; suggested-question submission; and Space/Escape navigation controls. Home, menu, populated cart, help, and reports were checked at 320, 390, 768, and 1440 pixels (20 page/viewport combinations), with no document overflow, broken images, or uncaught browser exceptions. Mobile home/cart/help screenshots were visually reviewed. My browser-check setup used a separate temporary data file, leaving my demonstration orders untouched. My recorded checks do not cover physical devices or other browsers. HTTP tests verify rendered content and business outcomes; they do not establish visual usability by themselves. My app is intended for one local server process; concurrent multi-worker storage remains outside its documented scope.


My CSS follow-up recorded 44 passing page/viewport combinations at 11 widths, including 640/641px and 760/768px breakpoint boundaries. Tablet screenshots were inspected for headline wrapping, category alignment, and checkout column width. The 19-test suite and JavaScript syntax checks also passed after the layout corrections.
