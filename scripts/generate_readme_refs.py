#!/usr/bin/env python3
"""Generate the README solute tables, source index tables and citation lists.

The aquasol.sources registry is the single source of truth: reference
numbers, citations and "used for" tags are read live from the Source
objects attached to the formula classes.

Run from the project root:

    python scripts/generate_readme_refs.py            # print everything
    python scripts/generate_readme_refs.py --what tables
"""

import argparse

from aquasol import water, solutions
from aquasol.sources import references, properties_using

# solution properties of each README solute table
TABLE1 = ("Water Activity", "Activity Coeff.", "Solubility")
TABLE2 = ("Density", "Surface Tension", "Refr. Index", "Elec. Conduct.", "Viscosity")
PROPS1 = (
    solutions.water_activity,
    solutions.activity_coefficient,
    solutions.solubility,
)
PROPS2 = (
    solutions.density,
    solutions.surface_tension,
    solutions.refractive_index,
    solutions.electrical_conductivity,
    solutions.viscosity,
)
ALL_PROPS = PROPS1 + PROPS2

# property quantity -> short tag in the index tables
TAGS = {
    # solutions
    "water activity": "aw",
    "activity coefficient": "γ",
    "solubility": "sol.",
    "density": "ρ",
    "surface tension": "σ",
    "refractive index": "n",
    "electrical conductivity": "κ",
    "viscosity": "η",
    # water
    "saturated vapor pressure": "psat",
    "density (sat.)": "ρ_sat",
    "density (atm)": "ρ_atm",
    "vapor diffusivity in air": "D",
    "dielectric constant": "ε",
}


def md_table(headers, rows):
    """Markdown table with centered cells and content-adaptive column widths."""
    widths = [len(h) for h in headers]
    for row in rows:
        for i, c in enumerate(row):
            widths[i] = max(widths[i], len(c))
    line = (
        lambda cells: "| "
        + " | ".join(c.center(w) for c, w in zip(cells, widths))
        + " |"
    )
    sep = "|" + "|".join(f":{'-' * w}:" for w in widths) + "|"
    return "\n".join([line(headers), sep] + [line(r) for r in rows])


def cell(srcs, default):
    """'(n1,n2,*n3*)' cell; the default source is italic only if there are several."""
    if not srcs:
        return ""
    uniq = list(
        {str(s): s for s in srcs}.values()
    )  # dedupe (crystal phases share sources)
    parts = []
    for s in sorted(uniq, key=lambda s: (getattr(s, "number", 0) or 0, str(s))):
        txt = str(s.number) if getattr(s, "number", None) else str(s)
        if len(uniq) > 1 and str(s) == str(default):
            txt = f"*{txt}*"
        parts.append(txt)
    return "(" + ",".join(parts) + ")"


def solute_table(props, titles):
    """One README solute table; crystal phases grouped under their base solute."""
    entries = {}  # base solute -> crystal entries, e.g. 'LiCl' -> ['LiCl', 'LiCl,H2O', ...]
    for p in ALL_PROPS:
        for s in p.sources:
            lst = entries.setdefault(s.split(",")[0], [])
            if s not in lst:
                lst.append(s)

    rows = []
    for base in sorted(
        entries, key=lambda s: (s == "glycerol", s.lower())
    ):  # glycerol last
        row = [base]
        for p in props:
            srcs = [src for e in entries[base] for src in p.sources.get(e, ())]
            default = next(
                (p.default_sources[e] for e in entries[base] if e in p.default_sources),
                None,
            )
            row.append(cell(srcs, default))
        rows.append(row)
    return md_table(["Solute"] + list(titles), rows)


def index_table(section):
    """'# | source | used for' table for one section ('water' or 'solutions')."""
    rows = []
    for s in references(section):
        used = ", ".join(sorted({TAGS[q] for q in properties_using(s) if q in TAGS}))
        rows.append([f"({s.number})", f"`{s}`", used])
    return md_table(["#", "`source`", "Used for"], rows)


def citations(section):
    """Numbered citation list for one section."""
    out = []
    for s in references(section):
        line = f"({s.number}) {s.citation.md}"
        if s.citation.doi:
            line += f" doi:{s.citation.doi}"
        if section == "water" and str(s) == "IAPWS":
            line += " [*]"
        if s.note:
            line += f" [{s.note}]"
        out.append(line)
    text = "\n\n".join(out)
    if section == "water" and any(str(s) == "IAPWS" for s in references("water")):
        text += "\n\n[*] Recommended by IAPWS."
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--what",
        choices=("tables", "index", "citations", "all"),
        default="all",
        help="what to generate (default: all)",
    )
    ap.add_argument(
        "--out",
        metavar="FILE",
        default=None,
        help="write markdown to FILE instead of printing to stdout",
    )
    args = ap.parse_args()

    parts = []
    if args.what in ("tables", "all"):
        parts += [solute_table(PROPS1, TABLE1), solute_table(PROPS2, TABLE2)]
    if args.what in ("index", "all"):
        parts += [
            "### Solutions source index",
            index_table("solutions"),
            "### Water source index",
            index_table("water"),
        ]
    if args.what in ("citations", "all"):
        parts += [
            "### Sources for solutions",
            citations("solutions"),
            "### Sources for water",
            citations("water"),
        ]

    text = "\n\n\n".join(parts) + "\n"
    if args.out:
        with open(args.out, "w") as f:
            f.write(text)
        print(f"written to {args.out}")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
