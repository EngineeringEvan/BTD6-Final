# Bloons TD 6 Relational Database System (CMSC 4323)

[![Database: MySQL](https://img.shields.io/badge/Database-MySQL%208.0%2B-blue.svg)](https://www.mysql.com/)
[![ORM: SQLAlchemy](https://img.shields.io/badge/ORM-SQLAlchemy%202.0-red.svg)](https://www.sqlalchemy.org/)
[![Web Framework: Flask](https://img.shields.io/badge/Framework-Flask%203.0-green.svg)](https://flask.palletsprojects.com/)
[![Normal Form: 3NF](https://img.shields.io/badge/Normalization-3NF%20(16%20Tables)-purple.svg)](ERD_NORMALIZATION.md)
[![Dataset: 2,576 Rows](https://img.shields.io/badge/Dataset-2%2C576%20Rows-orange.svg)](import_data.py)
[![GitHub: EngineeringEvan/BTD6-Final](https://img.shields.io/badge/GitHub-EngineeringEvan%2FBTD6--Final-black.svg)](https://github.com/EngineeringEvan/BTD6-Final)

A comprehensive, production-grade Relational Database Management System (RDBMS) for **Bloons TD 6** modeled in strict **Third Normal Form (3NF)** with 16 tables, full SQLAlchemy ORM layer, REST APIs, interactive terminal interface, modern web GUI, and an integrated **Natural Language LLM to SQL Query Assistant**.

---

## Table of Contents
1. [Project Overview & Fandom Wiki](#1-project-overview--fandom-wiki)
2. [ERD & 3NF Normalization (16 Tables)](#2-erd--3nf-normalization-16-tables)
3. [Integrity Constraints & Indexing](#3-integrity-constraints--indexing)
4. [ORM Operations & Queries](#4-orm-operations--queries)
   - [CRUD Operations](#a-crud-operations)
   - [Multi-Table Join Query](#b-multi-table-join-query-req-6b)
   - [SQL Views](#c-sql-views-req-6c)
   - [Stored Procedures](#d-stored-procedures-req-6d)
5. [Extra Credit Implementations (+27%)](#5-extra-credit-implementations-27)
   - [7a (+6%): Full-Stack CRUD Web GUI](#7a-full-stack-crud-web-gui-6)
   - [7b (+6%): Natural Language LLM to SQL Assistant](#7b-natural-language-llm-to-sql-assistant-6)
   - [7c (+6%): Deployment & Online Hosting](#7c-deployment--online-hosting-6)
   - [7d (+6%): 2,000+ Row Legitimate Dataset (2,576 Rows)](#7d-2000-row-legitimate-dataset-2576-rows-6)
   - [8a (+3%): GitHub Repository](#8a-github-repository-3)
6. [Presentation & Demo Guide](#6-presentation--demo-guide)
7. [Installation & Quickstart](#7-installation--quickstart)

---

## 1. Project Overview & Fandom Wiki
- **Wiki Topic:** [Bloons TD 6 Fandom Wiki](https://bloons.fandom.com/wiki/Bloons_TD_6)
- **Repository:** [https://github.com/EngineeringEvan/BTD6-Final](https://github.com/EngineeringEvan/BTD6-Final)
- **Course:** CMSC 4323 - Database Systems (Final Project)

Bloons TD 6 presents an intricate, multi-dimensional relational game architecture: 24 base towers across 4 primary categories, 360 upgrades divided across 3 strategic paths and 5 tiers, 16 heroes with 1-20 level progressions and cosmetic skins, 23 bloon types ranging from simple Reds to colossal BADs and Bosses with specific damage type immunities, 43 maps across 4 difficulties, 14 game modes, and 140+ individual rounds of wave spawns.

---

## 2. ERD & 3NF Normalization (16 Tables)
The complete Entity-Relationship Diagram is authored in **Draw.io** (`btd6_erd.drawio`) and documented with formal proofs in [`ERD_NORMALIZATION.md`](ERD_NORMALIZATION.md).

### The 16 Normalized Tables:
| # | Table Name | Type | Key Columns | 3NF Role |
|---|---|---|---|---|
| 1 | `categories` | Lookup | `category_id [PK]`, `category_name [UQ]` | Isolates category metadata from towers |
| 2 | `damage_types` | Lookup | `damage_type_id [PK]`, `type_name [UQ]` | Normalizes elemental & physical damage affinities |
| 3 | `towers` | Core | `tower_id [PK]`, `category_id [FK]`, `name [UQ]` | Base monkeys (Dart, Super, Alchemist, etc.) |
| 4 | `upgrade_paths` | Lookup | `path_id [PK]`, `path_number [UQ]` | Normalizes Path 1, 2, 3 metadata |
| 5 | `tower_upgrades` | Child | `upgrade_id [PK]`, `tower_id [FK]`, `path_id [FK]` | 360 individual 5-tier upgrades |
| 6 | `tower_damage_types` | Junction | `(tower_id, damage_type_id) [PK, FK]` | Resolves M:N relationship between towers & damage |
| 7 | `heroes` | Core | `hero_id [PK]`, `name [UQ]` | Standalone leader monkeys (Quincy, Sauda, etc.) |
| 8 | `hero_levels` | Child | `hero_level_id [PK]`, `hero_id [FK]`, `level` | 1-20 level stats & perks (320 rows) |
| 9 | `hero_skins` | Child | `skin_id [PK]`, `hero_id [FK]` | Cosmetic skins with Monkey Money pricing |
| 10 | `bloons` | Core | `bloon_id [PK]`, `name [UQ]`, `rbe`, `speed` | Base bloon archetypes, MOABs, and Bosses |
| 11 | `bloon_immunities` | Junction | `(bloon_id, damage_type_id) [PK, FK]` | Resolves M:N immunities (Lead, Purple, Zebra, DDT) |
| 12 | `maps` | Core | `map_id [PK]`, `name [UQ]`, `difficulty` | 43 maps across Beginner, Intermediate, Adv, Expert |
| 13 | `game_modes` | Core | `mode_id [PK]`, `mode_name [UQ]` | Standard, Deflation, ABR, CHIMPS rulesets |
| 14 | `game_rounds` | Core | `round_id [PK]`, `round_number [UQ]` | Rounds 1 to 140 with total RBE tracking |
| 15 | `round_bloon_spawns` | Child | `spawn_id [PK]`, `round_id [FK]`, `bloon_id [FK]` | 1,364+ wave groups with camo/regrow/fortified tags |
| 16 | `monkey_knowledge` | Core | `knowledge_id [PK]`, `category_id [FK]` | Permanent account perks across 5 disciplines |

---

## 3. Integrity Constraints & Indexing

### A. Constraints:
- **CHECK Constraints:**
  - `towers.base_cost >= 0` and `range_val >= 0`
  - `tower_upgrades.tier BETWEEN 1 AND 5` and `cost_medium >= 0`
  - `upgrade_paths.path_number BETWEEN 1 AND 3`
  - `hero_levels.level BETWEEN 1 AND 20`
  - `bloons.speed > 0` and `bloons.rbe > 0`
  - `maps.difficulty IN ('Beginner', 'Intermediate', 'Advanced', 'Expert')`
  - `round_bloon_spawns.count > 0` and `spacing_seconds >= 0`
- **UNIQUE Constraints:**
  - `towers.name`, `heroes.name`, `bloons.name`, `maps.name`, `game_modes.mode_name`
  - Composite `(tower_id, path_id, tier)` on `tower_upgrades`
  - Composite `(hero_id, level)` on `hero_levels`

### B. Indexing:
- `idx_towers_category` on `towers(category_id)`
- `idx_upgrades_cost` on `tower_upgrades(cost_medium)`
- `idx_bloons_moab` on `bloons(is_moab_class)`
- `idx_maps_diff` on `maps(difficulty)`
- `idx_spawns_round` on `round_bloon_spawns(round_id)`
- `idx_spawns_bloon` on `round_bloon_spawns(bloon_id)`

---

## 4. ORM Operations & Queries

### A. CRUD Operations
Full Create, Read, Update, and Delete operations implemented in `crud.py` and exposed in both CLI (`cli.py`) and Web GUI (`app.py`).

### B. Multi-Table Join Query (Req 6b)
A complex 5-table join (`game_rounds` &rarr; `round_bloon_spawns` &rarr; `bloons` &rarr; `bloon_immunities` &rarr; `damage_types`) aggregating total bloons, max speed, camo counts, and all resisted damage types per round.

### C. SQL Views (Req 6c)
- `vw_tower_upgrades_summary`: Precomputed overview with total available upgrades, average cost, and maximum tier-5 single upgrade cost.
- `vw_moab_class_bloons`: Ranking of MOABs and Bosses by RBE threat score and active damage immunities.

### D. Stored Procedures (Req 6d)
- `sp_calculate_tower_cost(IN tower_name, OUT base, OUT upgrades, OUT grand_total)`: Calculates purchase price plus all 15 upgrades.
- `sp_get_round_danger_report(IN round_number)`: Generates full wave spawns and damage resistance breakdown for any round (e.g. Round 63).

---

## 5. Extra Credit Implementations (+27%)

| Requirement | Points | Description | Status |
|---|---|---|---|
| **7a** | **+6%** | Responsive Web GUI Front-End with full CRUD on Towers, Heroes, Bloons, Maps | **Complete** |
| **7b** | **+6%** | Natural Language LLM to SQL Query Assistant in GUI | **Complete** |
| **7c** | **+6%** | Deployment readiness via Docker Compose & Cloud guide | **Complete** |
| **7d** | **+6%** | Large authentic dataset exceeding 2,000 rows (**2,576 rows**) | **Complete** |
| **8a** | **+3%** | GitHub Repository URL | **Complete** |

---

## 6. Presentation & Demo Guide
- Interactive Reveal.js Slide Deck: [`presentation.html`](presentation.html)
- Markdown Slide Deck: [`presentation.md`](presentation.md)
- Step-by-Step Spoken Script: [`DEMO_SCRIPT.md`](DEMO_SCRIPT.md)
- Team Documentation: [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md)

---

## 7. Installation & Quickstart

### Prerequisites
- Python 3.10+
- MySQL Server 8.0+ / 26+

### Setup & Run
```bash
# 1. Clone repository
git clone https://github.com/EngineeringEvan/BTD6-Final.git
cd BTD6-Final

# 2. Install dependencies
pip install -r requirements.txt

# 3. Initialize schema and seed 2,576 rows
python import_data.py

# 4. Run automated verification tests
python test_orm.py

# 5. Launch Web GUI
python app.py
# Open http://127.0.0.1:5000 in your browser!

# 6. Or Launch Interactive Terminal CLI
python cli.py
```
