import os
import re
from datetime import datetime
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

PRODUCT_ALIAS_TABLE = [
    {
        "id": "kothimbir_leaves",
        "standardName": "Fresh Coriander Leaves (Kothimbir / Dhaniya Patti)",
        "category": "Fresh Greens & Herbs",
        "unitPrice": "₹15 / bunch",
        "emoji": "🌿",
        "regionalNames": ["Kothimbir", "Dhaniya Patti", "Hara Dhaniya", "Kothamalli", "Kothmir"],
        "spellings": ["coriander", "coriander leaves", "kothimbir", "dhaniya patti"],
        "phoneticKeys": ["kothimbir", "kothmir", "dhaniya patti", "hara dhaniya", "coriander"],
    },
    {
        "id": "dhaniya_seeds",
        "standardName": "Whole Coriander Seeds (Sabut Dhaniya / Dhana)",
        "category": "Spices & Masala",
        "unitPrice": "₹65 / 250g",
        "emoji": "🌾",
        "regionalNames": ["Sabut Dhaniya", "Dhana", "Sukha Dhaniya", "Dhania Beej"],
        "spellings": ["coriander seeds", "whole coriander", "sabut dhaniya", "dhana"],
        "phoneticKeys": ["sabut dhaniya", "dhana", "sukha dhaniya", "coriander seeds"],
    },
    {
        "id": "dhaniya_ambiguous",
        "standardName": "Dhaniya (Coriander)",
        "category": "Needs Clarification",
        "unitPrice": "Varies",
        "emoji": "🌱",
        "regionalNames": ["Dhaniya", "Dhana", "Kothimbir"],
        "spellings": ["dhaniya", "dhana"],
        "phoneticKeys": ["dhaniya", "dhana"],
        "ambiguousWith": {
            "question": "Kya customer ko Dhaniya Patti (Fresh Leaves) chahiye ya Sabut Dhaniya (Coriander Seeds)?",
            "options": [
                {
                    "label": "Fresh Coriander Leaves (Kothimbir)",
                    "detail": "Fresh green bunch • ₹15 / bunch",
                    "resolvedId": "kothimbir_leaves"
                },
                {
                    "label": "Whole Coriander Seeds (Sabut Dhaniya)",
                    "detail": "Dried spice seeds • ₹65 / 250g",
                    "resolvedId": "dhaniya_seeds"
                }
            ]
        }
    },
    {
        "id": "aloo",
        "standardName": "Potatoes (Aloo / Batata)",
        "category": "Vegetables",
        "unitPrice": "₹32 / kg",
        "emoji": "🥔",
        "regionalNames": ["Aloo", "Batata", "Bateta"],
        "spellings": ["potato", "potatoes", "aloo", "batata", "bateta"],
        "phoneticKeys": ["aloo", "alu", "batata", "bateta", "potato"],
    },
    {
        "id": "atta",
        "standardName": "Whole Wheat Flour (Gehu Atta / Lot)",
        "category": "Grains & Flours",
        "unitPrice": "₹44 / kg",
        "emoji": "🌾",
        "regionalNames": ["Atta", "Gehu Ka Atta", "Kanik", "Lot", "Ghau No Lot"],
        "spellings": ["atta", "wheat flour", "gehu atta", "lot"],
        "phoneticKeys": ["atta", "ata", "gehu", "kanik", "lot"],
    },
    {
        "id": "chawal",
        "standardName": "Basmati & Kolam Rice (Chawal / Tandul / Chokha)",
        "category": "Grains & Staples",
        "unitPrice": "₹68 / kg",
        "emoji": "🍚",
        "regionalNames": ["Chawal", "Tandul", "Chokha"],
        "spellings": ["rice", "chawal", "tandul", "chokha"],
        "phoneticKeys": ["chawal", "chaval", "tandul", "chokha", "rice"],
    },
    {
        "id": "gur",
        "standardName": "Jaggery (Gur / Gul / Gol)",
        "category": "Sweeteners",
        "unitPrice": "₹58 / kg",
        "emoji": "🍯",
        "regionalNames": ["Gur", "Gul", "Gol", "Jaggery"],
        "spellings": ["jaggery", "gur", "gul", "gol"],
        "phoneticKeys": ["gur", "gud", "gul", "gol", "jaggery"],
    }
]

