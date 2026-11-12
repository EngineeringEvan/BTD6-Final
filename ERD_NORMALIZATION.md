# Bloons TD 6 Database System - ERD & 3NF Normalization Documentation

**Course:** CMSC 4323 - Database Systems  
**Project:** Final Database Project  
**Topic:** Bloons TD 6 (Fandom Wiki: [https://bloons.fandom.com/wiki/Bloons_TD_6](https://bloons.fandom.com/wiki/Bloons_TD_6))  
**Repository:** [https://github.com/EngineeringEvan/BTD6-Final](https://github.com/EngineeringEvan/BTD6-Final)  
**ERD File:** [`btd6_erd.drawio`](btd6_erd.drawio) (Open directly in [draw.io](https://app.diagrams.net/))

---

## 1. System Overview & Scope

Bloons TD 6 (BTD6) by Ninja Kiwi is a rich tower defense game featuring distinct monkeys (towers), upgrade paths, damage types, heroes with leveling abilities and cosmetic skins, bloon archetypes with special properties and immunities, maps of varying difficulties, game modes, monkey knowledge trees, and round-by-round bloon spawn sets.

Our relational database model captures this entire domain with **16 normalized tables**, all strictly adhering to **Third Normal Form (3NF)**.

---

## 2. Normalization Process & Proof of 3NF

### A. First Normal Form (1NF) Requirements:
1. **Atomic Values**: Every cell contains a single indivisible value. For example, instead of storing comma-separated upgrades inside `towers` (e.g. `"Sharp Shots, Razor Darts, Spike-o-pult"`), each upgrade is an individual row in `tower_upgrades`.
2. **No Repeating Groups**: We eliminated repeating columns like `upgrade1`, `upgrade2`, `upgrade3` or `skin1`, `skin2`. These are normalized into separate child tables with Foreign Keys.
3. **Primary Key Defined**: Every table has a distinct primary key (surrogate or composite) uniquely identifying each tuple.

### B. Second Normal Form (2NF) Requirements:
1. The table must be in **1NF**.
2. **No Partial Functional Dependencies**: No non-prime attribute may depend on only a proper subset of a composite primary key.
   - Example 1: `tower_damage_types` has composite PK `(tower_id, damage_type_id)`. The attribute `is_innate` depends on BOTH the specific tower and that specific damage type.
   - Example 2: `bloon_immunities` has composite PK `(bloon_id, damage_type_id)`. The attribute `immunity_notes` describes the interaction between both keys.
   - Example 3: `tower_upgrades` uses surrogate key `upgrade_id` with unique constraint `(tower_id, path_id, tier)`. All upgrade attributes (`cost_medium`, `description`, `upgrade_name`) depend on that combination.

### C. Third Normal Form (3NF) Requirements:
1. The table must be in **2NF**.
2. **No Transitive Dependencies**: No non-prime attribute functionally depends on another non-prime attribute ($X \to Y \to Z$ is eliminated).
   - *Case 1 (Tower Categories):* In an unnormalized design, `towers` might contain `category_name` and `category_description`. If `tower_id -> category_name` and `category_name -> category_description`, a transitive dependency exists. We decomposed this into `categories(category_id, category_name, description)` and stored only `category_id` in `towers`.
   - *Case 2 (Upgrade Paths):* In an unnormalized design, `tower_upgrades` might store path names ("Top Path", "Middle Path", "Bottom Path"). We normalized paths into `upgrade_paths(path_id, path_number, path_name)` so changes to path metadata do not cause update anomalies.
   - *Case 3 (Hero Progression & Skins):* Rather than storing hero levels and skin purchases in `heroes`, they are factored into `hero_levels` and `hero_skins`.

---

## 3. Relational Schema & Table Definitions (16 Tables)

```
1.  categories          (category_id [PK], category_name [UQ], description)
2.  damage_types        (damage_type_id [PK], type_name [UQ], description)
3.  towers              (tower_id [PK], name [UQ], category_id [FK], base_cost, attack_type, range_val, footprint, description)
4.  upgrade_paths       (path_id [PK], path_number [UQ], path_name)
5.  tower_upgrades      (upgrade_id [PK], tower_id [FK], path_id [FK], tier, upgrade_name, cost_medium, description) [UQ(tower_id, path_id, tier)]
6.  tower_damage_types  (tower_id [PK, FK], damage_type_id [PK, FK], is_innate)
7.  heroes              (hero_id [PK], name [UQ], base_cost, leveling_speed, default_attack_type, description)
8.  hero_levels         (hero_level_id [PK], hero_id [FK], level, xp_required, benefits) [UQ(hero_id, level)]
9.  hero_skins          (skin_id [PK], hero_id [FK], skin_name, monkey_money_cost, release_version) [UQ(hero_id, skin_name)]
10. bloons              (bloon_id [PK], name [UQ], speed, rbe, is_camo_default, is_moab_class, is_boss)
11. bloon_immunities    (bloon_id [PK, FK], damage_type_id [PK, FK], immunity_notes)
12. maps                (map_id [PK], name [UQ], difficulty, track_length_meters, number_of_entrances, number_of_exits)
13. game_modes          (mode_id [PK], mode_name [UQ], difficulty_category, starting_cash, starting_lives, end_round)
14. game_rounds         (round_id [PK], round_number [UQ], total_rbe, is_freeplay)
15. round_bloon_spawns  (spawn_id [PK], round_id [FK], bloon_id [FK], count, spacing_seconds, is_camo, is_regrow, is_fortified)
16. monkey_knowledge   (knowledge_id [PK], category_id [FK], name [UQ], tier, monkey_money_cost, effect_description)
```

---

## 4. Integrity Constraints & Performance Optimization

### A. CHECK Constraints:
- `towers.base_cost >= 0`
- `towers.range_val >= 0`
- `tower_upgrades.tier BETWEEN 1 AND 5`
- `tower_upgrades.cost_medium >= 0`
- `upgrade_paths.path_number BETWEEN 1 AND 3`
- `heroes.base_cost >= 0`
- `hero_levels.level BETWEEN 1 AND 20`
- `hero_levels.xp_required >= 0`
- `hero_skins.monkey_money_cost >= 0`
- `bloons.speed > 0`
- `bloons.rbe > 0`
- `maps.difficulty IN ('Beginner', 'Intermediate', 'Advanced', 'Expert')`
- `maps.track_length_meters > 0`
- `maps.number_of_entrances >= 1`
- `maps.number_of_exits >= 1`
- `game_modes.starting_cash >= 0`
- `game_modes.starting_lives >= 1`
- `game_rounds.round_number BETWEEN 1 AND 200`
- `game_rounds.total_rbe >= 0`
- `round_bloon_spawns.count > 0`
- `round_bloon_spawns.spacing_seconds >= 0`
- `monkey_knowledge.tier BETWEEN 1 AND 5`
- `monkey_knowledge.monkey_money_cost >= 0`

### B. UNIQUE Constraints:
- `categories.category_name`
- `damage_types.type_name`
- `towers.name`
- `upgrade_paths.path_number`
- `heroes.name`
- `bloons.name`
- `maps.name`
- `game_modes.mode_name`
- `game_rounds.round_number`
- `monkey_knowledge.name`
- Composite UNIQUE: `(tower_id, path_id, tier)` on `tower_upgrades`
- Composite UNIQUE: `(hero_id, level)` on `hero_levels`
- Composite UNIQUE: `(hero_id, skin_name)` on `hero_skins`

### C. Foreign Key Actions (Referential Integrity):
- `ON DELETE CASCADE` on child entities (`tower_upgrades`, `tower_damage_types`, `hero_levels`, `hero_skins`, `bloon_immunities`, `round_bloon_spawns`) so cleaning up a parent tower, hero, or round preserves database hygiene without orphaned rows.
- `ON DELETE RESTRICT` on reference lookup tables (`categories`, `upgrade_paths`, `damage_types`) preventing accidental deletion of foundational types while dependent entities exist.

### D. Indexes:
- `idx_towers_category` on `towers(category_id)`
- `idx_upgrades_cost` on `tower_upgrades(cost_medium)`
- `idx_bloons_moab` on `bloons(is_moab_class)`
- `idx_maps_diff` on `maps(difficulty)`
- `idx_spawns_round` on `round_bloon_spawns(round_id)`
- `idx_spawns_bloon` on `round_bloon_spawns(bloon_id)`

---

## 5. Visual ERD File
Open [`btd6_erd.drawio`](btd6_erd.drawio) in **draw.io** or Visual Paradigm to view the full visual layout with all 16 tables and crow's foot relationships.
