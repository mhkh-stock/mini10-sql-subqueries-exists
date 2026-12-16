# Mini #10 — SQL Subqueries & EXISTS Pack: Full Documentation

I am Muhammad Hashir. I built this project to show subqueries in plain SQL. Each query
answers one business question about a small shop. Each query also shows one way a subquery
can be used.

All data in this project is SAMPLE / DEMO data. The shop is fictional. The people are
fictional. The orders are fictional. I do not claim any of it as real client data or real
business data.

## 1. Overview

This is a small, self-contained SQL project. It has one demo database and ten query files.
It is the third pack in my entry-level SQL series. Mini #1 covered window functions. Mini #3
covered CTEs and joins. This pack covers subqueries.

The patterns in the ten files are:

- A scalar subquery in `WHERE`. It returns one value.
- A correlated subquery. It refers to the outer row.
- `NOT EXISTS` as an anti-join. It finds rows with no match.
- `NOT EXISTS` twice. It answers "for all" questions.
- A subquery that computes a threshold, then filters on it.
- A derived table in `FROM`.

Two files also use window functions inside their CTEs. Query 05 uses `ROW_NUMBER`. Query 09
uses `ROW_NUMBER` and `COUNT(*) OVER ()`. Query 10 uses a recursive CTE and `LAG`. I
describe each file as it really is in section 7. I also note in section 12 where a file
header or the README names a pattern that the final code no longer uses.

The readers I had in mind are three. First, a hiring manager who wants to see clean,
runnable SQL. Second, a small shop owner who wants to know what questions this kind of SQL
can answer. Third, a learner who wants one clear example of each pattern, with the result
saved next to the query.

There is no dashboard and no app. The deliverable is the SQL itself. There is a saved output
file for every query. There is also one Python script. It rebuilds the database, runs all
ten queries, writes the outputs, and checks every headline number.

The shop is the same shop as Mini #1 and Mini #3. I invented no new rows for this pack. The
totals therefore reconcile across all three packs. Total revenue is PKR 346,800 in each one.

## 2. Business problem

A shop's order data sits in tables. The owner asks questions that compare a row with a value
computed from other rows. For example:

- Which customers placed an order above the average order value?
- Which catalogue items have never sold?
- Which orders beat their own customer's average order?
- Who bought from every product category?
- What is the top-earning product in each category?
- Who has not ordered in the last 90 days?
- Which orders beat their own month's average?
- Which products are priced above their category average?
- Whose total spend beats the median customer?
- How did revenue change month to month?

A plain `GROUP BY` cannot answer these on its own. The average, the median, and the "no
matching row" test all need a second query inside the first one. That is what a subquery is.

The hard part is choosing the right shape. One global average needs a scalar subquery. An
average per customer needs a correlated subquery. "Never sold" needs `NOT EXISTS`, which is
also safe when the tested column can hold NULLs, unlike `NOT IN`. "Every category" has no
direct SQL keyword. It needs `NOT EXISTS` twice, said as a double negative.

So the problem I set myself was simple. Take one small shop dataset. Answer all ten
questions in readable SQL. Name the pattern in each file. Prove every number.

## 3. What it delivers

The project delivers ten runnable queries, ten saved outputs, one summary file, and one
verification script. The headline numbers, all verified from the code and the data, are:

- 12 customers, 9 products, 32 orders, and 52 order lines.
- 81 units sold in total.
- 10 customers placed orders. 2 customers never ordered.
- 8 products sold. 1 product never sold.
- Total revenue of PKR 346,800 for January to June 2026.
- Average order value of PKR 10,837.50. That is 346,800 / 32.
- The smallest order is PKR 2,400. The largest is PKR 20,400.
- Monthly revenue from PKR 37,100 in January to PKR 94,200 in June. The six months sum to
  PKR 346,800.
- All 10 ordering customers have at least one order above the average. There are 16 such
  orders in total.
- The never-sold product is the Bluetooth Speaker, list price PKR 6,500, in Electronics.
- 14 orders beat their own customer's average order.
- 5 customers bought from all 4 categories.
- The top product in each category: Office Chair at PKR 72,000 (Furniture), Dinner Set 24pc
  at PKR 58,000 (Kitchen), Mechanical Keyboard at PKR 51,000 (Electronics), and Notebook Set
  at PKR 31,200 (Stationery). Together they earn PKR 212,200.
- 2 customers have no order in the last 90 days of the data. Both never ordered at all. No
  existing buyer has gone quiet.