NUMBER_WORDS = {
    "zero": 0, "shunya": 0, "ek": 1, "one": 1, "do": 2, "two": 2, "be": 2,
    "teen": 3, "three": 3, "tran": 3, "char": 4, "four": 4, "paanch": 5, "panch": 5, "five": 5,
    "che": 6, "chhe": 6, "six": 6, "saat": 7, "seven": 7, "aath": 8, "eight": 8, "nau": 9, "nine": 9,
    "das": 10, "dus": 10, "ten": 10, "bees": 20, "twenty": 20, "tees": 30, "thirty": 30,
    "chalis": 40, "forty": 40, "pachaas": 50, "pachas": 50, "fifty": 50, "saath": 60, "sixty": 60,
    "sattar": 70, "seventy": 70, "assi": 80, "eighty": 80, "nabbe": 90, "ninety": 90,
    "sau": 100, "so": 100, "hundred": 100, "hazaar": 1000, "hazar": 1000, "thousand": 1000
}

KNOWN_NAMES = ["Ramesh", "Sunita", "Suresh", "Anita", "Rajesh", "Meena", "Vikram", "Kavita"]

# In-memory store initialized with demo data
INITIAL_STATE = {
    "today_credit": 1450,
    "payments_received": 1000,
    "total_outstanding": 8450,
    "pending_actions": [
        {
            "id": "pend-1",
            "createdAt": "10:42 AM",
            "type": "ADD_UDHAAR",
            "customerName": "Ramesh",
            "amount": 500,
            "language": "hinglish",
            "sourceTranscript": "Ramesh bhai ke liye ye paanch sau ka samaan khate mein daal do."
        }
    ],
    "activities": [
        {
            "id": "act-1",
            "timestamp": "10:42 AM",
            "summary": "Pending Udhaar: Ramesh — ₹500 (Awaiting confirmation)",
            "kind": "UDHAAR",
            "amount": 500,
            "customerName": "Ramesh"
        },
        {
            "id": "act-2",
            "timestamp": "10:15 AM",
            "summary": "Payment received from Sunita — ₹1,000",
            "kind": "PAYMENT",
            "amount": 1000,
            "customerName": "Sunita"
        },
        {
            "id": "act-3",
            "timestamp": "09:50 AM",
            "summary": "Product check: Fresh Coriander Leaves (Kothimbir)",
            "kind": "PRODUCT"
        },
        {
            "id": "act-4",
            "timestamp": "09:18 AM",
            "summary": "Udhaar saved for Suresh — ₹950",
            "kind": "UDHAAR",
            "amount": 950,
            "customerName": "Suresh"
        }
    ],
    "customers": [
        {"name": "Ramesh", "phone": "+91 98765 43210", "balance": 2300},
        {"name": "Sunita", "phone": "+91 98123 45678", "balance": 1850},
        {"name": "Suresh", "phone": "+91 99000 11223", "balance": 4300}
    ]
}

store = dict(INITIAL_STATE)

def extract_number(text):
    cleaned = text.lower().replace(",", " ")
    digit_match = re.search(r'\b\d+(?:\.\d+)?\b', cleaned)
    if digit_match:
        val = float(digit_match.group())
        if val > 0:
            return int(val) if val.is_integer() else val

    tokens = re.findall(r'[a-z]+', cleaned)
    groups, total, current, in_group = [], 0, 0, False
    for tok in tokens:
        if tok in NUMBER_WORDS:
            in_group = True
            val = NUMBER_WORDS[tok]
            if val == 100:
                current = (current or 1) * 100
            elif val == 1000:
                total += (current or 1) * 1000
                current = 0
            else:
                current += val
        elif in_group:
            groups.append(total + current)
            total = current = 0
            in_group = False
    if in_group:
        groups.append(total + current)
    groups = [g for g in groups if g > 0]
    return max(groups) if groups else None

def detect_language(text, fallback="hinglish"):
    lower = text.lower()
    if re.search(r'[ऀ-ॿ]', text):
        return "marathi" if re.search(r'\b(mala|pahije|aahe|kothimbir|batata)\b', lower) else "hindi"
    if re.search(r'[਀-੿]', text): return "punjabi"
    if re.search(r'[઀-૿]', text): return "gujarati"
    if re.search(r'\b(mala|pahije|aahe|kothimbir|batata|khup)\b', lower): return "marathi"
    if re.search(r'\b(veere|chahida|paaji|kiddan)\b', lower): return "punjabi"
    if re.search(r'\b(kem cho|maru|bapa|lot|gol)\b', lower): return "gujarati"
    if re.search(r'\b(khate|udhaar|udhar|baaki|baki|chahiye|samaan|bhaiya)\b', lower): return "hinglish"
    if re.search(r'\b(what|where|how|much|please|pay|credit)\b', lower): return "english"
    return fallback

