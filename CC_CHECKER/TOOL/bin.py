import requests


import sys

if len(sys.argv) != 5:
    print("❌ Usage: python bin.py <card> <mm> <yy> <cvv>")
    sys.exit(1)

card_number, exp_month, exp_year, cvv = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]

# ✅ Load country info from your local countries.txt
def load_country_data(file_path):
    country_map = {}
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            if "|" in line:
                parts = line.strip().split("|")
                if len(parts) == 3:
                    name = parts[0].strip()
                    alpha3 = parts[1].strip()
                    flag = parts[2].strip()
                    country_map[alpha3] = {
                        "name": name,
                        "flag": flag
                    }
    return country_map

# ✅ Primary: Fetch card BIN details using Braintree GraphQL
def get_braintree_info(card_number, exp_month, exp_year, cvv):
    headers = {
        'authority': 'payments.braintree-api.com',
        'accept': '*/*',
        'accept-language': 'en-IN,en-GB;q=0.9,en-US;q=0.8,en;q=0.7',
        'authorization': 'Bearer production_w3jmfs6q_779b9vbjhk2bffsj',
        'braintree-version': '2018-05-10',
        'content-type': 'application/json',
        'origin': 'https://assets.braintreegateway.com',
        'referer': 'https://assets.braintreegateway.com/',
        'user-agent': 'Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36',
    }

    json_data = {
        'clientSdkMetadata': {
            'source': 'client',
            'integration': 'custom',
            'sessionId': 'auto-session-123',
        },
        'query': '''
            mutation TokenizeCreditCard($input: TokenizeCreditCardInput!) {
                tokenizeCreditCard(input: $input) {
                    token
                    creditCard {
                        bin
                        brandCode
                        last4
                        cardholderName
                        expirationMonth
                        expirationYear
                        binData {
                            debit
                            issuingBank
                            countryOfIssuance
                        }
                    }
                }
            }
        ''',
        'variables': {
            'input': {
                'creditCard': {
                    'number': card_number,
                    'expirationMonth': exp_month,
                    'expirationYear': exp_year,
                    'cvv': cvv,
                    'cardholderName': 'AntifiedNull Prateek',
                    'billingAddress': {
                        'countryCodeAlpha2': 'IN',
                        'locality': 'Noida',
                        'region': 'UP',
                        'firstName': 'AntifiedNull',
                        'lastName': 'Prateek',
                        'postalCode': '201309',
                        'streetAddress': 'AntifiedNull',
                    },
                },
                'options': {
                    'validate': False,
                },
            },
        },
        'operationName': 'TokenizeCreditCard',
    }

    try:
        response = requests.post('https://payments.braintree-api.com/graphql', headers=headers, json=json_data, timeout=10)
        response.raise_for_status()
        data = response.json().get("data", {}).get("tokenizeCreditCard", {}).get("creditCard", {})
        if not data:
            raise Exception("Empty card data")

        return {
            "bin": data.get("bin", "Unknown"),
            "brand": data.get("brandCode", "Unknown").capitalize(),
            "type": "DEBIT" if data.get("binData", {}).get("debit", "NO") == "YES" else "CREDIT",
            "bank": data.get("binData", {}).get("issuingBank", "Unknown").title(),
            "country_code": data.get("binData", {}).get("countryOfIssuance", "Unknown").upper()
        }
    except:
        return None

# ✅ Fallback: Lookup using public APIs
def fallback_lookup(bin_code):
    try:
        res = requests.get(f"https://lookup.binlist.net/{bin_code}", timeout=5)
        if res.status_code == 200:
            d = res.json()
            return {
                "bin": bin_code,
                "brand": d.get("scheme", "").title(),
                "type": d.get("type", "CREDIT").upper(),
                "bank": d.get("bank", {}).get("name", "Unknown").title(),
                "country_code": d.get("country", {}).get("alpha3", "Unknown"),
                "country_name": d.get("country", {}).get("name", "Unknown")
            }
    except:
        pass

    try:
        res = requests.get(f"https://bins-su-api.now.sh/api/{bin_code}", timeout=5)
        if res.status_code == 200:
            d = res.json()
            return {
                "bin": bin_code,
                "brand": d.get("scheme", "").title(),
                "type": "CREDIT",
                "bank": d.get("bank", "Unknown").title(),
                "country_code": "Unknown",
                "country_name": d.get("country", "Unknown")
            }
    except:
        return None

# ✅ Combined main function
def get_full_bin_info(card_number, exp_month, exp_year, cvv, country_data):
    primary = get_braintree_info(card_number, exp_month, exp_year, cvv)

    if primary and primary.get("bin") != "Unknown":
        country_info = country_data.get(primary["country_code"], {"name": "Unknown", "flag": ""})
        return f"{primary['bin']} | {primary['brand']} | {primary['type']} | {primary['bank']} | {country_info['name']} {country_info['flag']}"
    
    # fallback
    fallback = fallback_lookup(card_number[:6])
    if fallback:
        country_info = country_data.get(fallback.get("country_code", ""), {"name": fallback.get("country_name", "Unknown"), "flag": ""})
        return f"{fallback['bin']} | {fallback['brand']} | {fallback['type']} | {fallback['bank']} | {country_info['name']} {country_info['flag']}"
    
    return "❌ BIN lookup failed from all sources."

# ✅ Run the checker
if __name__ == "__main__":
    # Sample card

    # Load country flags and names
    country_data = load_country_data("countries.txt")

    print("🎯 Final BIN Check Result:")
    print(get_full_bin_info(card_number, exp_month, exp_year, cvv, country_data))