"""
Natural Language to SQL (LLM / Semantic Query Engine) for Bloons TD 6 Database.
Fulfills Extra Credit Requirement 7b:
'In the GUI, use a LLM to allow users to use natural language to ask questions
about the data in your database (not just use its existing knowledge).'
"""

import os
import re
import json
import urllib.request
from typing import Dict, Any, List
from sqlalchemy import text
from database import engine

SCHEMA_CONTEXT = """
Database Schema: bloons_td6_db (MySQL)
Tables:
1. categories (category_id PK, category_name VARCHAR UNIQUE, description VARCHAR)
   Values: Primary, Military, Magic, Support, Hero
2. damage_types (damage_type_id PK, type_name VARCHAR UNIQUE, description VARCHAR)
   Values: Normal, Sharp, Explosive, Energy, Fire, Magic, Plasma, Acid
3. towers (tower_id PK, name VARCHAR UNIQUE, category_id FK, base_cost INT, attack_type VARCHAR, range_val DECIMAL, footprint VARCHAR, description TEXT)
4. upgrade_paths (path_id PK, path_number INT UNIQUE, path_name VARCHAR)
   Values: 1 (Top Path), 2 (Middle Path), 3 (Bottom Path)
5. tower_upgrades (upgrade_id PK, tower_id FK, path_id FK, tier INT [1-5], upgrade_name VARCHAR, cost_medium INT, description TEXT)
6. tower_damage_types (tower_id PK FK, damage_type_id PK FK, is_innate BOOLEAN)
7. heroes (hero_id PK, name VARCHAR UNIQUE, base_cost INT, leveling_speed VARCHAR, default_attack_type VARCHAR, description TEXT)
8. hero_levels (hero_level_id PK, hero_id FK, level INT [1-20], xp_required INT, benefits TEXT)
9. hero_skins (skin_id PK, hero_id FK, skin_name VARCHAR, monkey_money_cost INT, release_version VARCHAR)
10. bloons (bloon_id PK, name VARCHAR UNIQUE, speed DECIMAL, rbe INT, is_camo_default BOOLEAN, is_moab_class BOOLEAN, is_boss BOOLEAN)
11. bloon_immunities (bloon_id PK FK, damage_type_id PK FK, immunity_notes VARCHAR)
12. maps (map_id PK, name VARCHAR UNIQUE, difficulty VARCHAR ['Beginner', 'Intermediate', 'Advanced', 'Expert'], track_length_meters DECIMAL, number_of_entrances INT, number_of_exits INT)
13. game_modes (mode_id PK, mode_name VARCHAR UNIQUE, difficulty_category VARCHAR, starting_cash INT, starting_lives INT, end_round INT)
14. game_rounds (round_id PK, round_number INT UNIQUE [1-200], total_rbe INT, is_freeplay BOOLEAN)
15. round_bloon_spawns (spawn_id PK, round_id FK, bloon_id FK, round_set VARCHAR ['DefaultRoundSet', 'AlternateRoundSet', 'EnduranceRoundSet'], count INT, spacing_seconds DECIMAL, is_camo BOOLEAN, is_regrow BOOLEAN, is_fortified BOOLEAN)
16. monkey_knowledge (knowledge_id PK, category_id FK, name VARCHAR UNIQUE, tier INT, monkey_money_cost INT, effect_description TEXT)
"""

def generate_sql_from_prompt(prompt: str) -> str:
    """
    Translates natural language to SQL using LLM API if configured,
    or our built-in schema-aware semantic translator.
    """
    global last_gemini_model
    last_gemini_model = None
    clean_p = prompt.strip().lower()
    openai_key = os.getenv("OPENAI_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY")

    if openai_key:
        try:
            return call_openai_llm(prompt, openai_key)
        except Exception as e:
            print(f"OpenAI API call failed, using semantic fallback: {e}")
    elif gemini_key:
        try:
            return call_gemini_llm(prompt, gemini_key)
        except Exception as e:
            print(f"Gemini API call failed, using semantic fallback: {e}")

    # Built-in Schema-Aware Semantic NL-to-SQL Engine
    return semantic_nl_to_sql(clean_p)


