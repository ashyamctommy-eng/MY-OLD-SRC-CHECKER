import random

# 🧮 Luhn checksum checker
def luhn_check(card_number):
    digits = [int(d) for d in str(card_number)]
    for i in range(len(digits) - 2, -1, -2):
        doubled = digits[i] * 2
        digits[i] = doubled - 9 if doubled > 9 else doubled
    return sum(digits) % 10 == 0

# 🧪 Generate valid Luhn card number from BIN
def generate_card_from_bin(bin_code):
    while True:
        number = bin_code
        while len(number) < 15:
            number += str(random.randint(0, 9))
        
        for check_digit in range(10):
            card_candidate = number + str(check_digit)
            if luhn_check(card_candidate):
                return card_candidate

# 🎴 Generate MM|YY|CVV
def generate_card_details():
    mm = f"{random.randint(1, 12):02}"
    yy = f"{random.randint(25, 29)}"
    cvv = f"{random.randint(0, 999):03}"
    return mm, yy, cvv

# 🔁 Main function
def generate_full_ccs(bin_code, quantity):
    print(f"\n🔢 Generating {quantity} CCs from BIN {bin_code}...\n")
    for _ in range(quantity):
        card = generate_card_from_bin(bin_code)
        mm, yy, cvv = generate_card_details()
        full_card = f"{card}|{mm}|{yy}|{cvv}"
        print(full_card)

# 🧷 Run
if __name__ == "__main__":
    bin_input = input("💳 Enter 6-digit BIN: ").strip()
    if not bin_input.isdigit() or len(bin_input) != 6:
        print("❌ Invalid BIN. Must be 6 digits.")
    else:
        try:
            count = int(input("🔢 How many cards to generate? ").strip())
            generate_full_ccs(bin_input, count)
        except:
            print("❌ Invalid number.")