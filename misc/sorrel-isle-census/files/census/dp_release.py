#!/usr/bin/env python3
"""
dp_release.py -- Sorrel Isle Statistics Office (SISO)
Disclosure avoidance for the 2026 Census Summary Tables, release 1.

    python3 dp_release.py CEF.csv RELEASE.key OUTDIR

Reads the Census Edited File (CEF, confidential), builds every table in
TABLES, adds Laplace noise to every cell and writes the noisy tables, the
release metadata and the CEF integrity seal to OUTDIR.

Board decisions (March 2026)
  * Every published number is protected by the Laplace mechanism, with the
    scale set from the table's sensitivity and privacy-loss budget:
    scale = sensitivity / epsilon.  Zero cells are noised too.
  * Noisy values are published exactly as computed: no rounding, clipping
    or other post-processing, so that every published figure can be
    reproduced from its inputs.
  * The office publishes the SHA-256 of the canonical form of the CEF (see
    canonical_cef) as an integrity seal, so that auditors can check later
    that the file on record has not been altered.

Port of the 2016 C tool (MT19937, genrand_real2-style 32-bit uniforms).
"""
import csv
import hashlib
import itertools
import json
import math
import os
import random
import sys

# ---------------------------------------------------------------- variables
BLOCKS = (1001, 1002, 1003, 1004, 1005, 1006, 1007)
SEXES = ("F", "M")
BIRTHPLACES = ("SI", "MA", "AB")       # Sorrel Isle, mainland, abroad
RELATIONSHIPS = ("HH", "SP", "CH", "PA", "OR", "NR", "GQ")
AGE_TOP = 90                           # age 90 means "90 years and over"
AGES = tuple(range(AGE_TOP + 1))

P1_AGE_GROUPS = ((0, 4), (5, 9), (10, 14), (15, 17), (18, 19), (20, 20),
                 (21, 21), (22, 24), (25, 29), (30, 34), (35, 39), (40, 44),
                 (45, 49), (50, 54), (55, 59), (60, 61), (62, 64), (65, 66),
                 (67, 69), (70, 74), (75, 79), (80, 84), (85, AGE_TOP))
TEN_YEAR_GROUPS = tuple((a, a + 9) for a in range(0, 90, 10)) + ((90, AGE_TOP),)


def label(group):
    lo, hi = group
    if hi == AGE_TOP:
        return f"{lo}+"
    return str(lo) if lo == hi else f"{lo}-{hi}"


def group_of(age, groups):
    for g in groups:
        if g[0] <= age <= g[1]:
            return label(g)
    raise ValueError(age)


class Person:
    __slots__ = ("block", "relationship", "sex", "age", "birthplace")

    def __init__(self, row):
        self.block = int(row["block"])
        self.relationship = row["relationship"]
        self.sex = row["sex"]
        self.age = min(int(row["age"]), AGE_TOP)          # top-code
        self.birthplace = row["birthplace"]
        assert self.block in BLOCKS and self.sex in SEXES
        assert self.relationship in RELATIONSHIPS and self.birthplace in BIRTHPLACES


# ------------------------------------------------------------------- tables
# dims: (column name, categories in file order, person -> category)
D_BLOCK = ("block", BLOCKS, lambda p: p.block)
D_SEX = ("sex", SEXES, lambda p: p.sex)
D_BIRTH = ("birthplace", BIRTHPLACES, lambda p: p.birthplace)
D_REL = ("relationship", RELATIONSHIPS, lambda p: p.relationship)
D_AGE = ("age", AGES, lambda p: p.age)
D_AGE_U20 = ("age", tuple(range(20)), lambda p: p.age)
D_AGE_P1 = ("age_group", tuple(label(g) for g in P1_AGE_GROUPS),
            lambda p: group_of(p.age, P1_AGE_GROUPS))
D_AGE_10 = ("age_group", tuple(label(g) for g in TEN_YEAR_GROUPS),
            lambda p: group_of(p.age, TEN_YEAR_GROUPS))