def call_openai_llm(prompt: str, api_key: str) -> str:
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": f"You are an expert MySQL SQL generator for Bloons TD 6. Generate ONLY valid executable MySQL SELECT query based on schema:\n{SCHEMA_CONTEXT}\nOutput ONLY the SQL code without markdown backticks or commentary."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.0
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=10) as resp:
        res = json.loads(resp.read().decode())
        sql = res["choices"][0]["message"]["content"].strip()
        sql = re.sub(r"^```sql", "", sql, flags=re.IGNORECASE)
        sql = re.sub(r"^```", "", sql)
        sql = re.sub(r"```$", "", sql).strip()
        return sql


# gemini-2.5-flash returns HTTP 404 for this API key.
GEMINI_MODELS = (
    "gemini-3-flash-preview",
    "gemini-3.8-flash",
    "gemini-3.5-flash",
    "gemini-flash-latest",
)
last_gemini_model = None


def call_gemini_text(api_key: str, instruction: str) -> str:
    """Send one prompt to the first Gemini model that responds."""
    global last_gemini_model
    import urllib.error
    last_error = "Gemini request failed"
    for model in GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": instruction}]}],
            "generationConfig": {"temperature": 0},
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=40) as resp:
                res = json.loads(resp.read().decode())
                last_gemini_model = model
                return res["candidates"][0]["content"]["parts"][0]["text"].strip()
        except urllib.error.HTTPError as exc:
            last_error = f"HTTP {exc.code}: {exc.read().decode(errors='replace')[:240]}"
            if exc.code not in (400, 404, 429, 503):
                break
        except Exception as exc:
            last_error = str(exc)
            if "timed out" not in last_error.lower() and "timeout" not in last_error.lower():
                break
    raise RuntimeError(last_error)


def call_gemini_llm(prompt: str, api_key: str) -> str:
    sql = call_gemini_text(
        api_key,
        "Generate ONLY a valid MySQL SELECT query based on schema:\n"
        f"{SCHEMA_CONTEXT}\nUser question: {prompt}\n"
        "Do not return explanations or markdown ticks. Add LIMIT 50 unless the question asks for a count.",
    )
    sql = re.sub(r"^```sql", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"^```", "", sql)
    sql = re.sub(r"```$", "", sql).strip()
    return sql.split(";")[0].strip()