- 14 orders beat their own month's average order.
- 4 products are priced above their category average list price.
- The median customer spend is PKR 34,450. 5 customers beat it. Their combined spend is PKR
  219,600.
- Revenue grew every month except March. March fell 39.00% to PKR 30,500. June is the peak
  at PKR 94,200, up 29.22% on May.

Every number above is checked by `run_queries.py` on every run, or I recomputed it directly
from the built database.

## 4. Data

The data is SAMPLE / DEMO data only. It lives in two files. `data/schema.sql` creates the
tables. `data/seed.sql` inserts the rows. `data/README.md` is the data dictionary. The built
database, `data/demo.db`, is not uploaded to GitHub. The `.gitignore` file excludes `*.db`.
Anyone can rebuild it with one command, as section 10 explains.

The dataset is the same shop as Mini #1 and Mini #3. The seed file says so in its header.
Customers 11 and 12 never ordered. Product 9 never sold. Those rows change no revenue total.
They are what make queries 02 and 06 interesting.

### customers — 12 rows

Columns: `customer_id`, `name`, `city`, `signup_date`.

- IDs run from 1 to 12.
- Cities: Lahore, Karachi, Islamabad, Faisalabad, Multan, Peshawar, and Quetta. That is 7
  distinct cities.
- Signup dates run from 2025-11-02 to 2026-05-19.
- Customers 1 to 10 placed orders. Ayesha Khan, Bilal Ahmed, and Fatima Noor placed 4 orders
  each. Usman Tariq, Zainab Ali, Hassan Raza, Maryam Iqbal, Omar Sheikh, and Sana Malik
  placed 3 orders each. Ali Nawaz placed 2 orders.
- Customer 11, Hira Shah of Peshawar, never ordered.
- Customer 12, Danish Iqbal of Quetta, never ordered.

### products — 9 rows

Columns: `product_id`, `name`, `category`, `unit_price`. The price is the PKR list price.

- IDs run from 1 to 9.
- There are 4 categories.
- Electronics has 4 products. Prices run from PKR 2,500 to PKR 8,500. The average list price
  is PKR 5,500.
- Furniture has 2 products. Prices are PKR 4,200 and PKR 18,000. The average list price is
  PKR 11,100.
- Kitchen has 2 products. Prices are PKR 3,200 and PKR 14,500. The average list price is PKR
  8,850.
- Stationery has 1 product, the Notebook Set at PKR 1,200. Its category average is therefore
  PKR 1,200 itself.
- Product 9, the Bluetooth Speaker at PKR 6,500, never appears in `order_items`.

### orders — 32 rows

Columns: `order_id`, `customer_id`, `order_date`.

- IDs run from 1 to 32.
- Dates run from 2026-01-08 to 2026-06-28.
- Orders per month: January 5, February 6, March 4, April 5, May 5, June 7. That sums to 32.
- 10 distinct customers appear in this table.

### order_items — 52 rows

Columns: `order_item_id`, `order_id`, `product_id`, `quantity`, `unit_price_at_sale`.

- IDs run from 1 to 52.
- Quantity runs from 1 to 5 per line. Total units sold are 81.
- 8 distinct products appear. Only the Bluetooth Speaker is missing.
- `unit_price_at_sale` is the PKR price actually charged. In this seed data it equals the
  list price on all 52 lines. I checked that directly. The column still matters, because
  every revenue figure uses the sale price, not the list price.
- Line revenue is `quantity * unit_price_at_sale`. The sum over all 52 lines is PKR 346,800.

### Totals that must reconcile

- 32 orders, 52 lines, PKR 346,800.
- Average order value PKR 10,837.50.
- Median spend over the 10 ordering customers: PKR 34,450.
- Monthly revenue: January 37,100, February 50,000, March 30,500, April 62,100, May 72,900,
  June 94,200.

## 5. Architecture / pipeline

The pipeline has four stages. It is deliberately small.

1. Build. `run_queries.py` deletes any old `data/demo.db`. It then runs `data/schema.sql`
   and `data/seed.sql` on a fresh SQLite database. The schema file starts with `PRAGMA
   foreign_keys = ON`. It drops the four tables if they exist, in child-first order, then
   creates them.
2. Run. The script finds every file in `sql/` in sorted order. It executes each one against
   the database. There are ten files, numbered 01 to 10.
3. Write. For each query, the script writes one text file in `outputs/`. The first line is
   the column names joined by " | ". Each following line is one result row in the same
   format. It then regenerates `outputs/SUMMARY.md` from the results of that run.
