import sqlite3
from datetime import datetime

DB = "sarafi_final.db"

GREEN = "\033[92m"
RED = "\033[91m"
RESET = "\033[0m"


CURRENCIES = {
    "1": ("AFN", "افغانی"),
    "2": ("USD", "دالر"),
    "3": ("EUR", "یورو"),
    "4": ("IRR", "تومان")
}


def money(value):
    return f"{value:,.2f}"


def setup():
    con = sqlite3.connect(DB)

    con.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        phone TEXT
    )
    """)

    con.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT NOT NULL,
        kind TEXT NOT NULL,
        currency TEXT NOT NULL,
        amount REAL NOT NULL,
        rate REAL NOT NULL,
        total REAL NOT NULL,
        date TEXT NOT NULL
    )
    """)

    con.execute("""
    CREATE TABLE IF NOT EXISTS customer_accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT NOT NULL,
        currency TEXT NOT NULL,
        account_type TEXT NOT NULL,
        amount REAL NOT NULL,
        note TEXT,
        date TEXT NOT NULL
    )
    """)

    con.commit()
    con.close()


def add_customer():
    print()
    print("===== ثبت مشتری =====")

    name = input("نام مشتری: ").strip()
    phone = input("شماره تلفن: ").strip()

    if not name:
        print("نام مشتری الزامی است.")
        return

    con = sqlite3.connect(DB)

    try:
        con.execute(
            "INSERT INTO customers (name, phone) VALUES (?, ?)",
            (name, phone)
        )
        con.commit()
        print("مشتری با موفقیت ثبت شد.")
    except sqlite3.IntegrityError:
        print("این مشتری قبلاً ثبت شده است.")
    finally:
        con.close()


def show_customers():
    print()
    print("===== مشتریان =====")

    con = sqlite3.connect(DB)
    rows = con.execute("""
        SELECT id, name, phone
        FROM customers
        ORDER BY id DESC
    """).fetchall()
    con.close()

    if not rows:
        print("هنوز مشتری ثبت نشده است.")
        return

    for row in rows:
        print(
            f"ID: {row[0]} | "
            f"نام: {row[1]} | "
            f"تلفن: {row[2] or '-'}"
        )


def choose_currency():
    print()
    print("===== انتخاب ارز =====")
    print("1. افغانی (AFN)")
    print("2. دالر (USD)")
    print("3. یورو (EUR)")
    print("4. تومان (IRR)")

    while True:
        choice = input("انتخاب ارز: ").strip()

        if choice in CURRENCIES:
            return CURRENCIES[choice]

        print("انتخاب نامعتبر است. فقط 1 تا 4 را وارد کنید.")


def add_transaction():
    print()
    print("===== ثبت معامله =====")

    customer = input("نام مشتری: ").strip()

    if not customer:
        print("نام مشتری الزامی است.")
        return

    while True:
        kind = input("نوع معامله (خرید/فروش): ").strip()

        if kind in ("خرید", "فروش"):
            break

        print("فقط خرید یا فروش وارد کنید.")

    currency, currency_name = choose_currency()

    try:
        amount = float(input("مقدار ارز: "))
        rate = float(input("نرخ: "))
    except ValueError:
        print("مقدار و نرخ باید عدد باشند.")
        return

    if amount <= 0 or rate <= 0:
        print("مقدار و نرخ باید بیشتر از صفر باشند.")
        return

    total = amount * rate
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    con = sqlite3.connect(DB)

    con.execute("""
        INSERT INTO transactions
        (customer, kind, currency, amount, rate, total, date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        customer,
        kind,
        currency,
        amount,
        rate,
        total,
        date
    ))

    con.commit()
    con.close()

    print()
    print("معامله با موفقیت ثبت شد.")
    print("مشتری:", customer)
    print("نوع معامله:", kind)
    print("ارز:", currency_name, f"({currency})")
    print("مقدار:", money(amount))
    print("نرخ:", money(rate))
    print("مبلغ کل:", money(total))


def show_transactions():
    print()
    print("===== گزارش معاملات =====")

    con = sqlite3.connect(DB)

    rows = con.execute("""
        SELECT id, customer, kind, currency,
               amount, rate, total, date
        FROM transactions
        ORDER BY id DESC
    """).fetchall()

    con.close()

    if not rows:
        print("هنوز معامله‌ای ثبت نشده است.")
        return

    for row in rows:
        print(
            f"ID: {row[0]} | "
            f"مشتری: {row[1]} | "
            f"{row[2]} | "
            f"{money(row[4])} {row[3]} | "
            f"نرخ: {money(row[5])} | "
            f"کل: {money(row[6])} | "
            f"{row[7]}"
        )


def show_balances():
    print()
    print("===== موجودی ارزها =====")

    con = sqlite3.connect(DB)

    rows = con.execute("""
        SELECT currency,
               SUM(
                   CASE
                       WHEN kind = 'خرید' THEN amount
                       WHEN kind = 'فروش' THEN -amount
                       ELSE 0
                   END
               )
        FROM transactions
        GROUP BY currency
        ORDER BY currency
    """).fetchall()

    con.close()

    balances = {
        "AFN": 0,
        "USD": 0,
        "EUR": 0,
        "IRR": 0
    }

    for currency, balance in rows:
        balances[currency] = balance or 0

    print(f"افغانی: {money(balances['AFN'])} AFN")
    print(f"دالر:   {money(balances['USD'])} USD")
    print(f"یورو:   {money(balances['EUR'])} EUR")
    print(f"تومان:  {money(balances['IRR'])} IRR")


def add_customer_account():
    print()
    print("===== ثبت طلب / بدهی مشتری =====")

    customer = input("نام مشتری: ").strip()

    if not customer:
        print("نام مشتری الزامی است.")
        return

    currency, currency_name = choose_currency()

    print()
    print("1. طلبکار")
    print("2. بدهکار")

    while True:
        choice = input("نوع حساب: ").strip()

        if choice == "1":
            account_type = "طلبکار"
            break

        if choice == "2":
            account_type = "بدهکار"
            break

        print("فقط 1 یا 2 را وارد کنید.")

    try:
        amount = float(input("مبلغ: "))
    except ValueError:
        print("مبلغ باید عدد باشد.")
        return

    if amount <= 0:
        print("مبلغ باید بیشتر از صفر باشد.")
        return

    note = input("توضیحات: ").strip()
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    con = sqlite3.connect(DB)

    con.execute("""
        INSERT INTO customer_accounts
        (customer, currency, account_type, amount, note, date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        customer,
        currency,
        account_type,
        amount,
        note,
        date
    ))

    con.commit()
    con.close()

    print()
    print("حساب مشتری با موفقیت ثبت شد.")
    print("مشتری:", customer)
    print("ارز:", currency_name)
    print("نوع:", account_type)
    print("مبلغ:", money(amount))


