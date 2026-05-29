import csv
import locale
import os
from datetime import datetime

csv_file_path = 'Budget.csv' 

locale.setlocale(locale.LC_ALL, 'sv_SE.UTF-8')

def format_currency(value):
    try:
        return locale.currency(value, grouping=True)
    except:
        return str(value)

def load_data(filename):
    transactions = []
    try:
        with open(filename, 'r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                transactions.append({
                    "id": int(row['id']),
                    "type": row['type'],
                    "amount": float(row['amount']),
                    "category": row['category'],
                    "date": row['date'],
                    "description": row['description']
                })
    except FileNotFoundError:
        print("Ingen fil hittades, skapar ny...")
    return transactions

def save_transactions(filepath, transactions):
    print("Sparar...", end="")
    try:
        with open(filepath, mode='w', newline='', encoding='utf-8') as file:
            fieldnames = ["id", "type", "amount", "category", "date", "description"]
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(transactions)
        print(f"\nData sparad till {filepath}")
    except Exception as error:
        print("Fel vid sparning:", error)

def add_transaction(transactions):
    new_id = max([t['id'] for t in transactions], default=0) + 1
    t_type = input("Type (income/expense): ").lower()
    if t_type not in ["income", "expense"]:
        print("Fel typ!")
        return
    try:
        amount = float(input("Amount: "))
    except ValueError:
        print("Fel belopp!")
        return
    category = input("Category: ")
    description = input("Description: ")
    date = datetime.now().strftime("%Y-%m-%d")
    transactions.append({
        "id": new_id,
        "type": t_type,
        "amount": amount,
        "category": category,
        "date": date,
        "description": description
    })
    print("Transaction added!")

def remove_transaction(transactions):
    try:
        remove_id = int(input("Choose ID to remove: "))
    except ValueError:
        print("Incorrect ID!")
        return
    for i, t in enumerate(transactions):
        if t['id'] == remove_id:
            removed = transactions.pop(i)
            print(f"Removed: {removed['description']}")
            return
    print("Could not find transaction!")

def update_transaction(transactions):
    try:
        t_id = int(input("Choose an ID to update: "))
    except ValueError:
        print("Incorrect ID")
        return
    for t in transactions:
        if t['id'] == t_id:
            print("(Enter = Keep current value)")
            new_type = input(f"Type [{t['type']}]: ").strip()
            if new_type:
                t['type'] = new_type
            new_amount = input(f"Amount [{t['amount']}]: ").strip()
            if new_amount:
                try:
                    t['amount'] = float(new_amount)
                except:
                    print("Incorrect amount")
            new_category = input(f"Category [{t['category']}]: ").strip()
            if new_category:
                t['category'] = new_category
            new_description = input(f"Description [{t['description']}]: ").strip()
            if new_description:
                t['description'] = new_description
            print("Uppdaterad!")
            return
    print("Could not find.")

def view_transactions(transactions):
    header = f"{'ID':<4} {'TYPE':<10} {'AMOUNT':<12} {'CATEGORY':<12} {'DATE':<12} {'DESCRIPTION':<20}"
    separator = "-" * 75
    rows = []
    for t in transactions:
        amount = format_currency(t['amount'])
        row = f"{t['id']:<4} {t['type']:<10} {amount:<12} {t['category']:<12} {t['date']:<12} {t['description']:<20}"
        rows.append(row)
    return "\n".join([header, separator] + rows)

def show_balance(transactions):
    income = sum(t['amount'] for t in transactions if t['type'] == "income")
    expense = sum(t['amount'] for t in transactions if t['type'] == "expense")
    balance = income - expense
    print("\n--- SALDO ---")
    print(f"Inkomster: {format_currency(income)}")
    print(f"Utgifter: {format_currency(expense)}")
    print(f"Saldo: {format_currency(balance)}")

def check_budget(transactions):
    income = sum(t['amount'] for t in transactions if t['type'] == "income")
    expense = sum(t['amount'] for t in transactions if t['type'] == "expense")
    print("\n--- BUDGET ---")
    print(f"Inkomster: {format_currency(income)}")
    print(f"Utgifter: {format_currency(expense)}")
    if income >= expense:
        print("Budgeten går ihop!")
    else:
        print("Budgeten går inte ihop!")
    print("\n--- TRANSAKTIONER ---")
    print(view_transactions(transactions))

def expenses_by_category(transactions):
    categories = {}
    for t in transactions:
        if t['type'] == "expense":
            categories[t['category']] = categories.get(t['category'], 0) + t['amount']
    print("\n--- UTGIFTER PER KATEGORI ---")
    for cat, amount in categories.items():
        print(f"{cat}: {format_currency(amount)}")

def filter_by_category(transactions):
    cat = input("Kategori att filtrera på: ")
    filtered = [t for t in transactions if t['category'] == cat]
    if not filtered:
        print("Inga resultat.")
    else:
        print(view_transactions(filtered))

def filter_by_date(transactions):
    date = input("Datum (YYYY-MM-DD): ")
    filtered = [t for t in transactions if t['date'] == date]
    if not filtered:
        print("Inga resultat.")
    else:
        print(view_transactions(filtered))

transactions = load_data(csv_file_path)
os.system('cls' if os.name == 'nt' else 'clear')

while True:
    print("""
--- BUDGETHANTERARE ---
1. Lägg till transaktion
2. Kontrollera budget
3. Visa saldo
4. Visa utgifter per kategori
5. Filtrera kategori
6. Filtrera datum
7. Uppdatera transaktion
8. Ta bort transaktion
9. Avsluta
""")
    choice = input("Välj: ")
    if choice == "1":
        add_transaction(transactions)
    elif choice == "2":
        check_budget(transactions)
        change = input("\nVill du ändra något? (ja/nej): ").lower()
        if change == "ja":
            update_transaction(transactions)
    elif choice == "3":
        show_balance(transactions)
    elif choice == "4":
        expenses_by_category(transactions)
    elif choice == "5":
        filter_by_category(transactions)
    elif choice == "6":
        filter_by_date(transactions)
    elif choice == "7":
        update_transaction(transactions)
    elif choice == "8":
        remove_transaction(transactions)
    elif choice == "9" or choice.lower() == "avsluta":
        save_transactions(csv_file_path, transactions)
        print("Programmet avslutas...")
        break
    else:
        print("Ogiltigt val!")