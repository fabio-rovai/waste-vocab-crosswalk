"""Turn a belt composition into the four UK returns, with honest uncertainty.

Commercial waste analytics emit a regulatory return as a point estimate. This engine
emits the same return as an interval, because the crosswalk it has to pass through is
not a function: some perception classes do not determine which regulatory category they
belong to, so the true figure is bounded rather than known.

For each reported category the engine gives:

  certain      mass from classes that can only be this category
  possible     additional mass from classes that might be this category
  interval     [certain, certain + possible]
  provenance   the mapping rows responsible, with their justification

Mass that no channel category can represent is reported separately rather than being
quietly dropped into "other", which is what makes a return look complete when it is not.
"""
from __future__ import annotations

import argparse
import json
import os
from collections import defaultdict

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAPPINGS = os.path.join(HERE, "mappings")
RESULTS = os.path.join(HERE, "results")
CHANNELS = ("ewc", "epr", "ram", "simpler")
OUT_OF_SCOPE = "OUT_OF_SCOPE"


def read_sssom(channel: str) -> list[dict]:
    path = os.path.join(MAPPINGS, f"taco-to-{channel}.sssom.tsv")
    rows = [l.rstrip("\n") for l in open(path) if not l.startswith("#")]
    hdr = rows[0].split("\t")
    return [dict(zip(hdr, r.split("\t"))) for r in rows[1:] if r.strip()]


def load_alignment(channel: str) -> dict[str, list[dict]]:
    """subject_id -> the mapping rows for it (more than one means undetermined)."""
    out: dict[str, list[dict]] = defaultdict(list)
    for r in read_sssom(channel):
        out[r["subject_id"]].append(r)
    return out


def report(composition: dict[str, float], channel: str) -> dict:
    """Compute one channel's return from a composition keyed by taco:<id>."""
    align = load_alignment(channel)
    total = sum(composition.values())

    certain: dict[str, float] = defaultdict(float)
    possible: dict[str, float] = defaultdict(float)
    provenance: dict[str, list[dict]] = defaultdict(list)
    unrepresentable = 0.0
    unrepresentable_detail: list[dict] = []
    undetermined_mass = 0.0
    unknown_subjects: list[str] = []

    for subject, mass in composition.items():
        rows = align.get(subject)
        if not rows:
            unknown_subjects.append(subject)
            continue
        real = [r for r in rows if r["predicate_id"] != "sssom:NoMapping"]
        if not real:
            unrepresentable += mass
            unrepresentable_detail.append({
                "subject_id": subject, "subject_label": rows[0]["subject_label"],
                "mass": mass, "reason": rows[0]["comment"],
            })
            continue

        if len(real) == 1:
            r = real[0]
            certain[r["object_id"]] += mass
            provenance[r["object_id"]].append({
                "subject_id": subject, "subject_label": r["subject_label"],
                "mass": mass, "determinacy": "determined",
                "justification": r["mapping_justification"],
                "confidence": r["confidence"],
            })
        else:
            undetermined_mass += mass
            for r in real:
                possible[r["object_id"]] += mass
                provenance[r["object_id"]].append({
                    "subject_id": subject, "subject_label": r["subject_label"],
                    "mass": mass, "determinacy": "undetermined",
                    "candidates": [x["object_id"] for x in real],
                    "justification": r["mapping_justification"],
                    "confidence": r["confidence"],
                })

    lines = []
    for cat in sorted(set(certain) | set(possible)):
        c, p = certain.get(cat, 0.0), possible.get(cat, 0.0)
        lines.append({
            "category": cat,
            "label": next((x["object_label"] for x in read_sssom(channel)
                           if x["object_id"] == cat), cat),
            "certain": round(c, 3),
            "possible_additional": round(p, 3),
            "interval": [round(c, 3), round(c + p, 3)],
            "width_as_share_of_total": round(p / total, 4) if total else 0.0,
            "provenance": provenance[cat],
        })
    lines.sort(key=lambda x: -x["interval"][1])

    return {
        "channel": channel,
        "total_input_mass": round(total, 3),
        "reported_categories": len(lines),
        "mass_not_representable": round(unrepresentable, 3),
        "share_not_representable": round(unrepresentable / total, 4) if total else 0.0,
        "mass_in_undetermined_classes": round(undetermined_mass, 3),
        "share_in_undetermined_classes": round(undetermined_mass / total, 4) if total else 0.0,
        "unknown_subjects": unknown_subjects,
        "lines": lines,
        "not_representable_detail": unrepresentable_detail,
    }


def demo_composition() -> dict[str, float]:
    """A stand-in composition built from TACO annotation counts.

    This is item counts from litter photography, not a tonnage from a belt. It exists so
    the engine can be exercised end to end on real per-class numbers, and it is labelled
    as such everywhere it appears.
    """
    from rdflib import Graph, Namespace, RDF
    from rdflib.namespace import SKOS
    W = Namespace("https://vocab.tesseract.academy/waste/")
    g = Graph()
    g.parse(os.path.join(HERE, "vocab", "taco.ttl"), format="turtle")
    out = {}
    for c in g.subjects(RDF.type, SKOS.Concept):
        cid = next((int(o) for o in g.objects(c, W.tacoCategoryId)), None)
        if cid is None:
            continue
        n = next((int(o) for o in g.objects(c, W.annotationCount)), 0)
        if n:
            out[f"taco:{cid}"] = float(n)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--composition", help="JSON file: {\"taco:5\": 120.0, ...}")
    ap.add_argument("--out", default=os.path.join(RESULTS, "report_demo.json"))
    args = ap.parse_args()

    comp = json.load(open(args.composition)) if args.composition else demo_composition()
    source = args.composition or "TACO annotation counts (item counts, not tonnages)"

    all_reports = {ch: report(comp, ch) for ch in CHANNELS}
    with open(args.out, "w") as fh:
        json.dump({"composition_source": source, "reports": all_reports}, fh, indent=2)

    print(f"composition source: {source}")
    print(f"input mass/count total: {sum(comp.values()):,.0f} across {len(comp)} classes\n")
    print(f"{'channel':9s} {'lines':>6s} {'unrepresentable':>16s} {'in undetermined':>16s} "
          f"{'widest line interval':>34s}")
    for ch, r in all_reports.items():
        widest = max(r["lines"], key=lambda x: x["possible_additional"])
        w = (f"{widest['label'][:20]} "
             f"[{widest['interval'][0]:,.0f}, {widest['interval'][1]:,.0f}]")
        print(f"{ch:9s} {r['reported_categories']:>6d} "
              f"{r['share_not_representable']:>15.1%} "
              f"{r['share_in_undetermined_classes']:>15.1%} {w:>34s}")

    print("\nWorked example, pEPR: every line with a non-zero uncertainty band")
    for line in all_reports["epr"]["lines"]:
        if line["possible_additional"]:
            drivers = sorted({p["subject_label"] for p in line["provenance"]
                              if p["determinacy"] == "undetermined"})
            print(f"  {line['label']:24s} [{line['interval'][0]:>7,.0f}, "
                  f"{line['interval'][1]:>7,.0f}]  driven by: {', '.join(drivers)}")
    print(f"\nwritten to {args.out}")


if __name__ == "__main__":
    main()
