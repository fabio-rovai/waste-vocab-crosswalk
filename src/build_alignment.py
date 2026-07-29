"""Derive the crosswalk, emit SSSOM, and measure what each reporting channel destroys.

The alignment is derived by rule from the curation in align_data, and every mapping
that can be supported by a regulator's own published format list carries that list
entry as its evidence. Mappings are emitted as SSSOM TSV, one file per channel.

Three quantities are measured per channel:

  collapse           how many perception classes share a reported value
  underdetermination how many perception classes fail to determine the reported value
  retained detail    mutual information between the perception class and the reported
                     value, as a fraction of the perception class entropy
"""
from __future__ import annotations

import json
import math
import os
from collections import defaultdict

from rdflib import Graph, Literal, Namespace, RDF, URIRef
from rdflib.namespace import SKOS

from align_data import (
    ANSWERABILITY,
    EWC_MUNICIPAL,
    EWC_PACKAGING,
    RAM_FBC_LIQUID_FORMATS,
    RAM_TARGET,
    SIMPLER_RESIDUAL_IDS,
    SIMPLER_TARGET,
    TACO_CURATION,
)
from vocab_data import SOURCES

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOCAB = os.path.join(HERE, "vocab")
MAPPINGS = os.path.join(HERE, "mappings")
RESULTS = os.path.join(HERE, "results")
BASE = "https://vocab.tesseract.academy/waste/"
W = Namespace(BASE)

OUT_OF_SCOPE = "OUT_OF_SCOPE"
CHANNELS = ("ewc", "epr", "ram", "simpler")


def load(name: str) -> Graph:
    g = Graph()
    g.parse(os.path.join(VOCAB, f"{name}.ttl"), format="turtle")
    return g


def labels_and_examples(g: Graph) -> tuple[dict[str, str], dict[str, set[str]]]:
    labs, exs = {}, {}
    for c in g.subjects(RDF.type, SKOS.Concept):
        key = str(c).replace(BASE, "")
        lab = next((str(o) for o in g.objects(c, SKOS.prefLabel)), "")
        labs[key] = lab
        exs[key] = {str(o).lower() for o in g.objects(c, SKOS.example)}
    return labs, exs


def taco_classes(g: Graph) -> dict[int, tuple[str, int]]:
    """taco_id -> (label, annotation count), classes only, not supercategories."""
    out = {}
    for c in g.subjects(RDF.type, SKOS.Concept):
        cid = next((int(o) for o in g.objects(c, W.tacoCategoryId)), None)
        if cid is None:
            continue
        lab = next((str(o) for o in g.objects(c, SKOS.prefLabel)), "")
        n = next((int(o) for o in g.objects(c, W.annotationCount)), 0)
        out[cid] = (lab, n)
    return out


def targets_for(channel: str, tid: int, materials: list[str], form: str | None,
                fmt: str | None, packaging: bool) -> list[str]:
    """The reported values this perception class is consistent with, in one channel."""
    if channel == "epr":
        if not packaging:
            return []
        out = []
        for m in materials:
            if m in ("food", "unknown"):
                continue
            if m == "plastic" and form in ("rigid", "flexible"):
                out.append(f"epr/plastic-{form}")
            elif m == "plastic":
                out.append("epr/plastic")
            else:
                out.append(f"epr/{m}")
        return sorted(set(out))

    if channel == "ram":
        if not packaging:
            return []
        out = []
        for m in materials:
            if m in ("food", "unknown"):
                continue
            if m == "fibre-based-composite":
                liquid = fmt in RAM_FBC_LIQUID_FORMATS
                out.append("ram/fbc-liquid-cartons" if liquid else "ram/fbc-non-liquid-cartons")
                continue
            key = RAM_TARGET.get((m, form if m == "plastic" else None), "__missing__")
            if key:
                out.append(f"ram/{key}")
        return sorted(set(out))

    if channel == "simpler":
        if tid in SIMPLER_RESIDUAL_IDS:
            return ["simpler/residual"]
        out = []
        for m in materials:
            t = SIMPLER_TARGET.get(m)
            if t:
                out.append(f"simpler/{t}")
        return sorted(set(out)) or ["simpler/residual"]

    if channel == "ewc":
        table = EWC_PACKAGING if packaging else EWC_MUNICIPAL
        out = []
        for m in materials:
            code = table.get(m)
            if code:
                out.append(f"ewc/{code}")
        return sorted(set(out)) or ["ewc/20_03_01"]

    raise ValueError(channel)


