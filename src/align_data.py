"""Expert curation of what each TACO class is, in regulatory terms.

One row per TACO class. Each row records:

  materials   the regulatory material or materials the class is consistent with.
              More than one entry means the perception class does not determine
              the regulatory material. That is recorded, never resolved by guessing.
  form        "rigid", "flexible", "foam" or None. Only meaningful for plastic, where
              pEPR (years 2 to 4) and RAM 2027 both split on it.
  format      the format word used to look for literal support in a regulator's own
              published format list.
  packaging   whether the class is packaging. pEPR and RAM 2027 are packaging-scoped
              schemes and have no cell for a class that is not packaging.
  note        curation rationale, carried through to the mapping as a comment.

Materials use the pEPR category names so the crosswalk to that scheme is direct:
aluminium, steel, glass, paper-and-card, fibre-based-composite, plastic, wood, other.
"food" and "unknown" are local and map to no pEPR category by design.
"""

# taco_id: (materials, form, format, packaging, note)
TACO_CURATION: dict[int, tuple[list[str], str | None, str | None, bool, str]] = {
    0: (["aluminium"], None, "foil trays", True,
        "Household aluminium foil. RAM 2027 lists foil trays under aluminium."),
    1: (["other"], None, None, False,
        "Portable battery. Out of scope for packaging schemes; a separate producer "
        "responsibility regime applies."),
    2: (["aluminium"], None, "blister pack", True,
        "TACO names the material as aluminium. Blister packs are commonly aluminium "
        "and plastic laminates, so the single-material reading is uncertain."),
    3: (["fibre-based-composite"], None, "blister pack", True,
        "Card and plastic laminate, which is what fibre-based composite denotes."),
    4: (["plastic"], "rigid", "bottles", True, "RAM 2027 lists bottles under plastic rigids."),
    5: (["plastic"], "rigid", "bottles", True, "RAM 2027 lists bottles under plastic rigids."),
    6: (["glass"], None, "bottles", True, "RAM 2027 lists bottles under glass."),
    7: (["plastic"], "rigid", "caps", True, "RAM 2027 lists caps under plastic rigids."),
    8: (["aluminium", "steel"], None, "bottle lids", True,
        "Both RAM 2027 aluminium and RAM 2027 steel list bottle lids. Vision alone "
        "does not separate the two metals."),
    9: (["glass"], None, None, False,
        "Broken glass is not necessarily packaging and is handled as a glass waste "
        "stream rather than a packaging item."),
    10: (["steel"], None, "tins", True, "RAM 2027 lists food containers and tins under steel."),
    11: (["aluminium", "steel"], None, "aerosols", True,
         "Both RAM 2027 aluminium and RAM 2027 steel list aerosols."),
    12: (["aluminium", "steel"], None, "cans", True,
         "Both RAM 2027 aluminium and RAM 2027 steel list cans. Drinks cans are "
         "predominantly aluminium in the UK, but the class does not say so."),
    13: (["paper-and-card"], None, "paperboard", True,
         "Cardboard tube. Closest published format is paperboard."),
    14: (["paper-and-card", "fibre-based-composite"], None, "cardboard boxes", True,
         "An unqualified carton may be plain board or a fibre-based composite. The "
         "distinction changes the pEPR category and the RAM outcome."),
    15: (["paper-and-card"], None, "moulded fibre", True,
         "RAM 2027 lists moulded fibre under paper or board."),
    16: (["fibre-based-composite"], None, "milk cartons", True,
         "Liquid carton. RAM 2027 assesses these as fibre-based composite liquid cartons."),
    17: (["paper-and-card"], None, "corrugated cardboard", True,
         "RAM 2027 lists corrugated cardboard under paper or board."),
    18: (["fibre-based-composite", "paper-and-card"], None, "dry food packaging", True,
         "A meal carton may be barrier-lined board or plain board."),
    19: (["paper-and-card"], None, "cardboard boxes", True,
         "RAM 2027 lists cardboard boxes under paper or board."),
    20: (["fibre-based-composite"], None, "coffee cups", True,
         "RAM 2027 lists coffee cups under fibre-based composite non-liquid cartons."),
    21: (["plastic"], "rigid", None, True,
         "Disposable cup. No published RAM format list names cups under plastic."),
    22: (["plastic"], "foam", None, True,
         "Expanded polystyrene cup. No published RAM plastic format list names foam."),
    23: (["glass"], None, None, False, "Drinkware, not packaging."),
    24: (["plastic"], "rigid", None, True, "Disposable cup, material unqualified."),
    25: (["food"], None, None, False,
         "Food waste. Not packaging; a separately collected stream under Simpler Recycling."),
    26: (["glass"], None, "jars", True, "RAM 2027 lists jars under glass."),
    27: (["plastic"], "rigid", "rigid lids", True,
         "RAM 2027 lists rigid lids under plastic rigids."),
    28: (["aluminium", "steel"], None, "closures", True,
         "Both RAM 2027 aluminium and RAM 2027 steel list closures."),
    29: (["plastic"], None, None, True,
         "Unqualified plastic. Rigid versus flexible is undetermined, which is exactly "
         "the split pEPR years 2 to 4 and RAM 2027 both require."),
    30: (["paper-and-card"], None, None, False,
         "Printed matter, not packaging."),
    31: (["paper-and-card"], None, None, False,
         "Tissues are neither packaging nor accepted in the dry recyclable stream."),
    32: (["paper-and-card"], None, "flexible paper packaging", True,
         "RAM 2027 lists flexible paper packaging under paper or board."),
    33: (["paper-and-card"], None, None, False, "Loose paper, not packaging."),
    34: (["paper-and-card"], None, "flexible paper packaging", True,
         "RAM 2027 lists flexible paper packaging under paper or board."),
    35: (["fibre-based-composite"], None, None, True,
         "Plastic-laminated paper bag, which is a fibre-based composite."),
    36: (["plastic"], "flexible", "lidding film", True,
         "RAM 2027 lists lidding film under plastic flexibles."),
    37: (["plastic"], "flexible", "multipack rings", True,
         "RAM 2027 lists multipack rings under plastic flexibles, notwithstanding that "
         "the item is not intuitively flexible."),
    38: (["plastic"], "flexible", "bags", False,
         "A bin liner is not packaging of a product."),
    39: (["plastic"], "flexible", "wrappers", True,
         "RAM 2027 lists wrappers under plastic flexibles."),
    40: (["plastic"], "flexible", "bags", True, "RAM 2027 lists bags under plastic flexibles."),
    41: (["plastic"], "flexible", "bags", True, "RAM 2027 lists bags under plastic flexibles."),
    42: (["plastic"], "flexible", "crisp packets", True,
         "RAM 2027 lists crisp packets under plastic flexibles."),
    43: (["plastic"], "rigid", "tubs", True, "RAM 2027 lists tubs under plastic rigids."),
    44: (["plastic"], "rigid", None, False, "Reusable food storage, not packaging."),
    45: (["plastic"], "rigid", "trays", True, "RAM 2027 lists trays under plastic rigids."),
    46: (["plastic"], "foam", None, True,
         "Expanded polystyrene food container. Not named in any RAM plastic format list."),
    47: (["plastic"], "rigid", None, True, "Plastic container, format unqualified."),
    48: (["plastic"], None, None, False, "Personal protective item, not packaging."),
    49: (["plastic"], None, None, False, "Single-use cutlery, not packaging."),
    50: (["aluminium"], None, None, True,
         "Ring pull from a drinks can. No published format list names it."),
    51: (["other"], None, "natural fibres", False, "Rope, not packaging."),
    52: (["aluminium", "steel"], None, None, False,
         "Scrap metal, not packaging, and the metal is unspecified."),
    53: (["other"], None, "leather", False, "Footwear, not packaging."),
    54: (["plastic", "aluminium"], "rigid", "tubes", True,
         "Both RAM 2027 plastic rigids and RAM 2027 aluminium list tubes."),
    55: (["plastic"], "rigid", None, False, "Single-use straw, not packaging."),
    56: (["paper-and-card"], None, None, False, "Single-use straw, not packaging."),
    57: (["plastic"], "foam", None, False,
         "Fragment of expanded polystyrene. Origin unknown, so packaging status is not "
         "established."),
    58: (["unknown"], None, None, False,
         "Unlabeled litter. Carries no material information at all."),
    59: (["other"], None, None, False, "Cigarette butt, not packaging."),
}