4. Check. The script runs 45 checks. Each check prints PASS or FAIL. If any check fails, the
   script exits with code 1. If all pass, it prints "all checks passed" and exits 0.

There are no third-party packages. The script uses only the Python standard library:
`sqlite3`, `sys`, and `pathlib`. The README says the pack was verified on SQLite 3.45.1. I
re-ran it on Python 3.12.3 with SQLite 3.45.1 and all 45 checks passed.

One detail matters for reading the outputs. The script writes Python values as text. A SQL
NULL therefore appears as the word `None` in the text files. Query 06 shows `None` for the
last order date of a customer who never ordered. Query 10 shows `None` for January's
previous month, change, and change percent. That is a display choice in the writer, not a
value in the data.

## 6. Database design

The schema is a simple star around orders. Four tables:

- `customers`: `customer_id` is the primary key. `name`, `city`, and `signup_date` are `TEXT
  NOT NULL`. Dates are stored as ISO text, `YYYY-MM-DD`.
- `products`: `product_id` is the primary key. `name` and `category` are `TEXT NOT NULL`.
  `unit_price` is `INTEGER NOT NULL` with a check that it is above 0.
- `orders`: `order_id` is the primary key. `customer_id` is `INTEGER NOT NULL` and
  references `customers`. `order_date` is ISO text, `NOT NULL`.
- `order_items`: `order_item_id` is the primary key. `order_id` references `orders`.
  `product_id` references `products`. `quantity` and `unit_price_at_sale` are integers with
  checks that both are above 0.

Design choices I made on purpose:

- Money is stored as whole PKR integers. There are no paisa amounts in this dataset.
  Averages and percents are computed in the queries and rounded there.
- Dates are ISO text. SQLite date functions such as `date()` and `strftime()` work on that
  format directly. Sorting text dates also sorts them in date order.
- The sale price sits on the order line, not only on the product. Revenue therefore uses the
  price charged at the time of sale. In this seed the two prices are always equal, but the
  design does not depend on that.
- There is no separate categories table. Category is a text column on `products`. Query 04
  reads the category list from `products` itself, so it still works if a fifth category is
  added.
- There are no extra indexes. With 12, 9, 32, and 52 rows, indexes would add nothing. The
  queries are written for clarity, not for speed on large tables.

I also ran a foreign key check on the built database. `PRAGMA foreign_key_check` returns no
rows. Every order points at a real customer. Every line points at a real order and a real
product.

## 7. Transformation & analysis logic

Every query computes order totals the same way. An order total is `SUM(quantity *
unit_price_at_sale)` grouped by `order_id`. Queries 01, 03, 07, and 09 build that as a CTE
named `order_totals` first. This keeps the grain right. Lines are totalled before they are
joined to customers or months, so no join can inflate a total.

### Query 01 — customers above the average order

File: `sql/01_customers_above_avg_order.sql`. Pattern: scalar subquery in `WHERE`.

The subquery `(SELECT AVG(order_total) FROM order_totals)` returns one value, PKR 10,837.50.
The outer query keeps orders above that bar, groups by customer, and counts how many above-
average orders each customer has. It also shows each customer's biggest order.

Result: 10 rows. Every ordering customer clears the bar at least once. Between them they
have 16 above-average orders. Ayesha Khan has 4, the most. The single biggest order is Usman
Tariq's PKR 20,400. The two never-ordered customers do not appear, because they have no
order to compare. That is correct, and it is also the finding: this shop has no buyer whose
every order is small.

### Query 02 — products never sold

File: `sql/02_products_never_sold.sql`. Pattern: `NOT EXISTS` anti-join.

For each product, the subquery looks for a matching row in `order_items`. `NOT EXISTS` keeps
only products with no match. The file header notes why I prefer this over `NOT IN`: `NOT
EXISTS` stays correct when the tested column can hold NULLs.

Result: 1 row. The Bluetooth Speaker, Electronics, PKR 6,500. This agrees with Mini #3 query
02, which found the same product with a `LEFT JOIN`.

### Query 03 — orders above their customer's average

File: `sql/03_orders_above_customer_avg.sql`. Pattern: correlated subquery, used in both
`SELECT` and `WHERE`.

The subquery refers to `o.customer_id` from the outer row. So it runs once per order, each
time for that order's customer. "Above average" means something different for each person.
Ayesha Khan's average order is PKR 14,175. Ali Nawaz's is PKR 9,050. One global average
could not express that.

The same correlated subquery appears twice. In `SELECT` it is rounded to two decimals and
shown as `customer_avg_pkr`. In `WHERE` it is the filter. I wrote it twice so the file stays
plain and readable without another CTE layer.