def entropy(ps: list[float]) -> float:
    return -sum(p * math.log2(p) for p in ps if p > 0)


def measure(outcome: dict[int, tuple[str, ...]], weights: dict[int, float]) -> dict:
    """Mutual information between perception class and reported value."""
    ids = [i for i in outcome if weights.get(i, 0) > 0]
    total = sum(weights[i] for i in ids)
    if total <= 0:
        return {}
    p = {i: weights[i] / total for i in ids}
    h_source = entropy([p[i] for i in ids])

    groups: dict[tuple[str, ...], list[int]] = defaultdict(list)
    for i in ids:
        groups[outcome[i]].append(i)
    h_cond = 0.0
    for _o, members in groups.items():
        q = sum(p[i] for i in members)
        if q <= 0:
            continue
        h_cond += q * entropy([p[i] / q for i in members])
    mi = h_source - h_cond
    return {
        "h_source_bits": round(h_source, 4),
        "h_conditional_bits": round(h_cond, 4),
        "mutual_information_bits": round(mi, 4),
        "retained_fraction": round(mi / h_source, 4) if h_source else None,
        "distinct_reported_values": len(groups),
        "max_fan_in": max(len(m) for m in groups.values()),
    }


def main() -> None:
    os.makedirs(MAPPINGS, exist_ok=True)
    os.makedirs(RESULTS, exist_ok=True)

    taco_g = load("taco")
    classes = taco_classes(taco_g)
    assert len(classes) == 60, f"expected 60 TACO classes, got {len(classes)}"
    assert set(classes) == set(TACO_CURATION), "curation does not cover every TACO class"

    vocab_labels, vocab_examples = {}, {}
    for ch in CHANNELS:
        labs, exs = labels_and_examples(load(ch))
        vocab_labels.update(labs)
        vocab_examples.update(exs)

    uniform = {i: 1.0 for i in classes}
    empirical = {i: float(classes[i][1]) for i in classes}

    report: dict = {"channels": {}, "source_vocabulary": {
        "name": "TACO", "classes": len(classes),
        "annotations": int(sum(empirical.values())),
        "classes_with_zero_annotations": sorted(i for i in classes if empirical[i] == 0),
    }}
    per_channel_outcomes: dict[str, dict[int, tuple[str, ...]]] = {}

    for ch in CHANNELS:
        rows = []
        outcome: dict[int, tuple[str, ...]] = {}
        n_undet = n_oos = 0
        for tid, (materials, form, fmt, packaging, note) in sorted(TACO_CURATION.items()):
            label = classes[tid][0]
            tgts = targets_for(ch, tid, materials, form, fmt, packaging)
            if not tgts:
                outcome[tid] = (OUT_OF_SCOPE,)
                n_oos += 1
                rows.append({
                    "subject_id": f"taco:{tid}", "subject_label": label,
                    "predicate_id": "sssom:NoMapping", "object_id": "",
                    "object_label": "", "mapping_justification": "semapv:ManualMappingCuration",
                    "confidence": "", "comment": f"Out of scope for this channel. {note}",
                })
                continue

            outcome[tid] = tuple(tgts)
            if len(tgts) > 1:
                n_undet += 1
            for t in tgts:
                key = t
                ex = vocab_examples.get(key, set())
                lexical = bool(fmt and fmt.lower() in ex)
                rows.append({
                    "subject_id": f"taco:{tid}",
                    "subject_label": label,
                    "predicate_id": "skos:relatedMatch" if len(tgts) > 1 else "skos:broadMatch",
                    "object_id": key.replace("/", ":", 1),
                    "object_label": vocab_labels.get(key, ""),
                    "mapping_justification": "semapv:LexicalMatching" if lexical
                    else "semapv:ManualMappingCuration",
                    "confidence": "0.95" if lexical else ("0.50" if len(tgts) > 1 else "0.80"),
                    "comment": (f"Supported by the publisher's own format list entry "
                                f"'{fmt}'. " if lexical else "") + note,
                })

        per_channel_outcomes[ch] = outcome
        write_sssom(ch, rows)

        report["channels"][ch] = {
            "target_concepts_available": len([k for k in vocab_labels if k.startswith(ch + "/")]),
            "out_of_scope_classes": n_oos,
            "underdetermined_classes": n_undet,
            "mapping_rows": len(rows),
            "lexically_supported_rows": sum(
                1 for r in rows if r["mapping_justification"] == "semapv:LexicalMatching"),
            "uniform_weighting": measure(outcome, uniform),
            "annotation_weighting": measure(outcome, empirical),
        }

    report["answerability"] = answerability(per_channel_outcomes, classes)
    with open(os.path.join(RESULTS, "crosswalk_report.json"), "w") as fh:
        json.dump(report, fh, indent=2)
    summarise(report)