# ---------------------------------------------------------------------------
# Channel-specific target rules.
# ---------------------------------------------------------------------------

# RAM 2027 assessed group per (material, form). Plastic and fibre-based composite are
# the two materials RAM splits, and it splits them on different axes.
RAM_TARGET = {
    ("paper-and-card", None): "paper-or-board",
    ("fibre-based-composite", None): None,   # resolved by format: liquid or non-liquid
    ("plastic", "rigid"): "plastic-rigids",
    ("plastic", "flexible"): "plastic-flexibles",
    ("plastic", "foam"): None,               # RAM names no foam format
    ("plastic", None): None,                 # rigid or flexible undetermined
    ("steel", None): "steel",
    ("aluminium", None): "aluminium",
    ("glass", None): "glass",
    ("wood", None): "wood",
    ("other", None): "other-materials",
}
RAM_FBC_LIQUID_FORMATS = {"milk cartons", "juice cartons", "soup cartons",
                          "plant-based drink cartons", "soap cartons", "detergent cartons"}

# Simpler Recycling is material-scoped and covers all workplace waste, not only
# packaging, so classes that pEPR cannot see still land somewhere here.
SIMPLER_TARGET = {
    "glass": "glass",
    "aluminium": "metal",
    "steel": "metal",
    "paper-and-card": "paper-and-card",
    "plastic": "plastic",
    "food": "food-waste",
    "fibre-based-composite": None,   # not named in any stream: see NOT_NAMED below
    "wood": None,
    "other": "residual",
    "unknown": "residual",
}
# Classes the guidance explicitly excludes from the dry recyclable stream.
SIMPLER_RESIDUAL_IDS = {31, 57, 58, 59, 9}

