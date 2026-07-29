"""Release gate: SHACL conformance plus a closed-world reference check.

Two gates, both of which must pass before anything here is published.

  1. SHACL: the vocabularies conform to shapes/waste-shapes.ttl.
  2. Closed world: every identifier used in an SSSOM mapping resolves to a concept that
     actually exists in the vocabularies. An open-world RDF store will happily accept a
     mapping to a concept that was never defined; that is the failure mode this catches.

Exit code is non-zero if either gate fails, so it can be wired into CI.
"""
from __future__ import annotations

import json
import os
import sys

from pyshacl import validate as shacl_validate
from rdflib import Graph, RDF
from rdflib.namespace import SKOS

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOCAB = os.path.join(HERE, "vocab")
MAPPINGS = os.path.join(HERE, "mappings")
RESULTS = os.path.join(HERE, "results")
SHAPES = os.path.join(HERE, "shapes", "waste-shapes.ttl")
BASE = "https://vocab.tesseract.academy/waste/"

SCHEMES = ("taco", "ewc", "epr", "ram", "simpler", "dwt")
CHANNELS = ("ewc", "epr", "ram", "simpler")


def combined() -> Graph:
    g = Graph()
    for name in SCHEMES:
        g.parse(os.path.join(VOCAB, f"{name}.ttl"), format="turtle")
    return g


def known_ids(g: Graph) -> set[str]:
    """Concept identifiers in the compact form the SSSOM files use, e.g. 'epr:plastic'."""
    out = set()
    for c in g.subjects(RDF.type, SKOS.Concept):
        s = str(c)
        if s.startswith(BASE):
            out.add(s[len(BASE):].replace("/", ":", 1))
    return out


def read_sssom(path: str) -> list[dict]:
    rows = [l.rstrip("\n") for l in open(path) if not l.startswith("#")]
    hdr = rows[0].split("\t")
    return [dict(zip(hdr, r.split("\t"))) for r in rows[1:] if r.strip()]


def main() -> int:
    g = combined()
    shapes = Graph().parse(SHAPES, format="turtle")
    conforms, _results_graph, results_text = shacl_validate(
        g, shacl_graph=shapes, inference="none", advanced=True, abort_on_first=False)

    report = {"shacl_conforms": bool(conforms), "triples": len(g),
              "concepts": len(set(g.subjects(RDF.type, SKOS.Concept)))}
    if not conforms:
        report["shacl_report"] = results_text

    ids = known_ids(g)
    taco_ids = {f"taco:{int(o)}" for o in g.objects(None, None)
                if getattr(o, "datatype", None) and str(o).isdigit()}
    # Subject identifiers are taco:<category_id>; build the permitted set explicitly.
    from rdflib import Namespace
    W = Namespace(BASE)
    taco_ids = {f"taco:{int(o)}" for o in g.objects(None, W.tacoCategoryId)}

    dangling_objects, dangling_subjects, unmapped = [], [], 0
    per_channel = {}
    for ch in CHANNELS:
        rows = read_sssom(os.path.join(MAPPINGS, f"taco-to-{ch}.sssom.tsv"))
        d_o = d_s = 0
        for r in rows:
            if r["subject_id"] not in taco_ids:
                dangling_subjects.append((ch, r["subject_id"]))
                d_s += 1
            oid = r["object_id"].strip()
            if not oid:
                if r["predicate_id"] != "sssom:NoMapping":
                    dangling_objects.append((ch, "<empty object on a real mapping>"))
                    d_o += 1
                else:
                    unmapped += 1
                continue
            if oid not in ids:
                dangling_objects.append((ch, oid))
                d_o += 1
        per_channel[ch] = {"rows": len(rows), "dangling_subjects": d_s, "dangling_objects": d_o}

    report["closed_world"] = {
        "per_channel": per_channel,
        "dangling_subject_refs": len(dangling_subjects),
        "dangling_object_refs": len(dangling_objects),
        "no_mapping_rows": unmapped,
        "examples": [f"{c}: {i}" for c, i in (dangling_subjects + dangling_objects)[:10]],
    }
    report["gate_passed"] = bool(conforms) and not dangling_subjects and not dangling_objects

    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "validation.json"), "w") as fh:
        json.dump(report, fh, indent=2)

    print(f"triples={report['triples']} concepts={report['concepts']}")
    print(f"SHACL conforms: {report['shacl_conforms']}")
    if not conforms:
        print(results_text[:3000])
    print(f"dangling subject refs: {len(dangling_subjects)}")
    print(f"dangling object refs:  {len(dangling_objects)}")
    for c, i in (dangling_subjects + dangling_objects)[:10]:
        print(f"   {c}: {i}")
    print(f"sssom:NoMapping rows:  {unmapped}")
    print(f"\nGATE: {'PASS' if report['gate_passed'] else 'FAIL'}")
    return 0 if report["gate_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