def extract_customer_name(text):
    lower = text.lower()
    for name in KNOWN_NAMES:
        if name.lower() in lower:
            return name
    match = re.search(r'\b([A-Z][a-z]{2,15})\s+(?:ke|ji|ne|ka|ki|bhai|bahen)\b', text)
    if match and match.group(1) not in ['Ye', 'Dukaan', 'Dost', 'Kya', 'Mala', 'Gur', 'Dhaniya']:
        return match.group(1)
    return "Counter Customer"

def parse_transcript(transcript, selected_lang="hinglish"):
    trimmed = transcript.strip()
    lower = trimmed.lower()
    lang = detect_language(trimmed, selected_lang)

    mentions_leaves = any(k in lower for k in ['patti', 'kothimbir', 'leaves', 'hara'])
    mentions_seeds = any(k in lower for k in ['sabut', 'seeds', 'seed', 'beej', 'sukha'])

    if re.search(r'\b(dhaniya|dhana)\b', lower) and not mentions_leaves and not mentions_seeds:
        amb_item = next(p for p in PRODUCT_ALIAS_TABLE if p["id"] == "dhaniya_ambiguous")
        return {
            "language": lang,
            "intent": "AMBIGUOUS_PRODUCT",
            "confidence": 0.62,
            "entities": {
                "productName": "Dhaniya",
                "matchedProductId": amb_item["id"],
                "ambiguousChoices": amb_item["ambiguousWith"]["options"],
                "clarificationPrompt": amb_item["ambiguousWith"]["question"]
            },
            "rawTranscript": trimmed
        }

    is_payment = bool(re.search(r'\b(diya|diye|payment|paid|jama|wapas|cash diya|upi)\b', lower))
    amount = extract_number(lower)

    if is_payment and amount:
        return {
            "language": lang,
            "intent": "RECORD_PAYMENT",
            "confidence": 0.91,
            "entities": {"customerName": extract_customer_name(trimmed), "amount": amount},
            "rawTranscript": trimmed
        }

    is_udhaar = bool(re.search(r'\b(khate|khata|udhaar|udhar|baaki|baki|credit|likh lo|daal do)\b', lower))
    if is_udhaar and amount:
        return {
            "language": lang,
            "intent": "ADD_UDHAAR",
            "confidence": 0.92,
            "entities": {"customerName": extract_customer_name(trimmed), "amount": amount},
            "rawTranscript": trimmed
        }

    for item in PRODUCT_ALIAS_TABLE:
        if item["id"] == "dhaniya_ambiguous":
            continue
        all_terms = [item["standardName"].lower()] + [r.lower() for r in item["regionalNames"]] + [s.lower() for s in item["spellings"]]
        if any(term in lower for term in all_terms if len(term) > 1):
            return {
                "language": lang,
                "intent": "PRODUCT_QUERY",
                "confidence": 0.94,
                "entities": {"productName": item["standardName"], "matchedProductId": item["id"]},
                "rawTranscript": trimmed
            }

    return {
        "language": lang,
        "intent": "UNKNOWN",
        "confidence": 0.42,
        "entities": {"clarificationPrompt": "Samajh nahi aaya. Kripya product ka naam ya udhaar/payment ki rakam saaf boliye."},
        "rawTranscript": trimmed
    }

@app.route('/')
def index():
    wispr_key = os.environ.get('WISPR_API_KEY', '').strip()
    llm_key = os.environ.get('LLM_API_KEY', '').strip()
    has_api_keys = bool(wispr_key and wispr_key != 'your_wispr_flow_api_key_here' and llm_key and llm_key != 'your_llm_api_key_here')
    return render_template('index.html', has_api_keys=has_api_keys, products=PRODUCT_ALIAS_TABLE)

@app.route('/api/state', methods=['GET'])
def get_state():
    return jsonify(store)

@app.route('/api/parse', methods=['POST'])
def parse():
    data = request.json or {}
    transcript = data.get('transcript', '')
    lang = data.get('language', 'hinglish')
    result = parse_transcript(transcript, lang)
    return jsonify(result)