def semantic_nl_to_sql(p: str) -> str:
    """
    Semantic NL-to-SQL translator mapping natural language concepts
    to optimized relational SQL queries against the Bloons TD 6 database.
    """
    # 1. Towers queries
    if "most expensive" in p and "tower" in p:
        return "SELECT tower_id, name, base_cost, attack_type, range_val FROM towers ORDER BY base_cost DESC LIMIT 10;"
    if "cheapest" in p and "tower" in p:
        return "SELECT tower_id, name, base_cost, attack_type, range_val FROM towers ORDER BY base_cost ASC LIMIT 10;"
    if "magic" in p and ("tower" in p or "monkey" in p):
        return "SELECT t.tower_id, t.name, c.category_name, t.base_cost, t.attack_type FROM towers t JOIN categories c ON t.category_id = c.category_id WHERE c.category_name = 'Magic' ORDER BY t.base_cost ASC;"
    if "primary" in p and ("tower" in p or "monkey" in p):
        return "SELECT t.tower_id, t.name, c.category_name, t.base_cost, t.attack_type FROM towers t JOIN categories c ON t.category_id = c.category_id WHERE c.category_name = 'Primary' ORDER BY t.base_cost ASC;"
    if "military" in p and ("tower" in p or "monkey" in p):
        return "SELECT t.tower_id, t.name, c.category_name, t.base_cost, t.attack_type FROM towers t JOIN categories c ON t.category_id = c.category_id WHERE c.category_name = 'Military' ORDER BY t.base_cost ASC;"
    if "support" in p and ("tower" in p or "monkey" in p):
        return "SELECT t.tower_id, t.name, c.category_name, t.base_cost, t.attack_type FROM towers t JOIN categories c ON t.category_id = c.category_id WHERE c.category_name = 'Support' ORDER BY t.base_cost ASC;"
    
    # Cost comparisons
    cost_gt = re.search(r"(?:cost|price)\s*(?:more than|greater than|>)\s*(\d+)", p)
    if cost_gt and "tower" in p:
        val = cost_gt.group(1)
        return f"SELECT tower_id, name, base_cost, attack_type, range_val FROM towers WHERE base_cost > {val} ORDER BY base_cost ASC;"
    
    cost_lt = re.search(r"(?:cost|price)\s*(?:less than|<)\s*(\d+)", p)
    if cost_lt and "tower" in p:
        val = cost_lt.group(1)
        return f"SELECT tower_id, name, base_cost, attack_type, range_val FROM towers WHERE base_cost < {val} ORDER BY base_cost ASC;"

    # 2. Upgrades queries
    if "tier 5" in p or "t5" in p or "most expensive upgrade" in p:
        return "SELECT u.upgrade_name, t.name AS tower_name, u.tier, u.cost_medium, p.path_name FROM tower_upgrades u JOIN towers t ON u.tower_id = t.tower_id JOIN upgrade_paths p ON u.path_id = p.path_id WHERE u.tier = 5 ORDER BY u.cost_medium DESC LIMIT 10;"
    if "upgrade" in p and ("super monkey" in p or "dart monkey" in p or "sniper" in p):
        tower_sub = "Super Monkey" if "super" in p else ("Dart Monkey" if "dart" in p else "Sniper Monkey")
        return f"SELECT u.tier, p.path_name, u.upgrade_name, u.cost_medium, u.description FROM tower_upgrades u JOIN towers t ON u.tower_id = t.tower_id JOIN upgrade_paths p ON u.path_id = p.path_id WHERE t.name = '{tower_sub}' ORDER BY p.path_number, u.tier;"

    # 3. Bloons & MOABs queries
    if "moab" in p or "blimp" in p:
        return "SELECT bloon_id, name, speed, rbe, is_moab_class, is_boss FROM bloons WHERE is_moab_class = TRUE ORDER BY rbe DESC;"
    if "boss" in p:
        return "SELECT bloon_id, name, speed, rbe FROM bloons WHERE is_boss = TRUE ORDER BY rbe DESC;"
    if "fastest bloon" in p or "fast bloon" in p:
        return "SELECT bloon_id, name, speed, rbe FROM bloons ORDER BY speed DESC LIMIT 10;"
    if "highest rbe" in p or "tough" in p:
        return "SELECT bloon_id, name, speed, rbe, is_moab_class FROM bloons ORDER BY rbe DESC LIMIT 10;"

    # 4. Immunities queries
    if "immune" in p or "resistance" in p or "resist" in p:
        dtype = "Explosive" if "explos" in p or "bomb" in p else ("Sharp" if "sharp" in p or "dart" in p else ("Energy" if "energy" in p else ("Fire" if "fire" in p else "Magic")))
        return f"SELECT b.name AS bloon_name, dt.type_name AS resisted_type, bi.immunity_notes FROM bloons b JOIN bloon_immunities bi ON b.bloon_id = bi.bloon_id JOIN damage_types dt ON bi.damage_type_id = dt.damage_type_id WHERE dt.type_name = '{dtype}';"

    # 5. Maps queries
    if "expert" in p and "map" in p:
        return "SELECT map_id, name, difficulty, track_length_meters, number_of_entrances, number_of_exits FROM maps WHERE difficulty = 'Expert' ORDER BY track_length_meters ASC;"
    if "beginner" in p and "map" in p:
        return "SELECT map_id, name, difficulty, track_length_meters FROM maps WHERE difficulty = 'Beginner' ORDER BY track_length_meters DESC;"
    if "shortest map" in p or "short map" in p:
        return "SELECT map_id, name, difficulty, track_length_meters FROM maps ORDER BY track_length_meters ASC LIMIT 5;"
    if "longest map" in p or "long map" in p:
        return "SELECT map_id, name, difficulty, track_length_meters FROM maps ORDER BY track_length_meters DESC LIMIT 5;"

    # 6. Heroes queries
    if "hero" in p:
        if "skin" in p:
            return "SELECT h.name AS hero_name, s.skin_name, s.monkey_money_cost, s.release_version FROM hero_skins s JOIN heroes h ON s.hero_id = h.hero_id ORDER BY h.name, s.skin_name;"
        if "cheap" in p or "cost" in p:
            return "SELECT hero_id, name, base_cost, leveling_speed, default_attack_type FROM heroes ORDER BY base_cost ASC;"
        return "SELECT hero_id, name, base_cost, leveling_speed, default_attack_type, description FROM heroes ORDER BY name ASC;"

    # 7. Rounds & Spawns queries
    round_match = re.search(r"round\s*(\d+)", p)
    if round_match:
        r_num = round_match.group(1)
        return f"SELECT r.round_number, b.name AS bloon_name, s.count, s.spacing_seconds, s.is_camo, s.is_regrow, s.is_fortified FROM game_rounds r JOIN round_bloon_spawns s ON r.round_id = s.round_id JOIN bloons b ON s.bloon_id = b.bloon_id WHERE r.round_number = {r_num};"

    # Default fallback: overview of towers
    return "SELECT t.tower_id, t.name, c.category_name, t.base_cost, t.attack_type, t.range_val FROM towers t JOIN categories c ON t.category_id = c.category_id ORDER BY t.base_cost DESC LIMIT 15;"


