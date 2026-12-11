"""Build demo.db and run + verify all 10 Mini #10 queries.

Run:  python3 run_queries.py
Writes: data/demo.db, outputs/*.txt (one per query, headers on),
        outputs/SUMMARY.md (answers summary, generated from the run).
Asserts (exit 1 on failure):
  - base data: 12 customers, 9 products, 32 orders, 52 lines
  - every query returns >= 1 row
  - Q01: 10 customers, 16 above-average orders between them;
    biggest order is Usman Tariq's PKR 20,400
  - Q02: 1 never-sold product (Bluetooth Speaker) — agrees with Mini #3
  - Q03: 14 orders, each above its own customer's average;
    order 11's customer average is Usman Tariq's PKR 11,600
  - Q04: 5 customers, each bought from all 4 categories (independently re-checked);
    the 5 names are pinned
  - Q05: 4 category winners, revenues sum to 212,200, each is its category max;
    the exact (category, product, revenue) winners are pinned
  - Q06: 2 customers (Hira Shah, Danish Iqbal), both never ordered — no lapsed buyer;
    the 90-day window starts 2026-03-30
  - Q07: 14 orders, each above its own month's average;
    Feb average PKR 8,333.33, May average PKR 14,580
  - Q08: 4 products above their category average list price;
    category averages pinned (Electronics 5,500 / Furniture 11,100 /
    Kitchen 8,850 / Stationery 1,200)
  - Q09: 5 customers above the median spend (34,450), totals sum to 219,600;
    the median's middle pair (34,100 / 34,800) is pinned
  - Q10: 6 months, revenue sums to 346,800; Jan has no previous month,
    Jun change is +21,300 (+29.22%); monthly revenues pinned and March
    (-39.00%) is the only fall
  - .gitignore excludes the built demo.db (*.db, no un-ignore exception)
  - suite floor: at least 45 checks ran (locks the suite size)
"""
import sqlite3
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
fails = []
checks_run = 0


def check(name, cond, detail=""):
    global checks_run
    checks_run += 1
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")
    if not cond:
        fails.append(name)