SSSOM_COLS = ["subject_id", "subject_label", "predicate_id", "object_id", "object_label",
              "mapping_justification", "confidence", "comment"]


def write_sssom(ch: str, rows: list[dict]) -> None:
    path = os.path.join(MAPPINGS, f"taco-to-{ch}.sssom.tsv")
    meta = {
        "mapping_set_id": f"https://vocab.tesseract.academy/waste/mappings/taco-to-{ch}",
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "mapping_tool": "waste-vocab-crosswalk/src/build_alignment.py",
        "subject_source": SOURCES["taco"]["url"],
        "object_source": SOURCES[ch]["url"],
        "comment": ("Derived by rule from expert curation. skos:relatedMatch marks a "
                    "perception class that does not determine the reported value; "
                    "sssom:NoMapping marks one the channel cannot represent at all."),
    }
    with open(path, "w") as fh:
        for k, v in meta.items():
            fh.write(f"# {k}: {v}\n")
        fh.write("\t".join(SSSOM_COLS) + "\n")
        for r in rows:
            fh.write("\t".join(str(r.get(c, "")).replace("\t", " ") for c in SSSOM_COLS) + "\n")


def answerability(outcomes: dict[str, dict[int, tuple[str, ...]]], classes: dict) -> list[dict]:
    """Can a channel still separate two groups of perception classes?

    Distinguishing outcome tuples is not sufficient. A class whose value is
    undetermined gets recorded as one of its candidates by whoever fills the form, and
    if that candidate is shared with the other group the distinction is lost in
    practice. Undetermined therefore counts against the channel, not for it.
    """
    out = []
    for name, why, group_a, group_b in ANSWERABILITY:
        row = {"question": name, "rationale": why,
               "group_a": [classes[i][0] for i in group_a],
               "group_b": [classes[i][0] for i in group_b], "channels": {}}
        for ch, oc in outcomes.items():
            a_oos = [i for i in group_a if oc[i] == (OUT_OF_SCOPE,)]
            b_oos = [i for i in group_b if oc[i] == (OUT_OF_SCOPE,)]
            undet = [i for i in group_a + group_b if len(oc[i]) > 1]
            a_vals = {v for i in group_a for v in oc[i]}
            b_vals = {v for i in group_b for v in oc[i]}

            if a_oos and b_oos:
                verdict = "no: neither group recorded"
            elif a_oos or b_oos:
                verdict = "partial: one group not recorded by this channel"
            elif undet:
                verdict = "no: undetermined"
            elif a_vals.isdisjoint(b_vals):
                verdict = "yes"
            else:
                verdict = "no: collapsed"
            row["channels"][ch] = verdict
        out.append(row)
    return out


def summarise(report: dict) -> None:
    src = report["source_vocabulary"]
    print(f"source: {src['name']}, {src['classes']} classes, "
          f"{src['annotations']} annotations")
    print(f"\n{'channel':9s} {'targets':>7s} {'oos':>4s} {'undet':>6s} {'values':>7s} "
          f"{'fan-in':>7s} {'retained (uniform)':>19s} {'retained (weighted)':>20s}")
    for ch, d in report["channels"].items():
        u, w = d["uniform_weighting"], d["annotation_weighting"]
        print(f"{ch:9s} {d['target_concepts_available']:>7d} {d['out_of_scope_classes']:>4d} "
              f"{d['underdetermined_classes']:>6d} {u['distinct_reported_values']:>7d} "
              f"{u['max_fan_in']:>7d} {u['retained_fraction']:>18.1%} "
              f"{w['retained_fraction']:>19.1%}")
    print("\nanswerability")
    hdr = f"{'question':52s}" + "".join(f"{c:>10s}" for c in CHANNELS)
    print(hdr)
    for r in report["answerability"]:
        short = {"yes": "yes", "no: collapsed": "collapsed", "no: undetermined": "undet",
                 "partial: one group not recorded by this channel": "partial",
                 "no: neither group recorded": "absent"}
        cells = "".join(f"{short[r['channels'][c]]:>10s}" for c in CHANNELS)
        print(f"{r['question'][:52]:52s}{cells}")


if __name__ == "__main__":
    main()