EVERYONE = lambda p: True
TABLES = [
    # id    title                                         universe                         dims                               statistic        sens  eps
    ("P1", "Sex by age group",                            "all persons",       EVERYONE, (D_BLOCK, D_SEX, D_AGE_P1),          "count",          1, 0.5),
    ("P2", "Sex by single year of age, under 20",         "persons aged 0-19", lambda p: p.age < 20,
                                                                                         (D_BLOCK, D_SEX, D_AGE_U20),         "count",          1, 0.25),
    ("P3", "Sex by single year of age by birthplace",     "all persons",       EVERYONE, (D_SEX, D_AGE, D_BIRTH),             "count",          1, 0.5),
    ("P4", "Birthplace by sex",                           "all persons",       EVERYONE, (D_BLOCK, D_BIRTH, D_SEX),           "count",          1, 0.5),
    ("P5", "Relationship by sex by age group",            "all persons",       EVERYONE, (D_REL, D_SEX, D_AGE_10),            "count",          1, 0.5),
    ("P6", "Aggregate age by relationship by sex",        "all persons",       EVERYONE, (D_BLOCK, D_REL, D_SEX),             "aggregate_age", AGE_TOP, 1.0),
    ("H1", "Householders by sex by birthplace",           "householders",      lambda p: p.relationship == "HH",
                                                                                         (D_BLOCK, D_SEX, D_BIRTH),           "count",          1, 0.5),
]


def tabulate(persons, universe, dims, statistic):
    cells = {key: 0 for key in itertools.product(*(d[1] for d in dims))}
    for p in persons:
        if universe(p):
            key = tuple(d[2](p) for d in dims)
            cells[key] += 1 if statistic == "count" else p.age
    return cells                       # insertion order = file order


# -------------------------------------------------------------------- noise
def laplace(rng, scale):
    """Laplace(0, scale) by inverse-transform sampling."""
    u = rng.getrandbits(32) / 2**32 - 0.5            # uniform on [-0.5, 0.5)
    return -scale * math.copysign(1.0, u) * math.log(1 - 2 * abs(u))


# ------------------------------------------------------------- integrity seal
def canonical_cef(persons):
    """Canonical form of the CEF, the input of the integrity seal.

    One line per person: block,relationship,sex,age,birthplace (age
    top-coded at 90; no person or household identifiers), sorted ascending
    by (block, relationship, sex, age, birthplace) where the coded fields
    sort in the order of RELATIONSHIPS, SEXES and BIRTHPLACES above and age
    sorts numerically. Header line first, ASCII, LF line endings, final LF.
    """
    key = lambda p: (p.block, RELATIONSHIPS.index(p.relationship),
                     SEXES.index(p.sex), p.age, BIRTHPLACES.index(p.birthplace))
    lines = ["block,relationship,sex,age,birthplace"]
    for p in sorted(persons, key=key):
        lines.append(f"{p.block},{p.relationship},{p.sex},{p.age},{p.birthplace}")
    return ("\n".join(lines) + "\n").encode("ascii")


# --------------------------------------------------------------------- main
def main(cef_path, key_path, outdir):
    with open(cef_path, newline="") as f:
        persons = [Person(r) for r in csv.DictReader(f)]
    with open(key_path, "rb") as f:
        rng = random.Random(int.from_bytes(f.read(), "big"))

    os.makedirs(os.path.join(outdir, "tables"), exist_ok=True)
    meta = {
        "release": "Sorrel Isle 2026 Census, Summary Tables, release 1",
        "census_day": "2026-04-12",
        "mechanism": "Laplace, scale = sensitivity / epsilon, one independent "
                     "draw per cell in file order (tables in the order below)",
        "neighbouring": "add or remove one person",
        "value_format": "unrounded IEEE-754 double, Python repr()",
        "total_epsilon": sum(t[7] for t in TABLES),
        "tables": [],
    }
    for tid, title, universe_txt, universe, dims, stat, sens, eps in TABLES:
        scale = sens / eps
        cells = tabulate(persons, universe, dims, stat)
        path = os.path.join("tables", tid + ".csv")
        with open(os.path.join(outdir, path), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow([d[0] for d in dims] + ["value"])
            for key, x in cells.items():
                w.writerow(list(key) + [repr(x + laplace(rng, scale))])
        meta["tables"].append({
            "id": tid, "title": title, "universe": universe_txt,
            "geography": "block" if dims[0] is D_BLOCK else "island",
            "dimensions": [{"name": d[0], "categories": list(d[1])} for d in dims],
            "statistic": stat, "sensitivity": sens, "epsilon": eps,
            "scale": scale, "cells": len(cells), "file": path,
        })

    seal = hashlib.sha256(canonical_cef(persons)).hexdigest()
    meta["integrity_seal"] = {"algorithm": "SHA-256", "of": "canonical_cef(CEF)",
                              "value": seal}
    with open(os.path.join(outdir, "release_meta.json"), "w") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    with open(os.path.join(outdir, "integrity_seal.txt"), "w") as f:
        f.write(f"SHA-256(canonical_cef(CEF)) = {seal}\n")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
