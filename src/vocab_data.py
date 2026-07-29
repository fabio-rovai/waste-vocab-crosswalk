"""Transcribed vocabulary content, with the source for every scheme.

Every label here is transcribed from the publisher's own page, listed in SOURCES.
Nothing in this file is inferred: where a regulator does not define something (for
example, RAM 2027 gives no formal definition of "rigid" versus "flexible"), that
absence is recorded rather than filled in.
"""

SOURCES = {
    "epr": {
        "title": "PackUK: specifying material subcategories under regulation 7(11)",
        "url": "https://www.gov.uk/government/publications/packuk-specifying-material-"
               "subcategories-under-regulation-7-11/packuk-specifying-material-"
               "subcategories-under-regulation-7-11",
        "publisher": "PackUK / Department for Environment, Food and Rural Affairs",
        "licence": "Open Government Licence v3.0",
    },
    "ram": {
        "title": "RAM 2027 materials assessment guidance",
        "url": "https://www.gov.uk/government/publications/assess-packaging-recyclability-"
               "recyclability-assessment-methodology-ram-2027/ram-2027-materials-assessment-guidance",
        "publisher": "PackUK / Department for Environment, Food and Rural Affairs",
        "licence": "Open Government Licence v3.0",
    },
    "simpler": {
        "title": "Simpler Recycling: workplace recycling in England",
        "url": "https://www.gov.uk/guidance/simpler-recycling-workplace-recycling-in-england",
        "publisher": "Department for Environment, Food and Rural Affairs",
        "licence": "Open Government Licence v3.0",
    },
    "dwt": {
        "title": "Digital waste tracking: receipt data definitions",
        "url": "https://defra.github.io/waste-tracking-service/production/receipt-data-definitions/",
        "publisher": "Department for Environment, Food and Rural Affairs",
        "licence": "Open Government Licence v3.0",
    },
    "ewc": {
        "title": "European Waste Catalogue Ontology (ewc-onto) v2025-07-08",
        "url": "https://doi.org/10.5281/zenodo.15348556",
        "publisher": "Kim Schmidt, Marco Selig, Alexandr Uciteli (DBFZ)",
        "licence": "CC BY 4.0",
    },
    "taco": {
        "title": "TACO: Trash Annotations in Context",
        "url": "https://github.com/pedropro/TACO",
        "publisher": "Pedro F. Proenca and Pedro Simoes",
        "licence": "MIT (annotations)",
    },
}

# ---------------------------------------------------------------------------
# pEPR packaging and waste categories. Eight categories in all reporting years.
# Plastic splits into rigid and flexible for large producers in years 2 to 4.
# The source states no formal definition of rigid or flexible is given.
# ---------------------------------------------------------------------------
EPR_CATEGORIES = [
    ("aluminium", "Aluminium"),
    ("fibre-based-composite", "Fibre-based composite"),
    ("glass", "Glass"),
    ("paper-and-card", "Paper and card"),
    ("plastic", "Plastic"),
    ("steel", "Steel"),
    ("wood", "Wood"),
    ("other", "Other"),
]
EPR_SUBCATEGORIES = [
    ("plastic-rigid", "plastic - rigid", "plastic",
     "Large producers and compliance schemes only, reporting years 2 to 4. "
     "The source gives no formal definition of rigid."),
    ("plastic-flexible", "plastic - flexible", "plastic",
     "Large producers and compliance schemes only, reporting years 2 to 4. "
     "The source gives no formal definition of flexible."),
]

