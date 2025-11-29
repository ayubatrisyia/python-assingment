import os
os.system('cls')


# tax_program.py

import os
import csv

# Function.py

def verify_user(ic_number: str, password: str) -> bool:
    """Verify if IC is valid and password matches last 4 digits"""
    if not ic_number.isdigit():
        return False
    if len(ic_number) != 12:
        return False
    return ic_number[-4:] == password


def calculate_tax(income: float, tax_relief: float) -> float:
    """Calculate progressive Malaysian tax """
    try:
        income = float(income)
        tax_relief = float(tax_relief)
    except ValueError:
        raise ValueError("Income and tax relief must be numbers.")

    chargeable = max(0.0, income - tax_relief)

    # Progressive tax brackets (from LHDN official)
    brackets = [
        (5000, 0.00),
        (20000, 0.01),
        (35000, 0.03),
        (50000, 0.06),
        (70000, 0.11),
        (100000, 0.19),
        (400000, 0.25),
        (600000, 0.26),
        (2000000, 0.28),
        (float('inf'), 0.30)
    ]

    prev = 0.0
    tax = 0.0
    for upper, rate in brackets:
        if chargeable <= prev:
            break
        taxable = min(chargeable, upper) - prev
        tax += taxable * rate
        prev = upper

    return round(tax, 2)


def save_to_csv(data: dict, filename: str):
    """Save one record to CSV file."""
    file_exists = os.path.exists(filename)
    with open(filename, mode='a', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=data.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(data)


def read_from_csv(filename: str):
    """Read data from CSV and return a list of dictionaries."""
    if not os.path.exists(filename):
        return None
    with open(filename, mode='r', newline='') as file:
        reader = csv.DictReader(file)
        return list(reader)


def collect_tax_reliefs() -> float:
    """
    Let user input each type of relief separately.
    Returns the total tax relief amount.
    """
    print("\n=== Enter Your Tax Relief Details ===")
    reliefs = {
        "Individual (RM9000 fixed)": 9000,
        "Spouse (RM4000 if applicable)": 0,
        "Child (RM8000 per child)": 0,
        "Medical Expenses (max RM8000)": 0,
        "Lifestyle (max RM2500)": 0,
        "Education Fees (max RM7000)": 0,
        "Parental Care (max RM5000)": 0
    }

    # Spouse
    has_spouse = input("Do you claim spouse relief? (y/n): ").strip().lower()
    if has_spouse == 'y':
        reliefs["Spouse (RM4000 if applicable)"] = 4000

    # Children
    try:
        child_count = int(input("How many children qualify for relief (max 12): ").strip())
        child_count = min(child_count, 12)
        reliefs["Child (RM8000 per child)"] = child_count * 8000
    except ValueError:
        reliefs["Child (RM8000 per child)"] = 0

    # Optional reliefs
    try:
        reliefs["Medical Expenses (max RM8000)"] = min(float(input("Enter medical expenses amount: ")), 8000)
    except ValueError:
        reliefs["Medical Expenses (max RM8000)"] = 0

    try:
        reliefs["Lifestyle (max RM2500)"] = min(float(input("Enter lifestyle expenses (books, sports, etc.): ")), 2500)
    except ValueError:
        reliefs["Lifestyle (max RM2500)"] = 0

    try:
        reliefs["Education Fees (max RM7000)"] = min(float(input("Enter education course fees: ")), 7000)
    except ValueError:
        reliefs["Education Fees (max RM7000)"] = 0

    try:
        reliefs["Parental Care (max RM5000)"] = min(float(input("Enter amount for parental care: ")), 5000)
    except ValueError:
        reliefs["Parental Care (max RM5000)"] = 0

    # Calculate total relief
    total_relief = sum(reliefs.values())

    print("\n--- Relief Summary ---")
    for k, v in reliefs.items():
        print(f"{k:<40} RM{v:,.2f}")
    print(f"{'-'*40}\nTotal Relief: RM{total_relief:,.2f}\n")

    return total_relief

# Main.py

USERS_FILE = 'users.csv'
RECORDS_FILE = 'tax_records.csv'

def register_user():
    print("=== Registration ===")
    user_id = input("Enter user ID: ").strip()
    ic = input("Enter your 12-digit IC number: ").strip()

    if len(ic) != 12 or not ic.isdigit():
        print("IC must be exactly 12 digits and numbers only.")
        return None

    user_data = {'user_id': user_id, 'ic_number': ic}
    file_exists = os.path.exists(USERS_FILE)

    with open(USERS_FILE, mode='a', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=user_data.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(user_data)

    print("Registration successful! Password = last 4 digits of IC.")
    return user_id, ic


def login_user():
    print("=== Login ===")
    user_id = input("Enter user ID: ").strip()
    password = input("Enter password (last 4 digits of IC): ").strip()

    if not os.path.exists(USERS_FILE):
        print("No users registered yet.")
        return None, None

    with open(USERS_FILE, mode='r', newline='') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row['user_id'] == user_id:
                ic_number = row['ic_number']
                if verify_user(ic_number, password):
                    print("Login successful!")
                    return user_id, ic_number
                else:
                    print("Invalid password.")
                    return None, None

    print("User not found.")
    return None, None


def main_menu():
    while True:
        print("\n--- Malaysian Tax Input Program ---")
        choice = input("Enter L to Login, R to Register, V to View Records, Q to Quit: ").strip().upper()

        if choice == 'R':
            register_user()

        elif choice == 'L':
            user_id, ic = login_user()
            if user_id:
                try:
                    income = float(input("\nEnter your annual income (RM): ").strip())
                except ValueError:
                    print("Invalid number for income.")
                    continue

                # NEW: collect detailed reliefs
                total_relief = collect_tax_reliefs()
                tax = calculate_tax(income, total_relief)
                chargeable = max(0, income - total_relief)

                print(f"\nChargeable Income: RM{chargeable:,.2f}")
                print(f"Tax Payable: RM{tax:,.2f}")

                record = {
                    'user_id': user_id,
                    'ic_number': ic,
                    'income': income,
                    'tax_relief': total_relief,
                    'tax_payable': tax
                }
                save_to_csv(record, RECORDS_FILE)
                print("Record saved to", RECORDS_FILE)

        elif choice == 'V':
            records = read_from_csv(RECORDS_FILE)
            if not records:
                print("No tax records found.")
            else:
                print("\n--- Tax Records ---")
                for r in records:
                    print(f"{r['user_id']}\t{r['ic_number']}\tIncome: RM{r['income']}\tRelief: RM{r['tax_relief']}\tTax: RM{r['tax_payable']}")

        elif choice == 'Q':
            print("Goodbye!")
            break

        else:
            print("Invalid choice, please try again.")

# Run program

if __name__ == "__main__":
    main_menu()