@app.route('/api/pending/stage', methods=['POST'])
def stage_pending():
    data = request.json or {}
    cname = data.get('customerName', 'Counter Customer')
    amount = int(data.get('amount', 0))
    intent = data.get('type', 'ADD_UDHAAR')
    transcript = data.get('transcript', '')
    
    if amount <= 0:
        return jsonify({"ok": False, "error": "Invalid amount"}), 400

    now_str = datetime.now().strftime("%I:%M %p")
    pending_id = f"pend-{int(datetime.now().timestamp()*1000)}"
    pending_item = {
        "id": pending_id,
        "createdAt": now_str,
        "type": intent,
        "customerName": cname,
        "amount": amount,
        "language": data.get('language', 'hinglish'),
        "sourceTranscript": transcript
    }
    
    store["pending_actions"].insert(0, pending_item)
    store["activities"].insert(0, {
        "id": f"act-{int(datetime.now().timestamp()*1000)}",
        "timestamp": now_str,
        "summary": f"Pending {'Udhaar' if intent == 'ADD_UDHAAR' else 'Payment'}: {cname} — ₹{amount} (Needs confirmation)",
        "kind": "UDHAAR" if intent == "ADD_UDHAAR" else "PAYMENT",
        "amount": amount,
        "customerName": cname
    })
    store["activities"] = store["activities"][:10]
    return jsonify({"ok": True, "state": store, "pending_id": pending_id})

@app.route('/api/pending/confirm', methods=['POST'])
def confirm_pending():
    data = request.json or {}
    action_id = data.get('actionId')
    
    target = next((p for p in store["pending_actions"] if p["id"] == action_id), None)
    if not target:
        return jsonify({"ok": False, "error": "Action not found"}), 404

    store["pending_actions"] = [p for p in store["pending_actions"] if p["id"] != action_id]
    is_udhaar = target["type"] == "ADD_UDHAAR"
    amt = target["amount"]
    cname = target["customerName"]

    if is_udhaar:
        store["today_credit"] += amt
        store["total_outstanding"] += amt
    else:
        store["payments_received"] += amt
        store["total_outstanding"] = max(0, store["total_outstanding"] - amt)

    cust = next((c for c in store["customers"] if c["name"].lower() == cname.lower()), None)
    if cust:
        cust["balance"] = cust["balance"] + amt if is_udhaar else max(0, cust["balance"] - amt)
    else:
        store["customers"].append({
            "name": cname,
            "phone": "+91 98000 00000",
            "balance": amt if is_udhaar else 0
        })

    now_str = datetime.now().strftime("%I:%M %p")
    store["activities"].insert(0, {
        "id": f"act-{int(datetime.now().timestamp()*1000)}",
        "timestamp": now_str,
        "summary": f"Confirmed {'Udhaar' if is_udhaar else 'Payment'}: {cname} — ₹{amt}",
        "kind": "UDHAAR" if is_udhaar else "PAYMENT",
        "amount": amt,
        "customerName": cname
    })
    store["activities"] = store["activities"][:10]
    return jsonify({"ok": True, "state": store})

@app.route('/api/pending/reject', methods=['POST'])
def reject_pending():
    data = request.json or {}
    action_id = data.get('actionId')
    
    target = next((p for p in store["pending_actions"] if p["id"] == action_id), None)
    store["pending_actions"] = [p for p in store["pending_actions"] if p["id"] != action_id]
    
    if target:
        now_str = datetime.now().strftime("%I:%M %p")
        store["activities"].insert(0, {
            "id": f"act-{int(datetime.now().timestamp()*1000)}",
            "timestamp": now_str,
            "summary": f"Cancelled entry for {target.get('customerName', 'customer')}",
            "kind": "UDHAAR" if target.get("type") == "ADD_UDHAAR" else "PAYMENT"
        })
        store["activities"] = store["activities"][:10]
        
    return jsonify({"ok": True, "state": store})

@app.route('/api/reset', methods=['POST'])
def reset_state():
    global store
    store = {
        "today_credit": 1450,
        "payments_received": 1000,
        "total_outstanding": 8450,
        "pending_actions": [],
        "activities": [
            {
                "id": f"act-{int(datetime.now().timestamp()*1000)}",
                "timestamp": datetime.now().strftime("%I:%M %p"),
                "summary": "Demo state reset to defaults",
                "kind": "PRODUCT"
            }
        ],
        "customers": [
            {"name": "Ramesh", "phone": "+91 98765 43210", "balance": 2300},
            {"name": "Sunita", "phone": "+91 98123 45678", "balance": 1850},
            {"name": "Suresh", "phone": "+91 99000 11223", "balance": 4300}
        ]
    }
    return jsonify({"ok": True, "state": store})

if __name__ == '__main__':
   app.run(host="0.0.0.0", port=3000, debug=os.environ.get("FLASK_DEBUG") == "1")