# ---------------------------------------------------------------------------
# RAM 2027. Eight material categories, of which fibre-based composite and plastic
# are each assessed as two format groups, giving ten assessed groups. Formats and
# permitted red/amber/green outcomes are transcribed from the guidance.
# ---------------------------------------------------------------------------
RAM_CATEGORIES = [
    ("paper-or-board", "paper or board", ["Green", "Amber", "Red"],
     ["cardboard boxes", "corrugated cardboard", "paperboard",
      "flexible paper packaging", "moulded fibre"]),
    ("fbc-liquid-cartons", "fibre-based composite materials - liquid cartons",
     ["Amber", "Red"],
     ["milk cartons", "juice cartons", "soup cartons", "plant-based drink cartons",
      "soap cartons", "detergent cartons"]),
    ("fbc-non-liquid-cartons", "fibre-based composite materials - non-liquid cartons",
     ["Green", "Amber", "Red"],
     ["dry food packaging", "snack boxes", "cereal boxes", "moisture-protection boxes",
      "moulded fibre packs", "coffee cups"]),
    ("plastic-flexibles", "plastic - flexibles", ["Amber", "Red"],
     ["bags", "pouches", "envelopes", "sachets", "sleeves", "wrappers", "lidding film",
      "crisp packets", "multipack rings"]),
    ("plastic-rigids", "plastic - rigids", ["Green", "Amber", "Red"],
     ["bottles", "pots", "tubs", "trays", "punnets", "rigid lids", "tubes", "caps",
      "cable ties", "strapping"]),
    ("steel", "steel", ["Green", "Amber", "Red"],
     ["food containers", "tins", "aerosols", "cans", "bottle lids", "rigid containers",
      "closures"]),
    ("aluminium", "aluminium", ["Green", "Amber", "Red"],
     ["food containers", "bottle lids", "tubes", "bottles", "cans", "rigid containers",
      "closures", "aerosols", "foil trays"]),
    ("glass", "glass", ["Green", "Amber", "Red"],
     ["bottles", "jars", "perfume bottles", "cosmetics containers"]),
    ("wood", "wood", ["Amber", "Red"],
     ["decorative components", "food trays", "wooden batons", "pallets"]),
    ("other-materials", "other materials", ["Amber", "Red"],
     ["textiles", "cork", "bamboo", "ceramic", "copper", "hemp", "rubber", "silicone",
      "bagasse", "natural fibres", "leather", "stone"]),
]
RAM_STAGES = ["Collection", "Sortation", "Reprocessing", "Application"]

# ---------------------------------------------------------------------------
# Simpler Recycling, workplace recycling in England. Three mandatory streams; the
# dry recyclable stream names four materials, each with example sub-materials.
# ---------------------------------------------------------------------------
SIMPLER_STREAMS = [
    ("dry-recyclable", "Dry recyclable materials", None, []),
    ("food-waste", "Food waste", None,
     ["food leftovers", "banana skins", "apple cores", "coffee grounds", "tea bags",
      "waste from food preparation", "onion skins"]),
    ("residual", "Non-recyclable waste (residual)", None, []),
]
SIMPLER_DRY_MATERIALS = [
    ("glass", "Glass", "dry-recyclable",
     ["drinks bottles", "rinsed empty food jars"]),
    ("metal", "Metal", "dry-recyclable",
     ["drinks cans", "rinsed empty food tins", "empty aerosols", "aluminium foil",
      "aluminium food trays", "aluminium tubes"]),
    ("plastic", "Plastic", "dry-recyclable",
     ["rinsed empty food containers", "pots", "tubs", "trays", "tubes", "bottles",
      "cartons"]),
    ("paper-and-card", "Paper and card", "dry-recyclable",
     ["newspapers", "envelopes", "boxes", "cardboard food packaging"]),
]

# ---------------------------------------------------------------------------
# Digital waste tracking, phase 1 receipt. Only the fields that carry information
# about what the waste is are listed; carrier, broker and receiver blocks are not
# composition-bearing and are out of scope for this crosswalk.
# ---------------------------------------------------------------------------
DWT_COMPOSITION_FIELDS = [
    ("ewc-code", "EWC code", True,
     "A 6-digit code that classifies and describes the waste. Multiple codes allowed "
     "per load. This is the only controlled composition vocabulary in the schema."),
    ("waste-description", "Waste description", True,
     "Free text: physical characteristics, composition and whether potentially "
     "hazardous. Not a controlled vocabulary."),
    ("physical-form", "Physical form", True,
     "One of six values. Orthogonal to material identity."),
    ("weight-amount", "Weight - amount", True, "Quantity, not composition."),
    ("weight-unit", "Weight - unit of measurement", True,
     "Kilograms, grams or tonnes."),
    ("weight-estimated", "Is the waste weight estimated?", True, "Quality flag."),
    ("pops-present", "Does waste contain POPs?", True, "Hazard flag, not material identity."),
    ("hazardous", "Is the waste hazardous?", True, "Hazard flag, not material identity."),
    ("disposal-recovery-code", "Disposal/recovery code", True,
     "At least one D or R code per EWC code. Describes treatment, not material."),
]
DWT_PHYSICAL_FORMS = ["Gas", "Liquid", "Solid", "Powder", "Sludge", "Mixed"]

# The EWC chapters that carry municipal and packaging composition. Pulled from
# ewc-onto rather than transcribed, so the labels are the catalogue's own.
EWC_CHAPTERS_IN_SCOPE = ("15_01", "20_01", "20_03")
