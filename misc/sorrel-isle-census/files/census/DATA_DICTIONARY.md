# Sorrel Isle 2026 Census: Summary Tables, release 1
## Data dictionary

Sorrel Isle Statistics Office (SISO). Census Day: 12 April 2026.
The release tool `dp_release.py` is the authoritative definition of every
table. This document describes the same things in words.

---

### 1. Geography

The island is divided into 7 census blocks. "Island" tables cover all 7.

| block | name |
|---|---|
| 1001 | Harbour Row |
| 1002 | Kirkbrae |
| 1003 | Mill Lane |
| 1004 | Westcliff |
| 1005 | The Saltings (includes Gannet House care home) |
| 1006 | Upper Town |
| 1007 | North Point |

### 2. Universe

Every person usually resident on Sorrel Isle on Census Day. This means people
living in private households and the residents of the island's one
group-quarters facility, Gannet House care home (block 1005).

### 3. Census Edited File (CEF): confidential

The CEF has one record per person. It is not published.

| field | values |
|---|---|
| `person_id` | `SI26-nnnn`. Internal only; not in the canonical form. |
| `household_id` | `Hnnn`, empty for group quarters. Internal only; not in the canonical form. |
| `block` | 1001-1007 |
| `relationship` | relationship to the householder (see below) |
| `sex` | `F` female, `M` male |
| `age` | age in completed years on Census Day. **Top-coded at 90**: when the file is read, ages of 90 and over become `90`. In every table and in the canonical form, `90` means "90 years and over". |
| `birthplace` | `SI` born on Sorrel Isle, `MA` born on the mainland, `AB` born abroad |

Relationship codes (the order below is the sort order used everywhere):

| code | meaning |
|---|---|
| `HH` | householder (exactly one per household) |
| `SP` | spouse or unmarried partner of the householder |
| `CH` | child of the householder (biological, adopted or step) |
| `PA` | parent or parent-in-law of the householder |
| `OR` | other relative of the householder |
| `NR` | nonrelative of the householder (housemate, lodger, ...) |
| `GQ` | resident of group quarters (Gannet House) |

### 4. Tables

Every table is one CSV file in `tables/`. The columns are the dimensions
followed by `value`. The rows are the full cross-product of the dimension
categories, with the first column varying slowest. All cells are published,
including cells whose true value is zero. Categories and their order are
also listed in `release_meta.json`.

Age groups:
* **P1 groups (23)**: 0-4, 5-9, 10-14, 15-17, 18-19, 20, 21, 22-24, 25-29,
  30-34, 35-39, 40-44, 45-49, 50-54, 55-59, 60-61, 62-64, 65-66, 67-69,
  70-74, 75-79, 80-84, 85+
* **10-year groups (10)**: 0-9, 10-19, 20-29, 30-39, 40-49, 50-59, 60-69,
  70-79, 80-89, 90+

| id | title | geography | universe | dimensions (file order) | statistic | sensitivity | epsilon | scale | cells |
|---|---|---|---|---|---|---|---|---|---|
| P1 | Sex by age group | block | all persons | block x sex x P1 age group | count | 1 | 0.5 | 2 | 322 |
| P2 | Sex by single year of age, under 20 | block | persons aged 0-19 | block x sex x age (0-19) | count | 1 | 0.25 | 4 | 280 |
| P3 | Sex by single year of age by birthplace | island | all persons | sex x age (0-90, 90 = 90+) x birthplace | count | 1 | 0.5 | 2 | 546 |
| P4 | Birthplace by sex | block | all persons | block x birthplace x sex | count | 1 | 0.5 | 2 | 42 |
| P5 | Relationship by sex by age group | island | all persons | relationship x sex x 10-year group | count | 1 | 0.5 | 2 | 140 |
| P6 | Aggregate age by relationship by sex | block | all persons | block x relationship x sex | sum of (top-coded) ages | 90 | 1 | 90 | 98 |
| H1 | Householders by sex by birthplace | block | householders (`HH`) | block x sex x birthplace | count | 1 | 0.5 | 2 | 42 |

Total privacy-loss budget: epsilon = 3.75 (sequential composition).

### 5. Disclosure avoidance

Each cell has its true value plus one independent Laplace draw of the table's
scale (`scale = sensitivity / epsilon`, "add or remove one person"
neighbours). Draws are taken in file order, and tables in the order
P1, P2, P3, P4, P5, P6, H1. The noisy value is published unrounded, as a
Python `repr()` of the IEEE-754 double. Python's `float()` reads it back
exactly. See `laplace()` in `dp_release.py`.

### 6. Integrity seal

`integrity_seal.txt` (also in `release_meta.json`) holds the SHA-256 of the
**canonical form** of the CEF, defined by `canonical_cef()` in
`dp_release.py`:

* header line `block,relationship,sex,age,birthplace`;
* then one line per person, `block,relationship,sex,age,birthplace`, with age
  top-coded at 90, written as a plain integer, and no identifiers;
* sorted ascending by block, then relationship (in the order HH SP CH PA OR NR
  GQ), then sex (F before M), then age (numeric), then birthplace (in the
  order SI MA AB);
* ASCII, LF line endings, a final LF, no BOM.

Example of the format (made-up people, not from the CEF):

```
block,relationship,sex,age,birthplace
1001,HH,F,37,SI
1001,HH,M,64,AB
1001,CH,F,12,MA
```
