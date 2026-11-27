# Bloons TD 6 Database Presentation & Demo Script (4-7 Minutes)

**Course:** CMSC 4323 - Database Systems  
**Presenter:** EngineeringEvan  
**Target Duration:** 4 to 7 minutes  
**Artifacts to Have Open:**
1. Browser Tab 1: Control Center GUI at `http://127.0.0.1:5000/`
2. Browser Tab 2: Interactive ERD at `http://127.0.0.1:5000/erd`
3. Browser Tab 3: Presentation Slides at `presentation.html`
4. Terminal: `python cli.py` (optional backup)

---

## Timeline & Spoken Guide

### Minute 0:00 - 1:00: Topic & 3NF Normalization
- **Spoken:**
  > "Hello everyone! For our final database project, we chose the Bloons TD 6 Fandom Wiki. Bloons TD 6 has a rich game ecology with distinct monkeys, three-path upgrade branches, damage affinities, heroes, bloons with immunities, and over 140 rounds of wave spawns.
  > 
  > We modeled this domain in draw.io using **16 fully normalized tables** strictly conforming to **Third Normal Form (3NF)**.
  > 
  > In 1NF, we eliminated repeating groups like comma-separated upgrades and hero skins. In 2NF, composite keys like `tower_damage_types` and `bloon_immunities` were isolated so no attributes depend on partial keys. In 3NF, we removed transitive dependencies by decomposing categories, paths, and damage types into lookup tables."

---

### Minute 1:00 - 2:00: Constraints & Indexing Demonstration
- **Action:** Open terminal or click on Demo in the GUI.
- **Spoken:**
  > "Requirement 4 asked for CHECK or UNIQUE constraints and indexes.
  > 
  > Let's demonstrate our `CHECK` constraint live. In our `towers` table, we enforce `CHECK (base_cost >= 0)`. If someone attempts to insert a tower with a negative cost of -$500, MySQL immediately raises error 3819 and rolls back the transaction.
  > 
  > Similarly, our `UNIQUE` constraint prevents duplicate tower names. Attempting to add a second 'Dart Monkey' triggers MySQL Error 1062.
  > 
  > For performance, we added B-tree indexes including `idx_towers_category`, `idx_upgrades_cost`, and `idx_spawns_round` to optimize round and damage lookup queries across our large dataset. Running `SHOW INDEX FROM round_bloon_spawns;` or `EXPLAIN SELECT * FROM round_bloon_spawns WHERE round_id = 63;` confirms MySQL uses `idx_spawns_round` instead of a full table scan."

---

### Minute 2:00 - 3:00: CRUD & UPDATE Query Demonstration
- **Action:** Go to GUI Tab **Towers CRUD** &rarr; Click edit on **Dart Monkey** &rarr; change range to `38.0` &rarr; click Save.
- **Spoken:**
  > "Here is our full CRUD front-end built for Extra Credit 7a.
  > 
  > We can create, read, update, and delete entities across the database. Watch our live `UPDATE` query: we'll select Dart Monkey, update its range from 32 to 38, and save. The ORM immediately commits the change to MySQL.
  > 
  > Deletions automatically cascade cleanly to all 15 child upgrade records and damage types, preserving referential integrity."

---

### Minute 3:00 - 4:15: Multi-Join Query, View & Stored Procedures
- **Action:**
  1. Click **Multi-Join Query** tab &rarr; run with RBE >= 3000.
  2. Click **SQL Views** tab &rarr; show `vw_tower_upgrades_summary`.
  3. Click **Stored Procedures** tab &rarr; select **Super Monkey** &rarr; click **Call sp_calculate_tower_cost**.
  4. Select **Round 63** &rarr; click **Call sp_get_round_danger_report**.
- **Spoken:**
  > "For Requirement 6b, we built a 5-table join query connecting `game_rounds`, `round_bloon_spawns`, `bloons`, `bloon_immunities`, and `damage_types`. It aggregates total wave bloons, max speed, and resisted damage types per round.
  > 
  > For Requirement 6c, our views calculate real-time analytics. `vw_tower_upgrades_summary` computes the average and max upgrade cost across every tower.
  > 
  > For Requirement 6d, we implemented two stored procedures. `sp_calculate_tower_cost` calculates the purchase price plus all 15 upgrade tiers. For the Super Monkey, the base cost is $2,500, upgrades total $961,405, giving a grand total investment of $963,905!
  > 
  > Our second procedure, `sp_get_round_danger_report`, analyzes infamous rounds like Round 63, revealing the dense Ceramic rushes and active immunities."

---

### Minute 4:15 - 5:45: Extra Credit (GUI, LLM Assistant & 2,576 Rows)
- **Action:**
  1. Click **Natural Language LLM (7b)** tab.
  2. Click pill: *"What bloons are immune to explosive damage?"* &rarr; Click **Ask AI**.
  3. Type: *"Which towers cost more than 1000?"* &rarr; Click **Ask AI**.
- **Spoken:**
  > "Now for our Extra Credit features:
  > 
  > First, **7d (+6%)**: we imported authentic BTD6 game data covering towers, all 360 upgrades, heroes, maps, and rounds 1 through 140, giving us **2,576 legitimate rows** in MySQL.
  > 
  > Second, **7b (+6%)**: in our GUI, we built a Natural Language LLM query engine. Users can ask questions in plain English—for example: *'What bloons are immune to explosive damage?'*
  > 
  > The system parses the question, generates a valid, read-only SQL query with joins, executes it against MySQL, and displays the exact records: Black, Zebra, and DDT! It also works for cost filters, like *'Which towers cost more than 1000?'*, returning the exact matching towers.
  > 
  > Third, **7c (+6%)**: the entire stack is Dockerized with Docker Compose and cloud deployment configs ready for 1-click hosting on Render/Railway."

---

### Minute 5:45 - 6:30: Challenges, Lessons Learned & Conclusion
- **Spoken:**
  > "The biggest challenges we encountered were structuring the multi-tiered 3-path upgrade hierarchy into clean 3NF without losing tier ordering, and concurrently fetching and parsing hundreds of game round files. We learned how proper database normalization eliminates data redundancy while indexing preserves high-speed query execution.
  > 
  > All code, documentation, and presentation artifacts are available on our public GitHub repository at `EngineeringEvan/BTD6-Final`. Thank you, and we'd be happy to answer any questions!"
