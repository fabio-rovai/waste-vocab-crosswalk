# What UK waste reporting throws away: a vision-to-regulation crosswalk

[![Sponsor](https://img.shields.io/github/sponsors/fabio-rovai?label=Sponsor&logo=GitHub%20Sponsors&logoColor=EA4AAA&color=EA4AAA)](https://github.com/sponsors/fabio-rovai)

AI waste analytics classify material at the belt in over a hundred categories. Every UK
channel that consumes composition data accepts between 7 and 47. This repository builds
the crosswalk, measures the loss, and shows which operational questions become
structurally unanswerable in each channel.

Timed to a hard deadline: digital waste tracking becomes mandatory for permitted waste
receiving sites in **October 2026** in England, Wales and Northern Ireland.

## The headline

Of the **5.907 bits** of composition detail carried by a 60-class perception vocabulary,
this is what each reporting channel preserves:

| channel | target concepts | out of scope | undetermined | distinct values used | worst fan-in | detail retained (uniform) | detail retained (annotation-weighted) |
|---|---|---|---|---|---|---|---|
| EWC / List of Waste | 47 | 0 | 3 | 13 | 18 | 53.8% | 54.6% |
| pEPR categories | 10 | 19 | 7 | 12 | 19 | 52.1% | 57.2% |
| RAM 2027 groups | 10 | 22 | 7 | 12 | 22 | 49.5% | 52.0% |
| Simpler Recycling streams | 7 | 0 | 1 | 7 | 23 | 38.4% | 39.5% |

Bits destroyed: EWC 2.728, pEPR 2.829, RAM 2027 2.986, Simpler Recycling 3.640.

Note the EWC row. It has 47 six-digit codes available for municipal and packaging waste
and the crosswalk reaches only **13** of them. Granularity that exists in the catalogue
but is never addressed is not granularity anyone benefits from.

## The finding that matters more than the entropy

**A vision-to-regulation crosswalk cannot be a function, in either direction.** It fails
in three distinct ways at once, and only the first is collapse:

1. **Collapse.** Up to 23 perception classes share one reported value.
2. **Underdetermination.** For 7 of 60 classes, the perception class does not determine
   the pEPR or RAM value at all. A "Drink can" is aluminium or steel; RAM 2027 lists cans
   under both. "Other plastic" does not say rigid or flexible, which is precisely the
   split pEPR years 2 to 4 and RAM 2027 both require. Whoever fills the form resolves
   this, not the classifier.
3. **Out of scope.** pEPR cannot represent 19 of the 60 classes and RAM 2027 cannot
   represent 22, because both are packaging-scoped and much of what lands on a belt is
   not packaging.

Standard ontology-matching evaluation scores an alignment on precision and recall against
a roughly one-to-one reference. None of the three phenomena above is expressible that
way. That is the methodological gap this artefact is built to expose.

## Which questions survive

Ten operational questions, each requiring that two groups of perception classes stay
distinguishable. `collapsed` means the channel maps them to the same value. `undet` means
some class does not determine its own value, so the distinction survives only if whoever
completes the return happens to guess consistently. `partial` means one group is not
recorded by that channel at all.

| question | EWC | pEPR | RAM 2027 | Simpler |
|---|---|---|---|---|
| Q1 plastic bottles vs trays and tubs | collapsed | collapsed | collapsed | collapsed |
| Q2 flexible film vs rigid plastic | collapsed | **yes** | **yes** | collapsed |
| Q3 aluminium vs steel packaging | collapsed | **yes** | **yes** | collapsed |
| Q4 fibre-based composite vs plain board | **yes** | **yes** | **yes** | **yes** |
| Q5 drinks cans vs food cans | collapsed | undet | undet | collapsed |
| Q6 expanded polystyrene vs other plastic | collapsed | partial | partial | collapsed |
| Q7 paper cups vs paper packaging | **yes** | **yes** | **yes** | **yes** |
| Q8 packaging vs non-packaging, same material | **yes** | partial | partial | collapsed |
| Q9 crisp packets vs other flexibles | collapsed | collapsed | collapsed | collapsed |
| Q10 glass bottles vs glass jars | collapsed | collapsed | collapsed | collapsed |

**Two of ten questions are answerable in every channel. Four are answerable in none.**

Three results are worth stating plainly:

- **Q3 is the expensive one.** pEPR sets separate base fees for aluminium and steel. EWC
  offers a single code, `15 01 04 metallic packaging`, with no aluminium or steel split
  anywhere in the catalogue. So the metal distinction that determines the fee cannot be
  carried by the code that the mandatory waste tracking schema requires.
- **Q9 fails everywhere.** Metallised film is a distinct sortation problem and a distinct
  reprocessing problem, and no channel has a cell for it.
- **Q8 is the one EWC wins.** EWC separates packaging (`15 01 xx`) from municipal
  fractions (`20 01 xx`), so it can tell a packaging bottle from a reusable food box.
  pEPR and RAM simply do not record the non-packaging side.

## Method

Six SKOS schemes, 171 concepts, 1,360 triples. Each scheme records its source URL,
publisher and licence.

**Source side.** TACO, 60 annotated litter classes under 28 supercategories, 4,784
annotations, MIT licensed. Annotation counts provide the empirical weighting; one class
(`Plastified paper bag`) carries zero annotations and is excluded from weighted metrics.

**Target side, transcribed verbatim from the publisher's own page.** pEPR's 8 categories
plus the 2 plastic subcategories; RAM 2027's 10 assessed groups with their published
format lists and permitted red/amber/green outcomes; Simpler Recycling's 3 mandatory
streams and 4 named dry materials; the composition-bearing fields of the digital waste
tracking receipt. EWC is reused from `ewc-onto` rather than retyped.

**Alignment.** Derived by rule from an expert curation of what each perception class is in
regulatory terms, recorded in `src/align_data.py` with a rationale per class. Emitted as
SSSOM, one file per channel. Where a mapping is supported by the regulator's own published
format list, that list entry is carried as the mapping's evidence and the justification is
`semapv:LexicalMatching`:

| channel | mapping rows | supported by the publisher's own format list |
|---|---|---|
| RAM 2027 | 67 | **36 (54%)** |
| Simpler Recycling | 61 | 5 |
| pEPR | 67 | 0 |
| EWC | 63 | 0 |

RAM 2027 is the only channel that publishes enough format detail for a mapping to be
lexically grounded in the regulator's own words. pEPR and EWC publish material names
only, so every mapping into them rests on curation rather than on the publisher's text.
That asymmetry is a finding about the schemes, not about the method.

Ambiguity is never resolved by guessing. An underdetermined class emits one
`skos:relatedMatch` row per candidate at confidence 0.50, and the reader can see the fork.

**Metric.** Mutual information between the perception class and the reported value, as a
fraction of perception-class entropy, under two source distributions: uniform, and
weighted by TACO annotation counts. Reported figures are an upper bound on retained
detail, because an underdetermined class is credited with its whole candidate set.

## The reporting engine

`src/report_engine.py` takes a belt composition and emits the four UK returns. Commercial
waste analytics emit a regulatory return as a point estimate. This engine emits an
**interval**, because the crosswalk it must pass through is not a function: some perception
classes do not determine which regulatory category they belong to, so the true figure is
bounded rather than known.

Run on a composition built from TACO annotation counts (4,784 items across 59 classes):

| channel | reported lines | mass not representable | mass in undetermined classes | widest line |
|---|---|---|---|---|
| EWC | 11 | 0.0% | 2.7% | paper and cardboard [122, 245] |
| pEPR | 8 | **39.3%** | 9.6% | Aluminium **[167, 503]** |
| RAM 2027 | 8 | **45.6%** | 9.6% | aluminium [167, 503] |
| Simpler Recycling | 6 | 0.0% | 0.1% | Plastic [2,133, 2,140] |

The pEPR aluminium line spans a factor of three, and pEPR sets a separate base fee per
metal. The band is driven by five perception classes that cannot be resolved to a metal:
Aerosol, Drink can, Metal bottle cap, Metal lid, Squeezable tube. Every line carries the
mapping rows responsible, with their justification and confidence, so a line can be audited
back to the regulator's own text.

Mass that no category can represent is reported separately instead of being absorbed into
"other", which is what makes a return look complete when it is not.

```bash
./.venv/bin/python src/report_engine.py                        # demo composition
./.venv/bin/python src/report_engine.py --composition mine.json  # {"taco:5": 120.0, ...}
```

## Interactive explorer

`./.venv/bin/python src/build_explorer.py` regenerates `explorer/index.html`: a single
self-contained file, no network and no libraries, with the retention chart, the
answerability matrix, the interval chart and a filterable row per perception class showing
what all four channels would record. Light and dark themes, hover detail on every mark,
rendered and visually checked in both modes.

## Release gate

`src/validate.py` must pass before anything here is published. Two gates:

1. **SHACL** conformance against `shapes/waste-shapes.ttl`. Currently conforms.
2. **Closed world.** Every identifier used in a mapping must resolve to a concept that
   actually exists. An open-world RDF store accepts mappings to concepts that were never
   defined; this catches them. Currently 0 dangling subject references, 0 dangling object
   references, 41 explicit `sssom:NoMapping` rows.

The gate earned its place immediately. It found a hole where `ewc:20_03_01` was referenced
by five mappings and did not exist, which turned out to be an upstream defect.

## Defect found upstream in ewc-onto

Of 990 labelled EWC classes in `ewc-onto` v2025-07-08, 970 carry an English label and 20
do not. Of those 20, exactly **3 hold an English string tagged as German**, so no
English-language query can see them:

| class | label carried as `@de` |
|---|---|
| `W20_03_01` | mixed municipal waste |
| `W10_03` | wastes from aluminium thermal metallurgy |
| `W03_02_05` | other wood preservatives containing hazardous substances |

`20 03 01 mixed municipal waste` is the most heavily used municipal code in the catalogue.
The correction is applied in `src/build_vocabs.py`, asserted against the upstream string
so it fails loudly if upstream changes, and recorded on the concept as a
`skos:editorialNote`. It should be reported to the maintainers.

## Reproducing

```bash
python3.11 -m venv .venv && ./.venv/bin/pip install rdflib pyshacl
./.venv/bin/python src/build_vocabs.py     # vocab/*.ttl
./.venv/bin/python src/build_alignment.py  # mappings/*.sssom.tsv + results/crosswalk_report.json
./.venv/bin/python src/validate.py         # release gate, non-zero exit on failure
```

Every figure in this README is regenerated by those three commands. The entropy figures
were additionally recomputed from the published SSSOM files, independently of the build,
and match to four decimal places.

## Scope and honest limits

- **The perception vocabulary is litter, not a MRF belt.** TACO is annotated
  litter-in-the-wild, and it is the largest openly licensed waste-classification taxonomy
  with per-class counts. Commercial MRF systems run larger vocabularies: Greyparrot
  publishes a figure of 111 categories and states that its taxonomy is mapped into
  regulatory reporting categories, but that mapping is not public and no per-class list
  is published, so it cannot be used here. A larger source vocabulary makes every
  retention figure in this README **worse**, not better, so these are conservative.
- **Weighting is by annotation count, not by mass.** Item counts in litter photography are
  not tonnages. A mass-weighted version needs a material-level tonnage join from an Open
  Government Licence source such as Defra's waste statistics or NPWD. The Environment
  Agency's Waste Data Interrogator is **not** usable for a published artefact: it carries
  the Environment Agency Conditional Licence, which permits internal or personal use only
  for one year and does not permit sublicensing.
- **The curation is expert judgement, declared as such.** Every row states its rationale
  and its confidence. It is a silver standard, in the sense the OAEI DISO track uses when
  it ships silver mappings, not a certified alignment.
- **Matcher baselines are not yet run.** LogMap, LogMapLt and an LLM matcher over the same
  vocabulary pairs are the obvious comparison and are not in this version.

## Sources and licences

| vocabulary | source | licence |
|---|---|---|
| TACO | <https://github.com/pedropro/TACO> | MIT (annotations) |
| ewc-onto | <https://doi.org/10.5281/zenodo.15348556> | CC BY 4.0 |
| pEPR categories | [PackUK, regulation 7(11)](https://www.gov.uk/government/publications/packuk-specifying-material-subcategories-under-regulation-7-11/packuk-specifying-material-subcategories-under-regulation-7-11) | OGL v3.0 |
| RAM 2027 | [RAM 2027 materials assessment guidance](https://www.gov.uk/government/publications/assess-packaging-recyclability-recyclability-assessment-methodology-ram-2027/ram-2027-materials-assessment-guidance) | OGL v3.0 |
| Simpler Recycling | [Workplace recycling in England](https://www.gov.uk/guidance/simpler-recycling-workplace-recycling-in-england) | OGL v3.0 |
| Digital waste tracking | [Receipt data definitions](https://defra.github.io/waste-tracking-service/production/receipt-data-definitions/) | OGL v3.0 |

This repository's own vocabularies and mappings are CC BY 4.0.

---

## Sponsor

If this work is useful to you, you can support its continued development through [GitHub Sponsors](https://github.com/sponsors/fabio-rovai).