Result: 14 orders. The biggest is order 11, Usman Tariq, 2026-04-18, PKR 20,400 against his
average of PKR 11,600. The smallest in the list is Zainab Ali's order 12 at PKR 9,600
against her average of PKR 8,466.67. Note that PKR 9,600 is below the global average of PKR
10,837.50. It still counts here, because the comparison is against her own average.

### Query 04 — customers who bought from every category

File: `sql/04_customers_all_categories.sql`. Pattern: `NOT EXISTS` twice, the "for all"
pattern.

SQL has no "for all" keyword. So the query says it as a double negative. There is no
category for which there is no order by this customer. The category list comes from a
derived table, `(SELECT DISTINCT category FROM products)`. A scalar correlated subquery in
`SELECT` also counts how many categories each customer bought, so the answer shows its own
proof: 4.

Result: 5 rows. Ayesha Khan, Usman Tariq, Hassan Raza, Omar Sheikh, and Sana Malik. Each
bought from all 4 categories. `run_queries.py` re-checks this with a plain `GROUP BY` count
of distinct categories. Both methods name the same 5 customers.

### Query 05 — top product per category

File: `sql/05_top_product_per_category.sql`. Pattern as coded: a revenue CTE, then
`ROW_NUMBER` per category.

The first CTE totals revenue per product. It uses a `LEFT JOIN` from `products`, with
`COALESCE(..., 0)`. So a product with no sales still appears, with revenue 0. The second CTE
ranks products inside each category by revenue, highest first. Ties break by `product_id`,
lowest first. The outer query keeps rank 1 in each category.

Result: 4 rows, one per category. Office Chair PKR 72,000 (Furniture). Dinner Set 24pc PKR
58,000 (Kitchen). Mechanical Keyboard PKR 51,000 (Electronics). Notebook Set PKR 31,200
(Stationery). The four winners sum to PKR 212,200.

I must be plain about one thing. The file header and the README call this a "correlated MAX
subquery" and say ties would return both products. The code as it stands does neither. It
uses `ROW_NUMBER`, and a tie returns exactly one product, the lower `product_id`. There are
no ties in this data, so the answer is the same either way. Section 12 records this for
correction.

The `LEFT JOIN` design does give one real benefit. If a whole new category has no sales at
all, its product still appears as the category winner with revenue 0. A check in
`run_queries.py` proves this on a modified copy of the data.

### Query 06 — no orders in the last 90 days

File: `sql/06_customers_no_orders_last_90_days.sql`. Pattern: `NOT EXISTS` with a date
window.

The window ends on the latest order date in the data, 2026-06-28. The start is computed
inside the query: `date((SELECT MAX(order_date) FROM orders), '-90 days')`. That gives
2026-03-30. A customer is listed when no order of theirs falls on or after that date.

Two extra columns separate the cases. `ever_ordered` is 1 or 0, from an `EXISTS` test.
`last_order_date` is a scalar subquery for the customer's latest order.

Result: 2 rows. Hira Shah and Danish Iqbal. Both have `ever_ordered` 0 and no last order
date. So both never ordered at all. No existing buyer has gone quiet. Every buyer ordered
inside the 90-day window. These are the same two customers as Mini #3 query 01's never-
ordered pair.

### Query 07 — orders above their month's average

File: `sql/07_orders_above_month_avg.sql`. Pattern: correlated subquery on time.

This is the same shape as query 03. The correlation is on the month instead of the person.
The subquery matches months with `strftime('%Y-%m', ...)`. Each order is judged against its
own month's average order value. The average is shown in `SELECT` and used as the filter in
`WHERE`, as in query 03.

The month averages are: January PKR 7,420. February PKR 8,333.33. March PKR 7,625. April PKR
12,420. May PKR 14,580. June PKR 13,457.14. So a PKR 9,600 order counts as big in February.
The same order would be small in May. A global average would misjudge both.

Result: 14 orders, listed in date order. They run from Ayesha Khan's PKR 11,800 on
2026-01-08 to her fellow June orders, ending with Maryam Iqbal's PKR 18,000 on 2026-06-28.

### Query 08 — products above their category average price

File: `sql/08_products_above_category_avg_price.sql`. Pattern: scalar subquery in `WHERE`,
correlated on category.

For each product, the subquery averages `unit_price` over that product's own category. The
product is kept when its list price is above that average. The average is also shown in
`SELECT`, rounded to two decimals.