def main():
    db = BASE / "data" / "demo.db"
    if db.exists():
        db.unlink()
    con = sqlite3.connect(db)
    con.executescript((BASE / "data" / "schema.sql").read_text())
    con.executescript((BASE / "data" / "seed.sql").read_text())
    con.commit()

    counts = dict(zip(
        ["customers", "products", "orders", "lines"],
        [con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
         for t in ["customers", "products", "orders", "order_items"]]))
    check("base data counts", counts == {"customers": 12, "products": 9,
                                         "orders": 32, "lines": 52}, str(counts))

    results = {}
    for path in sorted((BASE / "sql").glob("*.sql")):
        cur = con.execute(path.read_text())
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        results[path.stem[:2]] = (cols, rows)
        out = BASE / "outputs" / f"{path.stem[:2]}_{path.stem[3:]}.txt"
        with open(out, "w") as f:
            f.write(" | ".join(cols) + "\n")
            for r in rows:
                f.write(" | ".join(str(v) for v in r) + "\n")
        print(f"ran {path.name}: {len(rows)} rows -> {out.name}")

    check("every query returns >= 1 row",
          all(len(v[1]) >= 1 for v in results.values()),
          str({k: len(v[1]) for k, v in results.items()}))

    # Q01 — customers with an order above the average order value (10,837.50)
    q01 = results["01"][1]
    check("Q01 above-average customers = 10", len(q01) == 10)
    check("Q01 above-average orders = 16",
          sum(r[2] for r in q01) == 16, f"({sum(r[2] for r in q01)})")
    check("Q01 every biggest order > 10837.5",
          all(r[3] > 10837.5 for r in q01))
    check("Q01 biggest order = Usman Tariq PKR 20400",
          max(r[3] for r in q01) == 20400
          and [r[1] for r in q01 if r[3] == 20400] == ["Usman Tariq"])

    # Q02 — NOT EXISTS must agree with Mini #3's LEFT JOIN answer
    check("Q02 never-sold = 1 (Bluetooth Speaker)",
          len(results["02"][1]) == 1
          and results["02"][1][0][1] == "Bluetooth Speaker")

    # Q03 — orders above their own customer's average
    q03 = results["03"][1]
    check("Q03 orders above customer avg = 14", len(q03) == 14)
    check("Q03 every order_total > customer_avg",
          all(r[3] > r[4] for r in q03))
    check("Q03 order 11 customer avg = Usman Tariq PKR 11600",
          [r for r in q03 if r[0] == 11][0][4] == 11600)

    # Q04 — bought from every category (double NOT EXISTS)
    q04 = results["04"][1]
    check("Q04 all-category customers = 5", len(q04) == 5)
    check("Q04 each bought 4 categories",
          all(r[2] == 4 for r in q04), str([r[1] for r in q04]))
    cats = con.execute(
        """SELECT c.customer_id, COUNT(DISTINCT p.category)
           FROM customers c
           JOIN orders o ON o.customer_id = c.customer_id
           JOIN order_items oi ON oi.order_id = o.order_id
           JOIN products p ON p.product_id = oi.product_id
           GROUP BY c.customer_id""").fetchall()
    check("Q04 independent re-check: same 5 customers have 4 categories",
          {c for c, n in cats if n == 4} == {r[0] for r in q04})
    check("Q04 names pinned",
          [r[1] for r in q04] == ["Ayesha Khan", "Usman Tariq", "Hassan Raza",
                                  "Omar Sheikh", "Sana Malik"])

    # Q05 — top product per category (correlated MAX)
    q05 = results["05"][1]
    check("Q05 one winner per category = 4", len(q05) == 4)
    check("Q05 winners' revenue sums to 212200",
          sum(r[2] for r in q05) == 212200, f"({sum(r[2] for r in q05)})")
    cat_max = dict(con.execute(
        """SELECT category, MAX(rev) FROM (
               SELECT p.category AS category,
                      SUM(oi.quantity * oi.unit_price_at_sale) AS rev
               FROM products p JOIN order_items oi ON oi.product_id = p.product_id
               GROUP BY p.product_id) GROUP BY category""").fetchall())
    check("Q05 each winner is its category max",
          all(cat_max[r[0]] == r[2] for r in q05))
    check("Q05 exact winners pinned",
          {r[0]: (r[1], r[2]) for r in q05} == {
              "Furniture": ("Office Chair", 72000),
              "Kitchen": ("Dinner Set 24pc", 58000),
              "Electronics": ("Mechanical Keyboard", 51000),
              "Stationery": ("Notebook Set", 31200)})

    # Q06 — no order in the last 90 days; agrees with Mini #3's never-ordered pair
    q06 = results["06"][1]
    check("Q06 quiet customers = 2 (Hira Shah, Danish Iqbal)",
          len(q06) == 2
          and [r[1] for r in q06] == ["Hira Shah", "Danish Iqbal"],
          str([r[1] for r in q06]))
    check("Q06 both never ordered (no lapsed buyer)",
          all(r[3] == 0 and r[4] is None for r in q06))
    check("Q06 90-day window starts 2026-03-30",
          con.execute("SELECT date((SELECT MAX(order_date) FROM orders),"
                      " '-90 days')").fetchone()[0] == "2026-03-30")

    # Q07 — orders above their own month's average
    q07 = results["07"][1]
    check("Q07 orders above month avg = 14", len(q07) == 14)
    check("Q07 every order_total > month_avg",
          all(r[3] > r[4] for r in q07))
    month_avgs = {r[2][:7]: r[4] for r in q07}
    check("Q07 Feb month avg = 8333.33", month_avgs.get("2026-02") == 8333.33,
          str(month_avgs.get("2026-02")))
    check("Q07 May month avg = 14580", month_avgs.get("2026-05") == 14580,
          str(month_avgs.get("2026-05")))

    # Q08 — products above their category average list price
    q08 = results["08"][1]
    check("Q08 products above category avg price = 4", len(q08) == 4)
    check("Q08 expected products",
          {r[1] for r in q08} == {"Mechanical Keyboard", "Bluetooth Speaker",
                                  "Office Chair", "Dinner Set 24pc"},
          str({r[1] for r in q08}))
    check("Q08 every list price > category avg",
          all(r[3] > r[4] for r in q08))
    cat_avg_price = dict(con.execute(
        "SELECT category, ROUND(AVG(unit_price), 2) FROM products"
        " GROUP BY category").fetchall())
    check("Q08 category avg list prices pinned",
          cat_avg_price == {"Electronics": 5500.0, "Furniture": 11100.0,
                            "Kitchen": 8850.0, "Stationery": 1200.0},
          str(cat_avg_price))

    # Q09 — customers above the median spend
    q09 = results["09"][1]
    totals = sorted(t for (t,) in con.execute(
        """SELECT SUM(oi.quantity * oi.unit_price_at_sale)
           FROM orders o JOIN order_items oi ON oi.order_id = o.order_id
           GROUP BY o.customer_id""").fetchall())
    median = (totals[len(totals) // 2 - 1] + totals[len(totals) // 2]) / 2
    check("Q09 median spend = 34450 (independent Python calc)",
          median == 34450, f"({median})")
    check("Q09 median middle pair = 34100 / 34800",
          totals[4] == 34100 and totals[5] == 34800, str(totals))
    check("Q09 customers above median = 5", len(q09) == 5)
    check("Q09 median column = 34450",
          all(r[3] == 34450 for r in q09))
    check("Q09 above-median totals sum to 219600",
          sum(r[2] for r in q09) == 219600, f"({sum(r[2] for r in q09)})")

    # Q10 — month-over-month revenue (subquery in FROM)
    q10 = results["10"][1]
    check("Q10 months = 6", len(q10) == 6)
    check("Q10 monthly revenue sums to 346800",
          sum(r[1] for r in q10) == 346800, f"({sum(r[1] for r in q10)})")
    check("Q10 Jan has no previous month",
          q10[0][0] == "2026-01" and q10[0][2] is None
          and q10[0][3] is None and q10[0][4] is None)
    jun = [r for r in q10 if r[0] == "2026-06"][0]
    check("Q10 Jun change = +21300 (+29.22%)",
          jun[3] == 21300 and jun[4] == 29.22, str(jun))
    grand = con.execute(
        "SELECT SUM(quantity * unit_price_at_sale) FROM order_items"
    ).fetchone()[0]
    check("reconciliation: Q10 total = order_items total = 346800",
          grand == 346800 == sum(r[1] for r in q10))
    check("Q10 monthly revenues pinned",
          [(r[0], r[1]) for r in q10] == [
              ("2026-01", 37100), ("2026-02", 50000), ("2026-03", 30500),
              ("2026-04", 62100), ("2026-05", 72900), ("2026-06", 94200)])
    check("Q10 March -39.00% is the only fall",
          q10[2][4] == -39.0
          and sum(1 for r in q10 if r[4] is not None and r[4] < 0) == 1)

    var = sqlite3.connect(":memory:")
    con.backup(var)
    var.execute("INSERT INTO products VALUES (99,'Unsold New','NewCat',1000)")
    var.execute("DELETE FROM order_items WHERE order_id IN "
                "(SELECT order_id FROM orders WHERE substr(order_date,1,7)='2026-03')")
    var.execute("DELETE FROM orders WHERE substr(order_date,1,7)='2026-03'")
    def vq(fn):
        return var.execute((BASE / "sql" / fn).read_text()).fetchall()
    check("variant: Q10 spine keeps zero-sales March, April prev = 0",
          dict((r[0], r[1]) for r in vq("10_month_over_month_revenue.sql")).get("2026-03") == 0
          and [r for r in vq("10_month_over_month_revenue.sql")
               if r[0] == "2026-04"][0][2] == 0)
    check("variant: Q05 includes unsold new category at 0",
          any(r[0] == "NewCat" and r[2] == 0
              for r in vq("05_top_product_per_category.sql")))
    # Odd-count median: drop the lowest spender's orders -> 9 spenders.
    var2 = sqlite3.connect(":memory:")
    con.backup(var2)
    _low = var2.execute(
        "SELECT o.customer_id FROM orders o JOIN order_items oi "
        "ON oi.order_id=o.order_id GROUP BY o.customer_id "
        "ORDER BY SUM(oi.quantity*oi.unit_price_at_sale) LIMIT 1").fetchone()[0]
    var2.execute("DELETE FROM order_items WHERE order_id IN "
                 "(SELECT order_id FROM orders WHERE customer_id=?)", (_low,))
    var2.execute("DELETE FROM orders WHERE customer_id=?", (_low,))
    _totals = sorted(t for (t,) in var2.execute(
        "SELECT SUM(oi.quantity*oi.unit_price_at_sale) FROM orders o "
        "JOIN order_items oi ON oi.order_id=o.order_id "
        "GROUP BY o.customer_id").fetchall())
    _q09 = var2.execute(
        (BASE / "sql" / "09_customers_above_median_spend.sql").read_text()).fetchall()
    check("variant: Q09 median correct for odd spender count",
          len(_totals) == 9 and all(r[3] == _totals[4] for r in _q09),
          f"totals={_totals} q09={_q09}")
    var.close(); var2.close()

    # .gitignore must keep the built database out of the repo
    gitignore = (BASE / ".gitignore").read_text()
    check(".gitignore excludes *.db, no un-ignore exception",
          "*.db" in gitignore
          and not any(line.strip().startswith("!")
                      for line in gitignore.splitlines()))

    # Floor: locks the suite size so checks can never silently go missing
    check("suite: at least 45 checks ran", checks_run >= 45,
          f"({checks_run} ran)")

    write_summary(results)
    con.close()
    print(f"\n{len(fails)} failures" if fails else "\nall checks passed")
    return 1 if fails else 0


def write_summary(results):
    """Regenerate outputs/SUMMARY.md from this run's results."""
    avg_order = 346800 / 32
    lines = [
        "# Mini #10 — answers summary (generated by run_queries.py)",
        "",
        "SAMPLE / DEMO data only. Same shop as Mini #1 / Mini #3: "
        "12 customers, 9 products, 32 orders, 52 lines, Jan–Jun 2026, "
        "PKR 346,800 total revenue. Average order value: "
        f"PKR {avg_order:,.2f}.",
        "",
        "| # | Question | Rows | Headline answer |",
        "|---|---|---|---|",
    ]
    headlines = {
        "01": "All 10 ordering customers have at least one above-average order "
              f"(16 such orders; biggest: Usman Tariq PKR {max(r[3] for r in results['01'][1]):,})",
        "02": "1 product never sold: Bluetooth Speaker (Electronics, PKR 6,500)",
        "03": "14 orders beat their own customer's average",
        "04": "5 customers bought from all 4 categories: "
              + ", ".join(r[1] for r in results["04"][1]),
        "05": "Category winners: Office Chair PKR 72,000; Dinner Set 24pc PKR 58,000; "
              "Mechanical Keyboard PKR 51,000; Notebook Set PKR 31,200",
        "06": "2 customers with no order in the last 90 days — both never ordered; "
              "no existing buyer has gone quiet",
        "07": "14 orders beat their own month's average",
        "08": "4 products above their category average list price: "
              + ", ".join(r[1] for r in results["08"][1]),
        "09": "5 customers beat the median spend (PKR 34,450); their combined spend "
              f"is PKR {sum(r[2] for r in results['09'][1]):,}",
        "10": "Revenue grew every month except March (PKR 30,500, −39.00%); "
              "June is the peak at PKR 94,200 (+29.22% on May)",
    }
    questions = {
        "01": "Customers with an order above the average order value",
        "02": "Products never sold",
        "03": "Orders above their customer's average",
        "04": "Customers who bought from every category",
        "05": "Top product per category",
        "06": "Customers with no orders in the last 90 days",
        "07": "Orders larger than the average order in their month",
        "08": "Products priced above their category average",
        "09": "Customers whose total spend beats the median customer",
        "10": "Month-over-month revenue change",
    }
    for k in sorted(results):
        lines.append(f"| {k} | {questions[k]} | {len(results[k][1])} | "
                     f"{headlines[k]} |")
    lines += [
        "",
        "## Reconciliation",
        "",
        "- Monthly revenue (Q10) sums to PKR 346,800 = order_items total = "
        "Mini #1 / Mini #3 verified total.",
        "- Q02's never-sold product (Bluetooth Speaker) agrees with Mini #3 query 02; "
        "Q06's two quiet customers (Hira Shah, Danish Iqbal) agree with Mini #3 query 01.",
        "- Median spend (Q09) is PKR 34,450, computed over the 10 ordering customers.",
    ]
    (BASE / "outputs" / "SUMMARY.md").write_text("\n".join(lines) + "\n")
    print("wrote outputs/SUMMARY.md")


if __name__ == "__main__":
    sys.exit(main())