# EWC six-digit codes. 15 01 xx is packaging; 20 01 xx is separately collected
# municipal fractions; 20 03 01 is mixed municipal waste.
EWC_PACKAGING = {
    "paper-and-card": "15_01_01",
    "plastic": "15_01_02",
    "wood": "15_01_03",
    "aluminium": "15_01_04",   # "metallic packaging": no aluminium/steel split exists
    "steel": "15_01_04",
    "fibre-based-composite": "15_01_05",   # composite packaging
    "glass": "15_01_07",
    "other": "15_01_06",       # mixed packaging
}
EWC_MUNICIPAL = {
    "paper-and-card": "20_01_01",
    "glass": "20_01_02",
    "food": "20_01_08",
    "plastic": "20_01_39",
    "aluminium": "20_01_40",
    "steel": "20_01_40",
    "other": "20_03_01",
    "unknown": "20_03_01",
    "fibre-based-composite": "20_03_01",
}

# The operational questions the crosswalk is asked to support. Each names the TACO
# classes that must remain distinguishable for the question to be answerable.
ANSWERABILITY = [
    ("Q1 plastic bottles versus plastic trays and tubs",
     "Deposit return and PRF sorting both turn on this split.", [5, 4], [45, 43]),
    ("Q2 flexible film versus rigid plastic",
     "RAM 2027 gives flexibles a maximum outcome of Amber and rigids up to Green, so "
     "fee modulation depends on the split.", [36, 39, 42, 40], [5, 45, 43, 27]),
    ("Q3 aluminium versus steel packaging",
     "pEPR sets separate base fees per metal.", [0, 50], [10]),
    ("Q4 fibre-based composite versus plain board",
     "Liquid cartons cannot achieve Green under RAM 2027; plain board can.", [16, 20], [17, 19]),
    ("Q5 drinks cans versus food cans",
     "Different reprocessing routes and different deposit return scope.", [12], [10]),
    ("Q6 expanded polystyrene versus other plastic",
     "EPS has no kerbside route in most UK systems.", [22, 46, 57], [5, 45]),
    ("Q7 paper cups versus paper packaging",
     "Cups need a separate reprocessing route.", [20], [34, 32]),
    ("Q8 packaging versus non-packaging in the same material",
     "pEPR liability attaches only to packaging.", [5, 45], [44, 55]),
    ("Q9 crisp packets versus other flexibles",
     "Metallised film is a distinct sortation problem.", [42], [40, 41]),
    ("Q10 glass bottles versus glass jars",
     "Colour and format both affect remelt value.", [6], [26]),
]
