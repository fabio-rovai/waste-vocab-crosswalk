"""Emit SKOS concept schemes for one perception vocabulary and four reporting channels.

Source side
  taco     TACO, 60 annotated litter classes under 28 supercategories (MIT)

Target side
  ewc      the EWC/List of Waste codes that carry municipal and packaging
           composition, taken from ewc-onto rather than retyped
  epr      the pEPR packaging and waste categories producers report against
  ram      the RAM 2027 assessed material and format groups
  simpler  the Simpler Recycling mandatory collection streams
  dwt      the composition-bearing fields of the digital waste tracking receipt

Each scheme records its own source URL, publisher and licence.
"""
from __future__ import annotations

import json
import os

from rdflib import Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import DCTERMS, OWL, SKOS, XSD

from vocab_data import (
    DWT_COMPOSITION_FIELDS,
    DWT_PHYSICAL_FORMS,
    EPR_CATEGORIES,
    EPR_SUBCATEGORIES,
    EWC_CHAPTERS_IN_SCOPE,
    RAM_CATEGORIES,
    RAM_STAGES,
    SIMPLER_DRY_MATERIALS,
    SIMPLER_STREAMS,
    SOURCES,
)

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(HERE, "data", "raw")
VOCAB = os.path.join(HERE, "vocab")

BASE = "https://vocab.tesseract.academy/waste/"
W = Namespace(BASE)
EWCO = Namespace("https://w3id.org/ewc-onto/")


def new_graph() -> Graph:
    g = Graph()
    g.bind("skos", SKOS)
    g.bind("dct", DCTERMS)
    g.bind("owl", OWL)
    g.bind("w", W)
    g.bind("ewco", EWCO)
    return g


def scheme(g: Graph, key: str, label: str) -> URIRef:
    uri = W[f"scheme/{key}"]
    src = SOURCES[key]
    g.add((uri, RDF.type, SKOS.ConceptScheme))
    g.add((uri, SKOS.prefLabel, Literal(label, lang="en")))
    g.add((uri, DCTERMS.title, Literal(src["title"], lang="en")))
    g.add((uri, DCTERMS.source, URIRef(src["url"])))
    g.add((uri, DCTERMS.publisher, Literal(src["publisher"], lang="en")))
    g.add((uri, DCTERMS.license, Literal(src["licence"])))
    return uri


def concept(g: Graph, uri: URIRef, sch: URIRef, label: str,
            broader: URIRef | None = None, note: str | None = None,
            examples: list[str] | None = None) -> URIRef:
    g.add((uri, RDF.type, SKOS.Concept))
    g.add((uri, SKOS.prefLabel, Literal(label, lang="en")))
    g.add((uri, SKOS.inScheme, sch))
    if broader is not None:
        g.add((uri, SKOS.broader, broader))
        g.add((broader, SKOS.narrower, uri))
    else:
        g.add((sch, SKOS.hasTopConcept, uri))
        g.add((uri, SKOS.topConceptOf, sch))
    if note:
        g.add((uri, SKOS.scopeNote, Literal(note, lang="en")))
    for ex in examples or []:
        g.add((uri, SKOS.example, Literal(ex, lang="en")))
    return uri


def build_taco() -> Graph:
    """TACO's 60 classes, with the annotation count for each as an empirical weight."""
    g = new_graph()
    sch = scheme(g, "taco", "TACO litter classes (perception vocabulary)")
    ann = json.load(open(os.path.join(RAW, "taco", "data", "annotations.json")))
    counts: dict[int, int] = {}
    for a in ann["annotations"]:
        counts[a["category_id"]] = counts.get(a["category_id"], 0) + 1

    supers: dict[str, URIRef] = {}
    for c in ann["categories"]:
        sup = c["supercategory"]
        if sup not in supers:
            supers[sup] = concept(
                g, W[f"taco/super/{slug(sup)}"], sch, sup,
                note="TACO supercategory: a grouping of annotated litter classes.")
        uri = concept(g, W[f"taco/class/{c['id']}"], sch, c["name"], broader=supers[sup])
        n = counts.get(c["id"], 0)
        g.add((uri, W.annotationCount, Literal(n, datatype=XSD.integer)))
        g.add((uri, W.tacoCategoryId, Literal(c["id"], datatype=XSD.integer)))
    return g


# Upstream defect in ewc-onto v2025-07-08, found by the closed-world gate in
# src/validate.py: three classes carry their English label with the German language tag,
# so an English-language query cannot see them. One of the three is 20 03 01, mixed
# municipal waste, which is the most heavily used municipal code in the catalogue.
# The correction is applied here and recorded, not silently absorbed.
EWC_LANGUAGE_TAG_CORRECTIONS = {
    "W03_02_05": "other wood preservatives containing hazardous substances",
    "W10_03": "wastes from aluminium thermal metallurgy",
    "W20_03_01": "mixed municipal waste",
}


