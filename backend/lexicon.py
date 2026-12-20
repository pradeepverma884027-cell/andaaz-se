"""Hindi (Devanagari + romanized) / English cooking vocabulary."""

# canonical name, category, patterns (regex fragments; romanized ones get word boundaries)
INGREDIENTS = [
    ("Ghee", "fat", ["ghee", "ghi", "घी"]),
    ("Oil", "fat", ["tel", "oil", "तेल"]),
    ("Butter", "fat", ["makhan", "makkhan", "butter", "मक्खन"]),
    ("Salt", "salt", ["namak", "salt", "नमक"]),
    ("Sugar", "sugar", ["cheeni", "chini", "shakkar", "sugar", "चीनी", "शक्कर"]),
    ("Jaggery", "sugar", ["gud", "gur", "jaggery", "गुड़"]),
    ("Turmeric powder", "spice", ["haldi", "turmeric", "हल्दी"]),
    ("Red chilli powder", "spice", ["lal mirch", "mirchi powder", "chilli powder", "chili powder", "लाल मिर्च"]),
    ("Green chillies", "veg_small", ["hari mirch", "green chilli", "green chili", "हरी मिर्च"]),
    ("Coriander powder", "spice", ["dhaniya powder", "dhania powder", "coriander powder", "धनिया पाउडर"]),
    ("Fresh coriander", "herb", ["hara dhaniya", "dhaniya patta", "coriander leaves", "हरा धनिया"]),
    ("Cumin seeds", "spice", ["jeera", "jira", "zeera", "cumin", "जीरा"]),
    ("Mustard seeds", "spice", ["rai", "sarson", "mustard seeds", "राई", "सरसों"]),
    ("Garam masala", "spice", ["garam masala", "गरम मसाला"]),
    ("Cardamom", "spice", ["elaichi", "ilaichi", "cardamom", "इलायची"]),
    ("Asafoetida (hing)", "pinch", ["hing", "heeng", "asafoetida", "हींग"]),
    ("Ginger", "aromatic", ["adrak", "ginger", "अदरक"]),
    ("Garlic", "aromatic", ["lehsun", "lahsun", "garlic", "लहसुन"]),
    ("Curry leaves", "herb", ["kadi patta", "curry patta", "curry leaves", "करी पत्ता"]),
    ("Onion", "veg", ["pyaaz", "pyaz", "pyaj", "kanda", "onion", "प्याज"]),
    ("Tomato", "veg", ["tamatar", "tomato", "टमाटर"]),
    ("Potato", "veg", ["aloo", "alu", "potato", "आलू"]),
    ("Carrots", "veg", ["gajar", "carrot", "गाजर"]),
    ("Peas", "veg", ["matar", "peas", "मटर"]),
    ("Paneer", "veg", ["paneer", "पनीर"]),
    ("Milk", "liquid", ["doodh", "dudh", "milk", "दूध"]),
    ("Water", "liquid", ["paani", "pani", "water", "पानी"]),
    ("Cream / malai", "liquid", ["malai", "cream", "मलाई"]),
    ("Curd / yogurt", "liquid", ["dahi", "curd", "yogurt", "दही"]),
    ("Tea leaves", "tea", ["chai patti", "chai ki patti", "tea leaves", "चाय पत्ती"]),
    ("Rice", "grain", ["chawal", "rice", "चावल"]),
    ("Wheat flour (atta)", "grain", ["atta", "aata", "flour", "आटा"]),
    ("Gram flour (besan)", "grain", ["besan", "बेसन"]),
    ("Semolina (suji)", "grain", ["suji", "sooji", "rava", "semolina", "सूजी"]),
    ("Lentils (dal)", "grain", ["lentil", "masoor", "toor dal", "arhar", "moong dal", "chana dal", "दाल"]),
    ("Cashews", "nuts", ["kaju", "cashew", "काजू"]),
    ("Almonds", "nuts", ["badam", "almond", "बादाम"]),
    ("Raisins", "nuts", ["kishmish", "raisin", "किशमिश"]),
    ("Lemon juice", "liquid_small", ["nimbu", "lemon", "नींबू"]),
    ("Egg", "count", ["anda", "ande", "egg", "अंडा", "अंडे"]),
    ("Chicken", "meat", ["chicken", "murgh", "मुर्गा", "चिकन"]),
]

# Typical amount for a vague "thoda" per category (and for "generous" / "pinch")
VAGUE = {
    "fat": ("~1–2 tbsp", "~3 tbsp"), "salt": ("~½ tsp", "~1 tsp"), "sugar": ("~2 tbsp", "~½ cup"),
    "spice": ("~½ tsp", "~1 tsp"), "pinch": ("a pinch (~⅛ tsp)", "~¼ tsp"), "aromatic": ("~1 tsp, chopped", "~1 tbsp"),
    "herb": ("a small handful", "a big handful"), "veg": ("~1 medium", "~2 medium"), "veg_small": ("1–2", "3–4"),
    "liquid": ("~¼ cup", "~1 cup"), "liquid_small": ("~1 tsp", "~1 tbsp"), "tea": ("~1 tsp", "~2 tsp"),
    "grain": ("~¼ cup", "~1 cup"), "nuts": ("~1–2 tbsp", "~¼ cup"), "count": ("1", "2"), "meat": ("as needed", "as needed"),
}