def customer_balance():
    print()
    print("===== بیلانس مشتری =====")

    customer = input("نام مشتری: ").strip()

    if not customer:
        print("نام مشتری الزامی است.")
        return

    con = sqlite3.connect(DB)

    rows = con.execute("""
        SELECT currency,
               SUM(
                   CASE
                       WHEN account_type = 'طلبکار' THEN amount
                       ELSE 0
                   END
               ) AS credit,
               SUM(
                   CASE
                       WHEN account_type = 'بدهکار' THEN amount
                       ELSE 0
                   END
               ) AS debit
        FROM customer_accounts
        WHERE customer = ?
        GROUP BY currency
    """, (customer,)).fetchall()

    con.close()

    data = {
        "AFN": [0, 0],
        "USD": [0, 0],
        "EUR": [0, 0],
        "IRR": [0, 0]
    }

    for currency, credit, debit in rows:
        data[currency] = [
            credit or 0,
            debit or 0
        ]

    print()
    print("================================")
    print("        بیلانس مشتری")
    print("================================")
    print("مشتری:", customer)
    print()

    names = {
        "AFN": "افغانی",
        "USD": "دالر",
        "EUR": "یورو",
        "IRR": "تومان"
    }

    for currency in ("AFN", "USD", "EUR", "IRR"):
        credit = data[currency][0]
        debit = data[currency][1]
        balance = credit - debit

        print(f"--- {names[currency]} ({currency}) ---")

        print(
            GREEN +
            f"طلبکار: {money(credit)} {currency}" +
            RESET
        )

        print(
            RED +
            f"بدهکار: {money(debit)} {currency}" +
            RESET
        )

        if balance > 0:
            print(
                GREEN +
                f"بیلانس: {money(balance)} {currency} طلبکار" +
                RESET
            )
        elif balance < 0:
            print(
                RED +
                f"بیلانس: {money(abs(balance))} {currency} بدهکار" +
                RESET
            )
        else:
            print(f"بیلانس: 0.00 {currency} تسویه")

        print()

    print("================================")


def account_report():
    print()
    print("===== گزارش حساب مشتری =====")

    customer = input("نام مشتری: ").strip()

    if not customer:
        print("نام مشتری الزامی است.")
        return

    con = sqlite3.connect(DB)

    rows = con.execute("""
        SELECT currency, account_type,
               amount, note, date
        FROM customer_accounts
        WHERE customer = ?
        ORDER BY id DESC
    """, (customer,)).fetchall()

    con.close()

    if not rows:
        print("برای این مشتری حسابی ثبت نشده است.")
        return

    print()
    print("مشتری:", customer)
    print("--------------------------------")

    for row in rows:
        if row[1] == "طلبکار":
            text = GREEN + "طلبکار" + RESET
        else:
            text = RED + "بدهکار" + RESET

        print(
            f"{row[4]} | "
            f"{row[0]} | "
            f"{text} | "
            f"{money(row[2])}"
        )

        if row[3]:
            print("توضیحات:", row[3])

        print("--------------------------------")

