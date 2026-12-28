import subprocess
import sys

# ✅ Step 0: Ask BIN only
bin_code = input().strip()
if not bin_code.isdigit() or len(bin_code) != 6:
    print("❌ Invalid BIN. Must be 6 digits.")
    sys.exit(1)

# ✅ Step 1: Generate 1 card using luhan.py
try:
    result = subprocess.run(
        [sys.executable, 'luhan.py'],
        input=f"{bin_code}\n1\n",
        text=True,
        capture_output=True,
        timeout=15
    )
    lines = result.stdout.splitlines()
    card_line = next((line for line in lines if "|" in line and len(line.split("|")) == 4), None)
    if not card_line:
        raise Exception("No card generated.")
    cc, mm, yy, cvv = card_line.strip().split("|")
except Exception as e:
    print(f"❌ Failed to generate card: {e}")
    sys.exit(1)

# ✅ Step 2: Get BIN details from bin.py
try:
    bin_result = subprocess.run(
        [sys.executable, 'bin.py', cc, mm, yy, cvv],
        capture_output=True,
        text=True,
        timeout=30
    )
    bin_info = bin_result.stdout.strip().splitlines()
    bin_output = next((line for line in bin_info if "|" in line), "❌ BIN check failed.")
except Exception as e:
    bin_output = f"❌ BIN check failed: {e}"

# ✅ Step 3: Check 3DS/VBV using vbv.py
try:
    vbv_result = subprocess.run(
        [sys.executable, 'vbv.py', cc, mm, yy, cvv],
        capture_output=True,
        text=True,
        timeout=30
    )
    vbv_status = vbv_result.stdout.strip().splitlines()
    vbv_output = next((line for line in vbv_status if "VBV" in line or "NON" in line), "VBV BIN 🥺")
except Exception as e:
    vbv_output = f"❌ VBV check failed: {e}"

# ✅ Final Combined Output (Only this prints)
print(f"{bin_output} | {vbv_output}")