Note what this query uses. It uses the catalogue list price. It does not use what customers
actually paid. The file header says so. In this seed the two are equal on every line, but
the question here is about the price list, not about revenue.

Result: 4 rows. Mechanical Keyboard PKR 8,500 against an Electronics average of PKR 5,500.
Bluetooth Speaker PKR 6,500 against the same average. Office Chair PKR 18,000 against a
Furniture average of PKR 11,100. Dinner Set 24pc PKR 14,500 against a Kitchen average of PKR
8,850. Stationery has no row. Its only product equals its category average, and the test is
strictly above. The Desk Lamp at PKR 4,200 is below the Furniture average, so it does not
appear either.

One point worth seeing: the Bluetooth Speaker appears here and in query 02. It is priced
above its category average, and it has never sold. The two answers together raise a fair
question about its price. The data alone cannot prove the price is the cause. I state it
only as a question the numbers suggest.

### Query 09 — customers above the median spend

File: `sql/09_customers_above_median_spend.sql`. Pattern: subquery as a threshold in
`WHERE`.

The query builds customer totals in a CTE. It then ranks those totals with `ROW_NUMBER` and
counts them with `COUNT(*) OVER ()`. The median CTE averages the middle row, or the two
middle rows when the count is even. The outer query keeps customers whose total is above
`(SELECT median_spend FROM median_calc)`. The median is also shown on every row.

The median is taken over the 10 customers who ordered. The two never-ordered customers, at
PKR 0, are excluded on purpose. The question is "beats the median buyer", not "beats the
median signup". The 10 totals, sorted, are 18,100, 23,600, 25,400, 26,000, 34,100, 34,800,
37,400, 44,100, 46,600, and 56,700. The middle pair is 34,100 and 34,800. Their average is
the median, PKR 34,450.

Result: 5 rows. Ayesha Khan PKR 56,700. Bilal Ahmed PKR 46,600. Fatima Noor PKR 44,100.
Maryam Iqbal PKR 37,400. Usman Tariq PKR 34,800. Their combined spend is PKR 219,600. Usman
Tariq clears the median by only PKR 350. He is the second middle value himself.

`run_queries.py` computes the median a second way, in Python, from the sorted totals. Both
give PKR 34,450. A variant check also removes the lowest spender, leaving 9 spenders, and
confirms the query still returns the correct middle value, PKR 34,800, as the median. So the
median logic works for both even and odd counts.

The file header still describes an older `OFFSET` method. The code no longer uses `OFFSET`.
Section 12 records this.

### Query 10 — month-over-month revenue

File: `sql/10_month_over_month_revenue.sql`. Pattern as coded: a recursive month spine, then
`LAG`.

The first CTE finds the first and last order months. The second is a recursive CTE. It
builds every month from the first to the last, one row per month. The third CTE left-joins
orders and lines onto that spine and totals revenue per month, with `COALESCE(..., 0)`. The
fourth CTE adds the previous month's revenue with `LAG`. The outer query computes the change
in PKR and the change in percent. The percent divides by `NULLIF(prev_month_revenue_pkr,
0)`, so a zero previous month gives NULL instead of a divide-by-zero error.

Result: 6 rows, one per month from 2026-01 to 2026-06. January PKR 37,100, with NULL change,
because there is no previous month. February PKR 50,000, up PKR 12,900, up 34.77%. March PKR
30,500, down PKR 19,500, down 39.00%. April PKR 62,100, up PKR 31,600, up 103.61%. May PKR
72,900, up PKR 10,800, up 17.39%. June PKR 94,200, up PKR 21,300, up 29.22%. March is the
only fall. The six months sum to PKR 346,800.

The spine matters. If a month had no orders at all, it would still appear with revenue 0,
and the next month would compare against 0. A variant check in `run_queries.py` deletes all
March orders on a copy and proves March stays in the output at 0, with April's previous
month shown as 0.

Again, I must be plain. The file header and the README call this a "subquery in FROM"
derived-table self-join. The code as it stands is a recursive CTE with `LAG`. The answers
are correct. The label is stale. Section 12 records this.

## 8. Outputs

Outputs live in `outputs/`. There is one text file per query, named to match the query file.
There is also `SUMMARY.md`.

- `outputs/01_customers_above_avg_order.txt` — 10 data rows. Columns: customer_id, name,
  above_avg_orders, biggest_order_pkr.
- `outputs/02_products_never_sold.txt` — 1 data row. Columns: product_id, name, category,
  unit_price.