def delete_customer():
    print()
    print("===== حذف مشتری =====")

    customer = input("نام مشتری: ").strip()

    if not customer:
        print("نام مشتری الزامی است.")
        return

    con = sqlite3.connect(DB)

    row = con.execute(
        "SELECT id FROM customers WHERE name = ?",
        (customer,)
    ).fetchone()

    if not row:
        con.close()
        print("مشتری پیدا نشد.")
        return

    confirm = input(
        f"آیا مطمئن هستید مشتری «{customer}» حذف شود؟ (بله/خیر): "
    ).strip()

    if confirm != "بله":
        con.close()
        print("حذف لغو شد.")
        return

    con.execute(
        "DELETE FROM transactions WHERE customer = ?",
        (customer,)
    )

    con.execute(
        "DELETE FROM customer_accounts WHERE customer = ?",
        (customer,)
    )

    con.execute(
        "DELETE FROM customers WHERE name = ?",
        (customer,)
    )

    con.commit()
    con.close()

    print("مشتری و اطلاعات مربوط به او با موفقیت حذف شد.")


def delete_transaction():
    print()
    print("===== حذف معامله =====")

    try:
        transaction_id = int(input("ID معامله: "))
    except ValueError:
        print("ID باید عدد باشد.")
        return

    con = sqlite3.connect(DB)

    row = con.execute("""
        SELECT customer, kind, currency, amount, total
        FROM transactions
        WHERE id = ?
    """, (transaction_id,)).fetchone()

    if not row:
        con.close()
        print("معامله پیدا نشد.")
        return

    print()
    print("مشتری:", row[0])
    print("نوع:", row[1])
    print("ارز:", row[2])
    print("مبلغ:", money(row[3]))
    print("کل:", money(row[4]))

    confirm = input("آیا معامله حذف شود؟ (بله/خیر): ").strip()

    if confirm != "بله":
        con.close()
        print("حذف لغو شد.")
        return

    con.execute(
        "DELETE FROM transactions WHERE id = ?",
        (transaction_id,)
    )

    con.commit()
    con.close()

    print("معامله با موفقیت حذف شد.")


def edit_customer_account():
    print()
    print("===== ویرایش مقدار حساب مشتری =====")

    customer = input("نام مشتری: ").strip()

    if not customer:
        print("نام مشتری الزامی است.")
        return

    con = sqlite3.connect(DB)

    rows = con.execute("""
        SELECT id, currency, account_type, amount, note, date
        FROM customer_accounts
        WHERE customer = ?
        ORDER BY id DESC
    """, (customer,)).fetchall()

    if not rows:
        con.close()
        print("برای این مشتری حسابی پیدا نشد.")
        return

    print()
    for row in rows:
        print(
            f"ID: {row[0]} | "
            f"ارز: {row[1]} | "
            f"نوع: {row[2]} | "
            f"مبلغ: {money(row[3])} | "
            f"توضیحات: {row[4] or '-'} | "
            f"تاریخ: {row[5]}"
        )

    try:
        account_id = int(input("ID حسابی که می‌خواهید ویرایش شود: "))
    except ValueError:
        con.close()
        print("ID باید عدد باشد.")
        return

    row = con.execute("""
        SELECT currency, account_type, amount
        FROM customer_accounts
        WHERE id = ? AND customer = ?
    """, (account_id, customer)).fetchone()

    if not row:
        con.close()
        print("حساب موردنظر پیدا نشد.")
        return

    print("مبلغ فعلی:", money(row[2]))

    try:
        new_amount = float(input("مبلغ جدید: "))
    except ValueError:
        con.close()
        print("مبلغ باید عدد باشد.")
        return

    if new_amount <= 0:
        con.close()
        print("مبلغ باید بیشتر از صفر باشد.")
        return

    con.execute("""
        UPDATE customer_accounts
        SET amount = ?
        WHERE id = ? AND customer = ?
    """, (new_amount, account_id, customer))

    con.commit()
    con.close()

    print("مبلغ حساب با موفقیت ویرایش شد.")
    setup()
def menu():
    setup()

    while True:
        print()
        print("==============================")
        print("       حسابداری صرافی")
        print("==============================")
        print("1. ثبت مشتری")
        print("2. نمایش مشتریان")
        print("3. ثبت خرید/فروش ارز")
        print("4. ثبت طلب/بدهی مشتری")
        print("5. بیلانس مشتری")
        print("6. گزارش معاملات")
        print("7. موجودی ارزها")
        print("8. گزارش حساب مشتری")
        print("9. حذف مشتری")
        print("10. حذف معامله")
        print("11. ویرایش مقدار حساب مشتری")
        print("0. خروج")
        print("==============================")

        choice = input("انتخاب شما: ").strip()

        if choice == "1":
            add_customer()

        elif choice == "2":
            show_customers()

        elif choice == "3":
            add_transaction()

        elif choice == "4":
            add_customer_account()

        elif choice == "5":
            customer_balance()

        elif choice == "6":
            show_transactions()

        elif choice == "7":
            show_balances()

        elif choice == "8":
            account_report()

        elif choice == "9":
            delete_customer()

        elif choice == "10":
            delete_transaction()

        elif choice == "11":
            edit_customer_account()

        elif choice == "0":
            print("برنامه بسته شد.")
            break

        else:
            print("انتخاب نامعتبر است.")


if __name__ == "__main__":
    menu()
