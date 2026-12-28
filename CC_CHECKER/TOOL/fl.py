from flask import Flask, jsonify, abort
import os

app = Flask(__name__)

BIN_FOLDER = "bins"
BIN_SEPARATOR = "\n---BIN---\n"
VALID_CARDS = ["visa", "mastercard", "amex", "discover"]

# Load and return first NON-VBV BIN block from file
def load_bin(card_type):
    path = os.path.join(BIN_FOLDER, f"{card_type}.txt")
    if not os.path.exists(path):
        return None, "File not found."

    with open(path, 'r', encoding='utf-8') as f:
        content = f.read().strip()

    blocks = [b.strip() for b in content.split(BIN_SEPARATOR) if b.strip()]
    if not blocks:
        return None, "No BINs available."

    for idx, block in enumerate(blocks):
        if "NON - VBV" in block.upper():
            new_blocks = blocks[:idx] + blocks[idx+1:]
            with open(path, 'w', encoding='utf-8') as f:
                f.write(BIN_SEPARATOR.join(new_blocks))
            return block, None

    return None, "No NON-VBV BIN found."

# API route: /bin/visa, /bin/mastercard, etc.
@app.route("/bin/<card_type>", methods=["GET"])
def get_bin(card_type):
    card_type = card_type.lower()
    if card_type not in VALID_CARDS:
        abort(404, "Invalid card type.")

    bin_block, error = load_bin(card_type)
    if bin_block:
        return bin_block, 200, {'Content-Type': 'text/plain; charset=utf-8'}
    else:
        return jsonify({"error": error}), 404

# Optional root route
@app.route("/")
def home():
    return "✅ BIN API is running! Try /bin/visa, /bin/mastercard, etc.", 200

# Run the Flask app on port 9000
if __name__ == "__main__":
    os.makedirs(BIN_FOLDER, exist_ok=True)
    for card in VALID_CARDS:
        path = os.path.join(BIN_FOLDER, f"{card}.txt")
        if not os.path.exists(path):
            open(path, 'w', encoding='utf-8').close()
    app.run(host="0.0.0.0", port=9000)