"""Food safety knowledge base: general education only, not medical advice."""

CATEGORY_INFO = {
    "dairy": {
        "hazards": ["Listeria monocytogenes", "Salmonella", "E. coli", "Staphylococcus aureus"],
        "illness": "Listeriosis (fever, muscle aches, can be serious in pregnancy), salmonellosis and E. coli infection (diarrhoea, cramps, vomiting).",
        "storage": "Keep at 1-4°C. Close tightly. Don't leave out for more than 2 hours. Opened milk: use in 3-4 days.",
        "signs": "Sour smell, curdling, mould, bulging pack.",
    },
    "produce": {
        "hazards": ["E. coli", "Salmonella", "Norovirus", "Listeria", "Mould"],
        "illness": "Food poisoning with diarrhoea, vomiting and cramps. Leafy greens are a common source.",
        "storage": "Leafy greens and berries in the fridge (1-4°C). Keep bananas/avocados at room temperature until ripe, then refrigerate. Wash just before eating.",
        "signs": "Slime, dark mushy spots, mould, sour smell.",
    },
    "meat": {
        "hazards": ["Salmonella", "Campylobacter", "E. coli O157", "Clostridium perfringens"],
        "illness": "Salmonellosis and campylobacteriosis (fever, bloody diarrhoea, cramps).",
        "storage": "Raw meat at 0-4°C for 1-2 days, or freeze at -18°C. Never refreeze thawed meat. Cook poultry to 74°C inside.",
        "signs": "Slimy surface, grey/green colour, strong odour.",
    },
    "seafood": {
        "hazards": ["Vibrio", "Listeria", "Histamine (scombroid)", "Norovirus"],
        "illness": "Vibrio infection and scombroid poisoning (flushing, headache, diarrhoea, rapid heartbeat).",
        "storage": "Fridge at 0-2°C and use within 1-2 days, or freeze. Keep on ice.",
        "signs": "Strong fishy/ammonia smell, dull eyes, slimy flesh.",
    },
    "bakery": {
        "hazards": ["Mould (mycotoxins)", "Bacillus cereus (cream/filled items)"],
        "illness": "Mould can cause allergic reactions and mycotoxin exposure. Cream-filled items can cause vomiting or diarrhoea.",
        "storage": "Cool, dry place in a bread box. Fridge for cream/filled items. Freeze to extend life. Don't just cut mould off.",
        "signs": "Visible mould (green/white/black), stale or musty smell.",
    },
    "snacks": {
        "hazards": ["Rancid fats", "Mould", "Salmonella (rare, nuts/seeds)"],
        "illness": "Mostly stale or rancid taste. Mouldy nuts and grains may carry aflatoxins.",
        "storage": "Airtight container, cool and dry. Keep away from sunlight and moisture.",
        "signs": "Soft/stale texture, bitter or paint-like smell, mould.",
    },
    "pantry": {
        "hazards": ["Clostridium botulinum (damaged cans)", "Mould", "Pests"],
        "illness": "Botulism (blurred vision, drooping eyelids, muscle weakness) is rare but life-threatening and needs urgent care.",
        "storage": "Cool, dry, dark place. Discard bulging, leaking or badly dented cans. Refrigerate after opening.",
        "signs": "Bulging can, spurting liquid, off smell, mould.",
    },
    "beverage": {
        "hazards": ["Mould", "Yeast fermentation", "Bacteria in unpasteurised juice"],
        "illness": "Stomach upset, vomiting, diarrhoea.",
        "storage": "Refrigerate after opening and finish within the printed days (usually 3-7).",
        "signs": "Fizzing, sour smell, cloudiness, bulging pack.",
    },
}

DEFAULT_CATEGORY = "pantry"

ALLERGEN_KEYWORDS = {
    "milk": ["milk", "dairy", "whey", "casein", "lactose", "butter", "cream", "cheese", "yogurt", "ghee", "curd"],
    "egg": ["egg", "eggs", "albumin", "mayonnaise", "lysozyme"],
    "peanut": ["peanut", "peanuts", "groundnut", "groundnuts"],
    "tree nuts": ["tree nut", "tree nuts", "nuts", "almond", "almonds", "cashew", "cashews", "walnut", "walnuts", "pistachio", "hazelnut", "pecan", "macadamia", "brazil nut"],
    "soy": ["soy", "soya", "soybean", "tofu", "edamame", "lecithin (soy"],
    "wheat/gluten": ["wheat", "gluten", "barley", "rye", "semolina", "maida", "atta", "flour"],
    "fish": ["fish", "anchovy", "tuna", "salmon", "cod"],
    "shellfish": ["shrimp", "prawn", "prawns", "crab", "lobster", "shellfish", "mussel", "clam"],
    "sesame": ["sesame", "tahini", "gingelly"],
    "mustard": ["mustard"],
}