def build_ewc() -> Graph:
    """The in-scope EWC codes, lifted from ewc-onto with its own English labels."""
    src = Graph()
    src.parse(os.path.join(RAW, "ewc-onto.ttl"), format="turtle")
    g = new_graph()
    sch = scheme(g, "ewc", "EWC / List of Waste codes carrying municipal and packaging composition")

    kept = 0
    corrected = []
    for s in src.subjects(RDF.type, OWL.Class):
        local = str(s).replace(str(EWCO), "")
        if not local.startswith("W"):
            continue
        code_part = local[1:]
        if not any(code_part.startswith(ch) for ch in EWC_CHAPTERS_IN_SCOPE):
            continue
        if code_part.count("_") != 2:  # six-digit entries only
            continue
        labels = [o for o in src.objects(s, RDFS.label) if o.language == "en"]
        if not labels and local in EWC_LANGUAGE_TAG_CORRECTIONS:
            expected = EWC_LANGUAGE_TAG_CORRECTIONS[local]
            de_labels = [str(o) for o in src.objects(s, RDFS.label)]
            assert expected in de_labels, (
                f"correction for {local} no longer matches upstream: {de_labels}")
            labels = [Literal(expected, lang="en")]
            corrected.append(local)
        if not labels:
            continue
        code = code_part.replace("_", " ")
        uri = W[f"ewc/{code_part}"]
        concept(g, uri, sch, str(labels[0]),
                note=f"EWC code {code}. Six-digit entry in chapter {code_part[:5].replace('_', ' ')}.")
        g.add((uri, SKOS.notation, Literal(code)))
        g.add((uri, SKOS.exactMatch, s))
        if local in corrected:
            g.add((uri, SKOS.editorialNote, Literal(
                "English label recovered from an upstream entry where it carried the "
                "German language tag (ewc-onto v2025-07-08).", lang="en")))
        kept += 1
    print(f"  ewc: {kept} six-digit codes in chapters {', '.join(EWC_CHAPTERS_IN_SCOPE)}"
          f"; {len(corrected)} language-tag corrections applied: {', '.join(corrected) or 'none'}")
    return g


def build_epr() -> Graph:
    g = new_graph()
    sch = scheme(g, "epr", "pEPR packaging and waste categories")
    tops: dict[str, URIRef] = {}
    for key, label in EPR_CATEGORIES:
        tops[key] = concept(g, W[f"epr/{key}"], sch, label,
                            note="Packaging and waste category reported under pEPR in all "
                                 "reporting years.")
    for key, label, parent, note in EPR_SUBCATEGORIES:
        concept(g, W[f"epr/{key}"], sch, label, broader=tops[parent], note=note)
    return g


def build_ram() -> Graph:
    g = new_graph()
    sch = scheme(g, "ram", "RAM 2027 assessed material and format groups")
    for key, label, rag, formats in RAM_CATEGORIES:
        uri = concept(
            g, W[f"ram/{key}"], sch, label,
            note="Assessed group under RAM 2027. Permitted outcomes: " + ", ".join(rag) + ".",
            examples=formats)
        for outcome in rag:
            # Controlled code, not prose, so no language tag.
            g.add((uri, W.permittedOutcome, Literal(outcome)))
    for stage in RAM_STAGES:
        g.add((sch, W.assessmentStage, Literal(stage, lang="en")))
    return g


def build_simpler() -> Graph:
    g = new_graph()
    sch = scheme(g, "simpler", "Simpler Recycling mandatory collection streams (England, workplaces)")
    tops: dict[str, URIRef] = {}
    for key, label, _parent, examples in SIMPLER_STREAMS:
        tops[key] = concept(g, W[f"simpler/{key}"], sch, label,
                            note="Stream that must be collected separately.", examples=examples)
    for key, label, parent, examples in SIMPLER_DRY_MATERIALS:
        concept(g, W[f"simpler/{key}"], sch, label, broader=tops[parent],
                note="Material named within the dry recyclable stream.", examples=examples)
    return g


def build_dwt() -> Graph:
    g = new_graph()
    sch = scheme(g, "dwt", "Digital waste tracking receipt: composition-bearing fields")
    for key, label, mandatory, note in DWT_COMPOSITION_FIELDS:
        uri = concept(g, W[f"dwt/{key}"], sch, label, note=note)
        g.add((uri, W.mandatory, Literal(mandatory, datatype=XSD.boolean)))
    pf = W["dwt/physical-form"]
    for val in DWT_PHYSICAL_FORMS:
        g.add((pf, SKOS.example, Literal(val, lang="en")))
    return g


def slug(s: str) -> str:
    out = "".join(ch.lower() if ch.isalnum() else "-" for ch in s)
    while "--" in out:
        out = out.replace("--", "-")
    return out.strip("-")


def main() -> None:
    os.makedirs(VOCAB, exist_ok=True)
    builders = {
        "taco": build_taco, "ewc": build_ewc, "epr": build_epr,
        "ram": build_ram, "simpler": build_simpler, "dwt": build_dwt,
    }
    summary = {}
    for name, fn in builders.items():
        g = fn()
        path = os.path.join(VOCAB, f"{name}.ttl")
        g.serialize(destination=path, format="turtle")
        n_concepts = len(set(g.subjects(RDF.type, SKOS.Concept)))
        summary[name] = {"concepts": n_concepts, "triples": len(g)}
        print(f"{name:8s} concepts={n_concepts:4d} triples={len(g):5d} -> vocab/{name}.ttl")
    with open(os.path.join(HERE, "results", "vocab_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    main()