- `outputs/03_orders_above_customer_avg.txt` — 14 data rows. Columns: order_id, customer,
  order_date, order_total_pkr, customer_avg_pkr.
- `outputs/04_customers_all_categories.txt` — 5 data rows. Columns: customer_id, name,
  categories_bought.
- `outputs/05_top_product_per_category.txt` — 4 data rows. Columns: category, name,
  revenue_pkr.
- `outputs/06_customers_no_orders_last_90_days.txt` — 2 data rows. Columns: customer_id,
  name, city, ever_ordered, last_order_date.
- `outputs/07_orders_above_month_avg.txt` — 14 data rows. Columns: order_id, customer,
  order_date, order_total_pkr, month_avg_pkr.
- `outputs/08_products_above_category_avg_price.txt` — 4 data rows. Columns: product_id,
  name, category, list_price_pkr, category_avg_price_pkr.
- `outputs/09_customers_above_median_spend.txt` — 5 data rows. Columns: customer_id, name,
  total_spent_pkr, median_spend_pkr.
- `outputs/10_month_over_month_revenue.txt` — 6 data rows. Columns: month, revenue_pkr,
  prev_month_revenue_pkr, change_pkr, change_pct.
- `outputs/SUMMARY.md` — one table with the question, row count, and headline answer for
  each query, plus a reconciliation section.

Each text file starts with a header line. Columns are separated by " | ". Averages show as
decimals, for example 11600.0 or 8333.33, because SQLite `AVG` returns a float and the
writer prints the value as it comes. NULL shows as `None`, as explained in section 5.

`outputs/SUMMARY.md` is generated, not hand-written. The script builds it from the results
of the current run. Some headline sentences inside it are fixed text in the script. The row
counts and a few figures, such as the biggest order in query 01 and the combined spend in
query 09, come from the run itself. If the seed data changed, the fixed sentences would need
updating by hand. The checks would fail first, which is the point of them.

## 9. Data-quality checks

`run_queries.py` runs 45 checks on every run. All 45 pass. I verified this in the project
folder as it stands, and again in a clean copy without the built database. Both runs printed
"all checks passed" and exited with code 0.

The checks, in the order the script runs them:

- Base data counts: 12 customers, 9 products, 32 orders, 52 lines.
- Every query returns at least 1 row. The row counts are 10, 1, 14, 5, 4, 2, 14, 4, 5, and 6
  for queries 01 to 10.
- Query 01: 10 customers. 16 above-average orders between them. Every biggest order above
  PKR 10,837.50. The biggest order is Usman Tariq's PKR 20,400, and only his.
- Query 02: exactly 1 never-sold product, the Bluetooth Speaker.
- Query 03: 14 orders. Every order total above its customer average. Order 11's customer
  average is PKR 11,600.
- Query 04: 5 customers. Each bought 4 categories. An independent `GROUP BY` re-check names
  the same 5. The 5 names are pinned in order.
- Query 05: 4 winners. Their revenue sums to PKR 212,200. Each winner equals its category
  maximum, re-checked with a separate per-category `MAX` query. The exact category, product,
  and revenue triples are pinned.
- Query 06: 2 customers, Hira Shah and Danish Iqbal. Both never ordered. The 90-day window
  starts 2026-03-30.
- Query 07: 14 orders. Every order total above its month average. February's average is PKR
  8,333.33. May's is PKR 14,580.
- Query 08: 4 products, the expected set. Every list price above its category average. The
  four category averages are pinned: Electronics 5,500, Furniture 11,100, Kitchen 8,850,
  Stationery 1,200.
- Query 09: median PKR 34,450 by an independent Python calculation. The middle pair 34,100
  and 34,800 is pinned. 5 customers above the median. The median column shows 34,450 on
  every row. Their totals sum to PKR 219,600.
- Query 10: 6 months. Revenue sums to PKR 346,800. January has no previous month. June's
  change is +21,300 and +29.22%. The monthly total equals the `order_items` total. The six
  monthly revenues are pinned. March at −39.00% is the only fall.
- Three variant checks on modified in-memory copies. Query 10 keeps a zero-sales March and
  shows April's previous month as 0. Query 05 includes a new unsold category at revenue 0.
  Query 09 gives the correct median for an odd spender count.
- The `.gitignore` file excludes `*.db` and has no un-ignore exception line. This keeps the
  built database out of GitHub.
- A suite floor check: at least 45 checks ran. This locks the suite size, so a check cannot
  silently go missing.