def execute_nl_query(prompt: str) -> Dict[str, Any]:
    """
    Executes a natural language query:
    1. Generates SQL
    2. Validates query is read-only (SELECT)
    3. Executes query against bloons_td6_db
    4. Formats rows and provides AI explanation
    """
    sql = generate_sql_from_prompt(prompt)
    
    # Safety verification: only single read-only SELECT/WITH/SHOW/DESCRIBE/EXPLAIN allowed
    clean_sql = sql.strip().strip(";").strip()
    first_token = clean_sql.split()[0].upper() if clean_sql else ""
    has_multi_stmt = ";" in clean_sql
    has_write_kw = bool(re.search(r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|GRANT|REVOKE)\b", clean_sql, re.IGNORECASE))
    if first_token not in ["SELECT", "WITH", "SHOW", "DESCRIBE", "EXPLAIN"] or has_multi_stmt or has_write_kw:
        return {
            "prompt": prompt,
            "sql": sql,
            "success": False,
            "error": "Security Restriction: Only read-only queries (SELECT) are permitted via Natural Language LLM interface.",
            "columns": [],
            "rows": [],
            "explanation": "Query execution blocked for database safety."
        }

    try:
        with engine.connect() as conn:
            res = conn.execute(text(clean_sql))
            columns = list(res.keys())
            raw_rows = res.fetchall()
            
            # Serialize rows
            serialized_rows = []
            for r in raw_rows:
                row_dict = {}
                for col, val in zip(columns, r):
                    if hasattr(val, "__float__"):
                        row_dict[col] = float(val)
                    else:
                        row_dict[col] = str(val) if val is not None else None
                serialized_rows.append(row_dict)

            explanation = (
                f"Generated SQL query inspected the database for '{prompt}'. "
                f"Successfully retrieved {len(serialized_rows)} record(s) matching your criteria."
            )
            engine_name = "keyword-fallback"
            used_llm = False
            gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
            if gemini_key and last_gemini_model:
                engine_name = last_gemini_model
                used_llm = True
                preview = json.dumps(serialized_rows[:25], default=str)
                try:
                    explanation = call_gemini_text(
                        gemini_key,
                        "Answer the question using ONLY these MySQL rows. "
                        "Do not use outside knowledge. One to three sentences, with a specific value from the rows.\n"
                        f"Question: {prompt}\nRows: {preview}",
                    )
                except Exception:
                    pass

            return {
                "prompt": prompt,
                "sql": clean_sql + ";",
                "success": True,
                "error": None,
                "count": len(serialized_rows),
                "columns": columns,
                "rows": serialized_rows,
                "explanation": explanation,
                "answer": explanation,
                "engine": engine_name,
                "used_llm": used_llm,
            }
    except Exception as e:
        return {
            "prompt": prompt,
            "sql": clean_sql + ";",
            "success": False,
            "error": str(e),
            "columns": [],
            "rows": [],
            "explanation": f"Database execution error: {e}"
        }


if __name__ == "__main__":
    test_queries = [
        "Which towers cost more than 1000?",
        "Show me all magic towers",
        "What bloons spawn on round 63?",
        "What are the top 5 highest RBE bloons?",
        "What bloons are immune to explosive damage?"
    ]
    for q in test_queries:
        out = execute_nl_query(q)
        print(f"\nQ: {q}")
        print(f"SQL: {out['sql']}")
        print(f"Count: {out.get('count')}")