NUMBERS = {
    "aadha": "½", "adha": "½", "आधा": "½", "aadhi": "½", "आधी": "½", "dedh": "1½", "डेढ़": "1½", "dhai": "2½", "ढाई": "2½",
    "ek": "1", "एक": "1", "do": "2", "दो": "2", "teen": "3", "तीन": "3", "char": "4", "chaar": "4", "चार": "4",
    "paanch": "5", "panch": "5", "पांच": "5", "पाँच": "5", "chhe": "6", "छह": "6", "das": "10", "दस": "10",
    "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "half": "½",
}
UNITS = [
    (["chhota chammach", "chota chammach", "छोटा चम्मच", "teaspoon", "tsp"], "tsp"),
    (["bada chammach", "बड़ा चम्मच", "tablespoon", "tbsp"], "tbsp"),
    (["chammach", "chamach", "चम्मच", "spoon", "spoons"], "tbsp"),
    (["katori", "कटोरी", "bowl"], "katori (~150 ml)"),
    (["cup", "cups", "कप"], "cup"),
    (["glass", "gilaas", "गिलास"], "glass (~250 ml)"),
    (["kilo", "kg", "किलो"], "kg"),
    (["gram", "grams", "gm", "ग्राम"], "g"),
    (["litre", "liter", "लीटर"], "litre"),
    (["ml"], "ml"),
    (["mutthi", "muthi", "मुट्ठी", "handful"], "handful"),
]
LITTLE = ["thoda", "thodi", "thode", "थोड़ा", "थोड़ी", "थोड़े", "a little", "some", "little"]
PINCH = ["chutki", "चुटकी", "pinch"]
JUDGE = ["itna", "itni", "itne", "इतना", "इतनी", "इतने", "andaaz", "andaz", "अंदाज़", "अंदाज", "this much", "swad anusar",
         "taste anusar", "to taste", "स्वाद अनुसार"]
LOTS = ["zyada", "jyada", "bahut", "ज़्यादा", "ज्यादा", "बहुत", "a lot", "plenty"]

# action verbs -> English verb
VERBS = [
    (["daalo", "dalo", "daal do", "daalna", "daalenge", "डालो", "डाल दो", "डालना", "डालें", "add", "put"], "Add"),
    (["milao", "mila do", "mix", "मिलाओ", "मिला दो", "मिलाएं"], "Mix in"),
    (["chalao", "chalate", "chala", "stir", "चलाओ", "चलाते"], "Stir"),
    (["bhuno", "bhoono", "bhun", "roast", "saute", "sauté", "भूनो", "भूनें"], "Sauté"),
    (["talo", "tal lo", "fry", "तलो"], "Fry"),
    (["pakao", "paka", "pakne", "cook", "पकाओ", "पकने", "पकाएं"], "Cook"),
    (["ubaalo", "ubalo", "ubaal", "ubal", "boil", "उबालो", "उबाल"], "Boil"),
    (["garam karo", "garam kar", "heat", "गरम करो", "गरम करें"], "Heat"),
    (["kaato", "kaat", "kaat lo", "chop", "cut", "काटो", "काट"], "Chop"),
    (["dhak", "dhako", "cover", "ढक", "ढको"], "Cover and cook"),
    (["kaddukas", "grate", "कद्दूकस"], "Grate"),
    (["chhaan", "chhan", "chaan", "छान", "strain"], "Strain"),
    (["nikaal", "nikalo", "serve", "निकालो", "परोसो", "parosna"], "Serve"),
]

# "until" conditions -> English
STATES = [
    (["rang badal", "rang badle", "rang badalne", "रंग बदल", "colour changes", "color changes"], "the colour changes"),
    (["sukh jaaye", "sookh", "sukh jaye", "सूख", "dries"], "the liquid dries up"),
    (["sunehra", "golden", "सुनहरा", "sunehri"], "it turns golden"),
    (["brown", "bhoora", "भूरा"], "it turns brown"),
    (["naram", "soft", "नरम", "gal jaaye", "gal jaye", "गल जाए"], "it turns soft"),
    (["tel chhod", "oil chhod", "तेल छोड़", "oil separates"], "the oil separates from the masala"),
    (["ubaal aa", "ubal aa", "उबाल आ", "boil aa"], "it comes to a boil"),
    (["gaadha", "gadha", "thick", "गाढ़ा"], "it thickens"),
    (["pak jaaye", "pak jaye", "पक जाए", "cooked"], "it is cooked through"),
    (["khushboo", "khushbu", "खुशबू", "smell", "aroma"], "it smells fragrant"),
    (["kinara chhod", "side chhod", "किनारा छोड़"], "it leaves the sides of the pan"),
    (["chatakne", "chatak", "चटक", "splutter"], "the seeds splutter"),
]

TIME_WORDS = r"(minute|minutes|min|mins|मिनट|second|seconds|sec|सेकंड)"
WHISTLE_WORDS = r"(seeti|siti|whistle|whistles|सीटी)"
HIGH_RISK = {"Chicken", "Egg", "Rice", "Lentils (dal)"}
