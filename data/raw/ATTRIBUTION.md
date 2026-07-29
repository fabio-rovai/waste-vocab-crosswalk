# Vendored source data

`ewc-onto.ttl` is the European Waste Catalogue Ontology v2025-07-08 by Kim Schmidt,
Marco Selig and Alexandr Uciteli (DBFZ), CC BY 4.0, from
https://doi.org/10.5281/zenodo.15348556. Vendored unmodified. Three English labels in
that file carry the German language tag; see the defect section of the top-level README.

`taco/` is a shallow clone of https://github.com/pedropro/TACO (annotations MIT
licensed) and is gitignored. Recreate with:

    git clone --depth 1 https://github.com/pedropro/TACO.git data/raw/taco