INGREDIENT_GLOSSARY = {
    "e202": "Potassium sorbate: preservative that slows mould and yeast.",
    "potassium sorbate": "Preservative that slows mould and yeast.",
    "sodium benzoate": "Preservative (E211) used in acidic drinks and sauces.",
    "e211": "Sodium benzoate: preservative used in acidic drinks and sauces.",
    "citric acid": "Natural acid (E330) for flavour and preservation.",
    "e330": "Citric acid: natural acid for flavour and preservation.",
    "lecithin": "Emulsifier (E322) that keeps oil and water mixed. Often from soy or sunflower.",
    "e322": "Lecithin: emulsifier, often from soy.",
    "monosodium glutamate": "MSG (E621): flavour enhancer. Some people report sensitivity.",
    "e621": "MSG: flavour enhancer.",
    "sodium nitrite": "Preservative (E250) in cured meats; prevents botulism but high intake is discouraged.",
    "e250": "Sodium nitrite: preservative in cured meats.",
    "caramel colour": "Colouring (E150). Some types are made with ammonia/sulphites.",
    "e150": "Caramel colour: food colouring.",
    "ascorbic acid": "Vitamin C (E300) used as an antioxidant.",
    "xanthan gum": "Thickener (E415) made by fermentation.",
    "carrageenan": "Seaweed-derived thickener (E407).",
    "pectin": "Fruit-derived gelling agent (E440).",
    "aspartame": "Artificial sweetener (E951). Not suitable for people with phenylketonuria.",
    "maltodextrin": "Starch-derived carbohydrate used as filler or thickener. Raises blood sugar quickly.",
    "high fructose corn syrup": "Liquid sweetener. High intake is linked to weight gain.",
    "palm oil": "Vegetable oil high in saturated fat.",
    "emulsifier": "Helps oil and water mix to give a smooth texture.",
    "preservative": "Added to slow spoilage.",
    "stabilizer": "Keeps texture consistent.",
    "stabiliser": "Keeps texture consistent.",
    "natural flavour": "Flavouring derived from natural sources; exact content isn't disclosed.",
    "artificial flavour": "Lab-made flavouring.",
}


def _normalize_allergen(raw: str) -> str:
    s = (raw or "").strip().lower()
    for canonical, words in ALLERGEN_KEYWORDS.items():
        if s == canonical or s in words or s.rstrip("s") == canonical:
            return canonical
    return s


def explain_ingredients(text):
    t = (text or "").lower()
    out, seen = [], set()
    for key, desc in INGREDIENT_GLOSSARY.items():
        if key in t and desc not in seen:
            seen.add(desc)
            out.append({"ingredient": key.title(), "meaning": desc})
    return out


def check_allergens(text, off_tags, user_allergies):
    t = (text or "").lower()
    found = {k for k, words in ALLERGEN_KEYWORDS.items() if any(w in t for w in words)}
    for tag in off_tags or []:
        name = tag.split(":")[-1].replace("-", " ").lower()
        norm = _normalize_allergen(name)
        if norm in ALLERGEN_KEYWORDS:
            found.add(norm)
    mine = {_normalize_allergen(a) for a in user_allergies if a.strip()}
    matches = sorted(found & mine)
    return {
        "detected": sorted(found),
        "your_allergens_found": matches,
        "warning": bool(matches),
    }


def expiry_advice(days):
    if days is None:
        return "No expiry date provided."
    if days < 0:
        return (
            f"Expired {abs(days)} day(s) ago. 'Use by' foods should be discarded. "
            "'Best before' foods may be lower quality but check smell, texture and mould. When in doubt, throw it out."
        )
    if days == 0:
        return "Expires today. Eat or freeze it today."
    if days <= 7:
        return f"Expires in {days} day(s). Use it soon or freeze it if suitable."
    return f"Fresh. {days} days remaining."


def analyze_food(category, days, ingredients, off_allergen_tags, user_allergies, storage_location=""):
    cat = (category or DEFAULT_CATEGORY).lower()
    info = CATEGORY_INFO.get(cat, CATEGORY_INFO[DEFAULT_CATEGORY])
    expired = days is not None and days < 0
    return {
        "category": cat,
        "expiry_message": expiry_advice(days),
        "risk_level": "high" if expired else ("medium" if days is not None and days <= 3 else "low"),
        "disease_awareness": {
            "possible_hazards_if_spoiled": info["hazards"],
            "possible_illness": info["illness"],
            "warning_signs": info["signs"],
            "note": "General information only. Seek medical help if you have severe symptoms, are pregnant, elderly, or immunocompromised.",
        },
        "storage_guidance": info["storage"],
        "allergy_check": check_allergens(ingredients, off_allergen_tags, user_allergies),
        "ingredient_explanations": explain_ingredients(ingredients),
    }