Beyond the script, I recomputed the headlines myself from the built database. Total units
81. Sale price equals list price on all 52 lines. Foreign key check clean. Customer order
counts, product revenues, month order counts, and the sorted customer totals all match the
figures in this document.

Two honest notes on the checks. First, the README says the script re-asserts 46 checks. The
script runs 45. The floor check itself reports "45 ran". The README count is off by one.
Second, adding this `DOCUMENTATION.md` file does not break any check. No check counts files
against the README in this project. All 45 checks still pass with this file present.

## 10. How to run / reproduce

You need Python 3. Nothing else. The script uses only the standard library. SQLite comes
with Python.

1. Clone the repository and enter the folder: `git clone https://github.com/mhkh-stock/mini10-sql-subqueries-exists`,
   then `cd mini10-sql-subqueries-exists`.
2. Run `python3 run_queries.py`. This builds `data/demo.db`, runs all 10 queries, writes
   `outputs/*.txt` and `outputs/SUMMARY.md`, and runs the 45 checks.
3. Confirm the last line says "all checks passed". If any check fails, the script prints
   FAIL lines and exits with code 1.
4. To run one query by hand, use the SQLite command line if you have it. For example:
   `sqlite3 -header -column data/demo.db < sql/02_products_never_sold.sql`. It should return
   the Bluetooth Speaker row.
5. Read `outputs/SUMMARY.md` for the ten headline answers, or open any `outputs/*.txt` file
   for the full result.

I tested these steps in a clean copy of the project with no built database. The run rebuilt
everything. The outputs matched the saved outputs in the project folder exactly.

## 11. Results

The ten answers, in short:

1. Above-average orders are normal here, not rare. All 10 ordering customers have at least
   one. 16 of the 32 orders are above the PKR 10,837.50 average. Ayesha Khan alone has 4.
2. One product earns nothing. The Bluetooth Speaker has never sold. It is also priced above
   its category average, PKR 6,500 against PKR 5,500. That pairing is worth a price review.
3. 14 orders beat their own customer's average. The clearest case is Usman Tariq's PKR
   20,400 order against his PKR 11,600 average.
4. 5 of the 10 buyers bought from every category. They are Ayesha Khan, Usman Tariq, Hassan
   Raza, Omar Sheikh, and Sana Malik. The shop's range is small, and half its buyers already
   cover all of it.
5. Each category has one clear winner. Office Chair PKR 72,000, Dinner Set 24pc PKR 58,000,
   Mechanical Keyboard PKR 51,000, Notebook Set PKR 31,200. Together they are PKR 212,200 of
   the PKR 346,800 total. That is about 61% of revenue from 4 of the 9 products.
6. Nobody has gone quiet. The only customers with no order in the last 90 days are the two
   who never ordered. Retention of existing buyers is not the problem in this data.
   Converting the two non-buyers is the open question.
7. 14 orders beat their own month's average. Month averages rose from PKR 7,420 in January
   to PKR 14,580 in May, then eased to PKR 13,457.14 in June. Orders got bigger as the year
   went on, not just more frequent.
8. 4 products sit above their category average list price: Mechanical Keyboard, Bluetooth
   Speaker, Office Chair, and Dinner Set 24pc. Three of the four are also category revenue
   winners. The fourth is the one that never sold.
9. 5 customers beat the PKR 34,450 median spend. Together they spent PKR 219,600, about 63%
   of total revenue. Ayesha Khan leads at PKR 56,700.
10. Revenue grew in five of the six months. March is the only fall, down 39.00% to PKR
    30,500. April more than doubled March, up 103.61%. June is the peak at PKR 94,200.

The cross-checks also hold. Monthly revenue sums to the `order_items` total, PKR 346,800.
The never-sold product and the two quiet customers match the answers in Mini #3, which used
joins for the same questions. Two different SQL methods giving the same answer is the
strongest proof this pack has.

## 12. Limitations & honest notes

- SAMPLE / DEMO data only. Fictional shop, fictional people, fictional orders, January to
  June 2026. Nothing here is real client or real business data.
- The dataset is tiny: 12 customers, 9 products, 32 orders, 52 lines. Patterns that look
  strong here, such as half the buyers covering all categories, may not hold in a real shop.
- SQLite only. The SQL uses SQLite functions such as `strftime` and `date()`. It will not
  run unchanged on every database.
- Query 05's header and the README call it a correlated `MAX` subquery and say ties return
  both products. The code uses `ROW_NUMBER` with a `product_id` tie-break. A tie returns one
  product, not both. There are no ties in this data, so the published answer is still
  correct. The label needs fixing.
