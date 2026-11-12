# CMSC 4323 - Project Team & Member Contributions

**Course:** CMSC 4323 - Database Systems  
**Project:** Final Database Project  
**Repository:** [https://github.com/EngineeringEvan/BTD6-Final](https://github.com/EngineeringEvan/BTD6-Final)  
**Topic:** Bloons TD 6 Fandom Wiki ([https://bloons.fandom.com/wiki/Bloons_TD_6](https://bloons.fandom.com/wiki/Bloons_TD_6))

---

## Member Contribution Breakdown

### Evan Krizer (`EngineeringEvan` / `evan.krizer@eagles.oc.edu`)
- **Role:** Database Architect, Lead ORM & Full-Stack Developer
- **Contributions:**
  1. **Data Modeling & 3NF Normalization:**
     - Designed and documented the 16-table relational schema in Draw.io (`btd6_erd.drawio`).
     - Derived functional dependencies and authored formal 1NF, 2NF, and 3NF normalization proofs.
     - Implemented CHECK constraints, UNIQUE constraints, Foreign Keys with cascading rules, and B-tree indexes.
  2. **Database Engine & ORM Engineering:**
     - Developed declarative SQLAlchemy 2.0 ORM models in `models.py`.
     - Created raw MySQL DDL in `schema.sql` including tables, views, and stored procedures.
     - Built comprehensive CRUD data access layer in `crud.py`.
     - Authored complex 5-table multi-join query (`query_multi_join_round_danger`).
  3. **Data Ingestion & Big Dataset Extra Credit (+6%):**
     - Developed concurrent multi-threaded ingestion pipeline in `import_data.py`.
     - Extracted authentic BTD6 game assets across 140 rounds, 24 towers, 360 upgrades, 16 heroes, and 43 maps.
     - Seeded **2,397 legitimate rows** into the database (surpassing the 2,000+ row requirement).
  4. **Full-Stack Web GUI Extra Credit (+6%):**
     - Developed Flask REST API in `app.py` with endpoints for towers, heroes, bloons, maps, and queries.
     - Built modern responsive front-end in `templates/index.html` with Tailwind CSS, modals, and tables.
  5. **Natural Language LLM Query Engine Extra Credit (+6%):**
     - Developed schema-grounded NL-to-SQL translation engine in `nl_sql.py`.
     - Integrated safe read-only SQL validation and interactive chat interface.
  6. **DevOps, Version Control & Presentation Artifacts (+3%):**
     - Initialized Git repository and configured GitHub remote at `EngineeringEvan/BTD6-Final`.
     - Authored presentation slide deck (`presentation.html` & `presentation.md`) and 4-7 minute demo script (`DEMO_SCRIPT.md`).
     - Configured containerization with `Dockerfile` and `docker-compose.yml`.

---

## Verification & Peer Sign-Off
All functional and extra credit criteria were developed, tested, and validated in an integrated local environment against live MySQL Server 26.7.
