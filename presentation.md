# Bloons TD 6 Database Project - Presentation Slides Deck

**Course:** CMSC 4323 - Database Systems  
**Project:** Final Project (Topic: Bloons TD 6 Fandom Wiki)  
**Author:** EngineeringEvan  
**GitHub Repository:** [https://github.com/EngineeringEvan/BTD6-Final](https://github.com/EngineeringEvan/BTD6-Final)  
**Interactive Slides:** Open [`presentation.html`](presentation.html) in any browser!

---

## Slide 1: Title & Introduction
- **Project Title:** Bloons TD 6 Relational Database System
- **Topic:** Fandom Wiki - Bloons TD 6 by Ninja Kiwi
- **Technologies:** MySQL 8.0+, Python 3.13, SQLAlchemy 2.0 ORM, Flask REST API, Tailwind CSS, Natural Language LLM Engine
- **Presenter:** EngineeringEvan
- **GitHub:** https://github.com/EngineeringEvan/BTD6-Final

---

## Slide 2: Project Scope & Architecture
- **Why Bloons TD 6?**
  - Vast entity ecosystem: 24 Monkeys, 360 Upgrades across 3 Paths, 16 Heroes, 23 Bloons & Bosses, 43 Maps, 140+ Game Rounds.
- **Relational Deliverables:**
  - **16 Tables in 3rd Normal Form (3NF)** (exceeding requirement of 12+ tables).
  - Designed in **draw.io** (`btd6_erd.drawio`) and Visual Paradigm.
  - Full ORM implementation using SQLAlchemy.
  - **2,576 Legitimate Game Rows** imported directly from official game datasets.

---

## Slide 3: Normalization Process (3NF Proof)
1. **First Normal Form (1NF):**
   - Eliminated repeating groups and arrays (e.g. upgrades, hero levels, skins).
   - Ensured atomic attributes and defined primary keys.
2. **Second Normal Form (2NF):**
   - Removed partial dependencies in composite primary keys (`tower_damage_types`, `bloon_immunities`).
3. **Third Normal Form (3NF):**
   - Removed transitive dependencies by decomposing lookups (`categories`, `upgrade_paths`, `damage_types`).
   - Non-key attributes depend strictly and exclusively on the primary key.

---

## Slide 4: Integrity Constraints & Performance Indexing
- **CHECK Constraints:**
  - `towers.base_cost >= 0`
  - `tower_upgrades.tier BETWEEN 1 AND 5`
  - `maps.difficulty IN ('Beginner', 'Intermediate', 'Advanced', 'Expert')`
  - `bloons.speed > 0` and `bloons.rbe > 0`
- **UNIQUE Constraints:**
  - `towers.name`, `heroes.name`, `bloons.name`, `maps.name`
  - Composite UNIQUE `(tower_id, path_id, tier)` on `tower_upgrades`
- **Indexing:**
  - `idx_towers_category`
  - `idx_upgrades_cost`
  - `idx_bloons_moab`
  - `idx_maps_diff`
  - `idx_spawns_round` & `idx_spawns_bloon`

---

## Slide 5: Multi-Table Join Query (Requirement 6b)
- **5 Tables Joined:**
  - `game_rounds` &rarr; `round_bloon_spawns` &rarr; `bloons` &rarr; `bloon_immunities` &rarr; `damage_types`
- **Purpose:**
  - Aggregates round danger, total bloons, max speed, camo counts, and all resisted damage types into a single actionable battle intelligence report.

---

## Slide 6: Views & Stored Procedures
- **Views (Requirement 6c):**
  - `vw_tower_upgrades_summary`: Precomputed tower overview with upgrade count, average cost, and maximum tier-5 investment.
  - `vw_moab_class_bloons`: High-threat blimp and boss ranking with active damage immunities.
- **Stored Procedures (Requirement 6d):**
  - `sp_calculate_tower_cost`: Calculates base cost, sum of all 15 upgrade tiers, and total purchase investment.
  - `sp_get_round_danger_report`: Accepts round number input (e.g. 63) and returns all bloon waves with immunities.

---

## Slide 7: Live Demonstration (4-7 Minutes)
1. **CHECK Constraint Demo:** Insert negative tower base cost &rarr; rejected by database.
2. **INDEX Demo:** Run `SHOW INDEX FROM towers;` and `EXPLAIN SELECT * FROM round_bloon_spawns WHERE round_id = 63;` &rarr; shows B-tree index usage (`idx_spawns_round`).
3. **UPDATE Query Demo:** Modify tower range or cost live &rarr; persisted in database.
4. **Multi-Join Demo:** Filter high-threat rounds (RBE > 5,000) &rarr; multi-table aggregation.
5. **View & Stored Procedure Demo:** Run `sp_calculate_tower_cost('Super Monkey')` &rarr; calculates $963,905.
6. **Extra Credit 7a (GUI):** Interactive control center with live CRUD across Towers, Heroes, Bloons, and Maps.
7. **Extra Credit 7b (LLM):** Ask natural language questions &rarr; converts to SQL and displays live results.

---

## Slide 8: Extra Credit Summary & Lessons Learned
- **Extra Credit Summary (+27%):**
  - **7a (+6%):** Full-stack CRUD GUI Front-End
  - **7b (+6%):** Natural Language LLM SQL Engine
  - **7c (+6%):** Online deployment config (Docker & cloud ready)
  - **7d (+6%):** 2,576 legitimate rows populated
  - **8a (+3%):** GitHub Repo: `https://github.com/EngineeringEvan/BTD6-Final`
- **Lessons Learned:**
  - Structuring complex hierarchical upgrade trees in 3NF without losing tier progression.
  - Fast concurrent HTTP ingestion for hundreds of round wave files.
  - Safely sandboxing LLM natural language queries to prevent SQL injection.