- Query 10's header and the README call it a subquery in `FROM`, a derived-table self-join.
  The code uses a recursive month spine and `LAG`. The answers are correct, and the spine is
  stronger, because zero-sales months stay visible. The label needs fixing.
- Query 09's header describes an older `OFFSET` median method. The code uses `ROW_NUMBER`
  and `COUNT(*) OVER ()`. The header needs updating. The median itself is correct for even
  and odd counts, and a variant check proves the odd case.
- The README says `run_queries.py` re-asserts 46 checks. It runs 45. The README count is off
  by one.
- Query 06's "last 90 days" ends on the latest order in the data, 2026-06-28. The window is
  2026-03-30 onward. Run the query on later data and the window moves with it. It does not
  use today's date.
- Query 09's median excludes the two never-ordered customers. That is a deliberate choice,
  stated in the file. Including their zeros would give a median of PKR 30,050 and 6
  customers above it. I verified that figure from the sorted totals.
- Query 10's January change is NULL, not zero. There is no previous month. The text output
  shows this as `None`.
- Query 08 compares list prices, not prices paid. In this seed they are equal on every line.
  On real data with discounts, the two questions would give different answers.
- Sale price equals list price on all 52 lines. So this dataset cannot show any discount or
  price-change effect, even though the schema supports it.
- The correlated subqueries in queries 03, 07, and 08 are written twice, once in `SELECT`
  and once in `WHERE`. That is clear for learning. On large tables it would be slower than a
  join or a window function. I chose clarity over speed.
- `outputs/SUMMARY.md` mixes generated figures with fixed headline sentences. If the seed
  data changed, the sentences would need hand updates. The checks are pinned to the current
  data and would fail first, which is the safeguard.
- Averages in the text outputs show float form, such as 11600.0. That is how the writer
  prints SQLite `AVG` results. The values are correct. The formatting is plain.
- This documentation file is new. The README does not mention it yet. No check counts files,
  so nothing breaks. Updating the README to point here is a small follow-up.

## 13. File structure

```text
mini10-sql-subqueries-exists/
├── README.md
├── DOCUMENTATION.md
├── LICENSE
├── .gitignore
├── run_queries.py
├── data/
│   ├── README.md
│   ├── schema.sql
│   ├── seed.sql
│   └── demo.db            (built locally, not on GitHub)
├── sql/
│   ├── 01_customers_above_avg_order.sql
│   ├── 02_products_never_sold.sql
│   ├── 03_orders_above_customer_avg.sql
│   ├── 04_customers_all_categories.sql
│   ├── 05_top_product_per_category.sql
│   ├── 06_customers_no_orders_last_90_days.sql
│   ├── 07_orders_above_month_avg.sql
│   ├── 08_products_above_category_avg_price.sql
│   ├── 09_customers_above_median_spend.sql
│   └── 10_month_over_month_revenue.sql
└── outputs/
    ├── SUMMARY.md
    ├── 01_customers_above_avg_order.txt
    ├── 02_products_never_sold.txt
    ├── 03_orders_above_customer_avg.txt
    ├── 04_customers_all_categories.txt
    ├── 05_top_product_per_category.txt
    ├── 06_customers_no_orders_last_90_days.txt
    ├── 07_orders_above_month_avg.txt
    ├── 08_products_above_category_avg_price.txt
    ├── 09_customers_above_median_spend.txt
    └── 10_month_over_month_revenue.txt
```

What each part is for:

- `README.md` — the short project page. Dataset, pattern table, how to run, the ten
  questions with verified outputs, and limits.
- `DOCUMENTATION.md` — this file. The full explanation.
- `LICENSE` — my proprietary licence. The repository is public for viewing only.
- `.gitignore` — excludes `*.db`, `__pycache__/`, `*.pyc`, `.venv/`, and `.env`. The built
  database stays off GitHub.
- `run_queries.py` — builds the database, runs the ten queries, writes the outputs, and runs
  the 45 checks.
- `data/README.md` — the data dictionary and verified totals.
- `data/schema.sql` — creates the four tables.
- `data/seed.sql` — inserts the SAMPLE / DEMO rows.
- `data/demo.db` — the built SQLite database. It exists locally after a run. It is not
  uploaded to GitHub.
- `sql/` — the ten query files, one business question each, each with a header naming the
  pattern it teaches.
- `outputs/` — the saved result of each query as a text file, plus `SUMMARY.md` with the ten
  headline answers.

That is the whole project. Ten questions, ten queries, one script that proves the numbers,
and no hidden steps.
