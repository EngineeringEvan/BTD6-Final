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

SQL_RULES = """
Write one MySQL SELECT that answers the question.
Rules:
- Use only tables and columns from the schema. Output the SQL only, no markdown and no explanation.
- Select names and the numbers the question is about. Skip *_id columns unless the user asked for ids.
- Join lookup tables so the result shows names (category, damage type, tower, bloon, map) instead of foreign keys.
- Alias columns in plain words: tower, category, cost, bloon, rbe, speed, map, difficulty.
- One winner (most, least, highest, lowest, fastest, slowest, cheapest, longest, shortest): ORDER BY that column and LIMIT 1, and include the ranking column.
- "Top N": LIMIT N. A filtered list: ORDER BY the most relevant column and LIMIT 25.
- "How many" or "count": one row, COUNT(*) AS total (or SUM of a count column when they want a total of spawned bloons).
- Tower price is towers.base_cost. Upgrade price is tower_upgrades.cost_medium. Hero price is heroes.base_cost.
- Round questions: filter game_rounds.round_number. Unless the user names another set, also filter round_bloon_spawns.round_set = 'DefaultRoundSet'.
- Category names are exactly Primary, Military, Magic, Support, Hero.
"""

def generate_sql_from_prompt(prompt: str, failure: str = "") -> str:
    """
    Translates natural language to SQL using LLM API if configured,
    or our built-in schema-aware semantic translator.
    """
    global last_gemini_model
    if not failure:
        last_gemini_model = None
    clean_p = prompt.strip().lower()
    openai_key = os.getenv("OPENAI_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY")

    if openai_key:
        try:
            return call_openai_llm(prompt, openai_key, failure)
        except Exception as e:
            print(f"OpenAI API call failed, using semantic fallback: {e}")
    elif gemini_key:
        try:
            return call_gemini_llm(prompt, gemini_key, failure)
        except Exception as e:
            print(f"Gemini API call failed, using semantic fallback: {e}")

    # Built-in Schema-Aware Semantic NL-to-SQL Engine
    return semantic_nl_to_sql(clean_p)


def call_openai_llm(prompt: str, api_key: str, failure: str = "") -> str:
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": f"You are an expert MySQL generator for a Bloons TD 6 database.\n{SCHEMA_CONTEXT}\n{SQL_RULES}"},
            {"role": "user", "content": _sql_instruction(prompt, failure)}
        ],
        "temperature": 0.0
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        res = json.loads(resp.read().decode())
        return extract_sql(res["choices"][0]["message"]["content"])


# gemini-2.5-flash returns HTTP 404 for this API key.
GEMINI_MODELS = (
    "gemini-3-flash-preview",
    "gemini-3.8-flash",
    "gemini-3.5-flash",
    "gemini-flash-latest",
)
last_gemini_model = None
gemini_blocked = False


def call_openai_text(api_key: str, instruction: str, json_mode: bool = False) -> str:
    url = "https://api.openai.com/v1/chat/completions"
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "You answer from the database rows you are given. You do not invent facts."},
            {"role": "user", "content": instruction},
        ],
        "temperature": 0.2,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    with urllib.request.urlopen(req, timeout=40) as resp:
        res = json.loads(resp.read().decode())
        return res["choices"][0]["message"]["content"].strip()


def call_gemini_text(api_key: str, instruction: str, json_mode: bool = False) -> str:
    """Send one prompt to the first Gemini model that responds."""
    global last_gemini_model, gemini_blocked
    import urllib.error
    if gemini_blocked:
        raise RuntimeError("Gemini quota exceeded")
    last_error = "Gemini request failed"
    for model in GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        generation = {"temperature": 0.2 if json_mode else 0}
        if json_mode:
            generation["responseMimeType"] = "application/json"
        payload = {
            "contents": [{"parts": [{"text": instruction}]}],
            "generationConfig": generation,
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
            if exc.code == 429:
                gemini_blocked = True
                break
            if exc.code not in (400, 404, 503):
                break
        except Exception as exc:
            last_error = str(exc)
            if "timed out" not in last_error.lower() and "timeout" not in last_error.lower():
                break
    raise RuntimeError(last_error)


def extract_sql(raw: str) -> str:
    """Pull the first SELECT/WITH statement out of a model response."""
    text_value = raw.strip()
    text_value = re.sub(r"```sql", "", text_value, flags=re.IGNORECASE)
    text_value = re.sub(r"```", "", text_value)
    match = re.search(r"\b(WITH|SELECT)\b[\s\S]+", text_value, flags=re.IGNORECASE)
    statement = match.group(0).strip() if match else text_value
    return statement.split(";")[0].strip()


def sql_misses_question(prompt: str, sql: str) -> str:
    """Return a reason when the SQL is about a different subject than the question."""
    question = prompt.lower()
    statement = sql.lower()
    checks = []
    if "knowledge" in question:
        checks.append(("monkey knowledge", ("monkey_knowledge",)))
    elif re.search(r"\bheros?\b|\bheroes\b", question):
        checks.append(("heroes", ("heroes", "hero_levels", "hero_skins")))
    elif re.search(r"\bmaps?\b|\btracks?\b", question):
        checks.append(("maps", ("maps",)))
    elif re.search(r"\bupgrades?\b|\btiers?\b|\bpaths?\b", question):
        checks.append(("upgrades", ("tower_upgrades", "upgrade_paths")))
    elif re.search(r"\b(immune|immunity|resist)", question):
        checks.append(("immunities", ("bloon_immunities", "damage_types")))
    elif re.search(r"\bbloons?\b|\bmoabs?\b|\bbosses?\b|\brbe\b", question):
        checks.append(("bloons", ("bloons",)))
    elif re.search(r"\btowers?\b|\bmonkeys?\b", question):
        checks.append(("towers", ("towers", "tower_upgrades")))

    if re.search(r"\brounds?\b", question):
        checks.append(("rounds", ("game_rounds", "round_bloon_spawns", "round_number")))
    if re.search(r"\bgame modes?\b|\b(chimps|deflation|abr)\b", question):
        checks.append(("game modes", ("game_modes",)))

    for label, tokens in checks:
        if not any(token in statement for token in tokens):
            return f"The question is about {label}, but this SQL does not query those tables."

    for number in re.findall(r"\d+", question.replace(",", "")):
        if number not in statement.replace(",", ""):
            return f"The question mentions {number}, but this SQL never uses that number."
    return ""


def _sql_instruction(prompt: str, failure: str = "") -> str:
    repair = ""
    if failure:
        repair = (
            "\nThe previous attempt did not answer the question.\n"
            f"{failure}\n"
            "Write a different SELECT that answers the question the user actually asked.\n"
        )
    return (
        "Generate a MySQL SELECT for this Bloons TD 6 question.\n"
        f"{SCHEMA_CONTEXT}\n{SQL_RULES}\n"
        f"User question: {prompt}\n"
        f"{repair}"
    )


def call_gemini_llm(prompt: str, api_key: str, failure: str = "") -> str:
    sql = call_gemini_text(api_key, _sql_instruction(prompt, failure))
    return extract_sql(sql)


def semantic_nl_to_sql(p: str) -> str:
    """
    Semantic NL-to-SQL translator mapping natural language concepts
    to optimized relational SQL queries against the Bloons TD 6 database.
    """
    # 1. Towers queries
    if "most expensive" in p and "tower" in p:
        limit = "" if "top" in p or "all" in p else " LIMIT 1"
        return f"SELECT name AS tower, base_cost AS cost, attack_type, range_val FROM towers ORDER BY base_cost DESC{limit};"
    if ("cheapest" in p or "least expensive" in p) and "tower" in p:
        limit = "" if "top" in p or "all" in p else " LIMIT 1"
        return f"SELECT name AS tower, base_cost AS cost, attack_type, range_val FROM towers ORDER BY base_cost ASC{limit};"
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
        limit = "" if "top" in p or "all" in p else " LIMIT 1"
        return f"SELECT name AS bloon, speed, rbe FROM bloons ORDER BY speed DESC{limit};"
    if "highest rbe" in p or "tough" in p:
        limit = " LIMIT 10" if "top" in p or "all" in p else " LIMIT 1"
        return f"SELECT name AS bloon, speed, rbe, is_moab_class FROM bloons ORDER BY rbe DESC{limit};"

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
        if re.search(r"\b(cheapest|most expensive|least expensive)\b", p) and not re.search(r"\b(all|list|every)\b", p):
            direction = "ASC" if "cheap" in p or "least" in p else "DESC"
            return (
                "SELECT name AS hero, base_cost AS cost, leveling_speed, default_attack_type "
                f"FROM heroes ORDER BY base_cost {direction} LIMIT 1;"
            )
        return "SELECT hero_id, name, base_cost, leveling_speed, default_attack_type, description FROM heroes ORDER BY name ASC;"

    # 7. Rounds & Spawns queries
    round_match = re.search(r"round\s*(\d+)", p)
    if round_match:
        r_num = round_match.group(1)
        return f"SELECT r.round_number, b.name AS bloon_name, s.count, s.spacing_seconds, s.is_camo, s.is_regrow, s.is_fortified FROM game_rounds r JOIN round_bloon_spawns s ON r.round_id = s.round_id JOIN bloons b ON s.bloon_id = b.bloon_id WHERE r.round_number = {r_num};"

    # Default fallback: overview of towers
    return "SELECT t.tower_id, t.name, c.category_name, t.base_cost, t.attack_type, t.range_val FROM towers t JOIN categories c ON t.category_id = c.category_id ORDER BY t.base_cost DESC LIMIT 15;"


def _pretty_col(name: str) -> str:
    return name.replace("_", " ")


def _pretty_value(value: Any) -> str:
    if value is None or value == "":
        return "none"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, str) and value in ("True", "False"):
        return "yes" if value == "True" else "no"
    if isinstance(value, float):
        if value.is_integer():
            return f"{int(value):,}"
        return f"{value:g}"
    if isinstance(value, int):
        return f"{value:,}"
    return str(value)


def _is_id_column(name: str) -> bool:
    low = name.lower()
    return low == "id" or low.endswith("_id")


def _label_column(columns: List[str]) -> str:
    best = columns[0] if columns else ""
    best_score = -1
    for col in columns:
        if _is_id_column(col):
            continue
        low = col.lower()
        score = 0
        if low in ("name", "tower", "hero", "bloon", "map", "upgrade"):
            score += 6
        if low.endswith("_name") or low == "name":
            score += 4
        elif "name" in low:
            score += 2
        if score > best_score:
            best = col
            best_score = score
    return best


def _fact_columns(columns: List[str], label: str) -> List[str]:
    hints = ("cost", "rbe", "speed", "count", "tier", "level", "range", "length", "xp", "difficulty")

    def sort_key(col: str):
        low = col.lower()
        for index, hint in enumerate(hints):
            if hint in low:
                return index
        return len(hints)

    usable = [col for col in columns if col != label and not _is_id_column(col)]
    return sorted(usable, key=sort_key)


def _pretty_cell(column: str, value: Any) -> str:
    if column.lower().startswith("is_") and value in (0, 1, 0.0, 1.0, "0", "1", "True", "False", True, False):
        return "yes" if value in (1, 1.0, "1", "True", True) else "no"
    return _pretty_value(value)


def _fact_phrase(column: str, value: Any, short: bool = False) -> str:
    shown = _pretty_cell(column, value)
    low = column.lower().replace("_", " ")
    if short:
        if "cost" in low:
            return f"cost {shown}"
        return f"{low} {shown}"
    if "cost" in low:
        return f"a cost of {shown}"
    if low == "rbe" or low.endswith(" rbe"):
        return f"an RBE of {shown}"
    if "speed" in low:
        return f"a speed of {shown}"
    if low == "category" or low.endswith(" category"):
        return f"it is in the {shown} category"
    if "difficulty" in low:
        return f"{shown} difficulty"
    return f"{low} {shown}"


def _row_facts(row: Dict[str, Any], columns: List[str], short: bool = False) -> List[str]:
    facts = []
    for col in columns:
        value = row.get(col)
        if value is None or value == "":
            continue
        if len(str(value)) > 80:
            continue
        facts.append(_fact_phrase(col, value, short=short))
    return facts


def _winner_phrase(question: str) -> str:
    options = (
        ("cheap", "the cheapest"),
        ("expensive", "the most expensive"),
        ("fastest", "the fastest"),
        ("slowest", "the slowest"),
        ("longest", "the longest"),
        ("shortest", "the shortest"),
        ("highest", "the highest"),
        ("lowest", "the lowest"),
        ("toughest", "the toughest"),
    )
    for needle, phrase in options:
        if needle in question:
            return phrase
    return ""


def _join_phrases(items: List[str]) -> str:
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + f", and {items[-1]}"


def draft_answer(prompt: str, columns: List[str], rows: List[Dict[str, Any]]) -> Dict[str, str]:
    """A concrete answer built only from the returned rows, before any model rewrite."""
    if not rows or not columns:
        return {
            "headline": "Nothing in the database matches that.",
            "detail": "The query finished and returned no rows.",
        }

    label = _label_column(columns)
    facts_cols = _fact_columns(columns, label)
    question = prompt.lower()
    winner = _winner_phrase(question)
    top_n = re.search(r"\btop\s+(\d+)\b", question)
    wants_many = bool(re.search(r"\b(all|list|every|are)\b", question)) or bool(
        re.search(r"\bwhich\b.+\b(towers|heroes|bloons|maps|upgrades)\b", question)
    )
    if winner and not wants_many and not (top_n and int(top_n.group(1)) > 1):
        rows = rows[:1]
    wants_total = bool(re.search(r"\b(how many|number of|total)\b", question))
    count_col = next((col for col in columns if col.lower() in ("count", "bloon_count", "total", "cnt")), None)

    if wants_total and count_col and len(rows) > 1:
        total = 0.0
        for row in rows:
            try:
                total += float(row.get(count_col) or 0)
            except (TypeError, ValueError):
                pass
        shown = _pretty_value(int(total) if total.is_integer() else total)
        names = _join_phrases([_pretty_value(row.get(label)) for row in rows[:4]])
        return {
            "headline": f"{shown} total, across {len(rows)} groups.",
            "detail": f"The groups include {names}.",
        }

    if len(rows) == 1:
        name = _pretty_value(rows[0].get(label))
        facts = _row_facts(rows[0], facts_cols)
        if len(columns) == 1:
            return {"headline": f"The answer is {name}.", "detail": ""}
        winner = _winner_phrase(question)
        if facts and winner:
            headline = f"The answer is {name}. It is {winner}, with {facts[0]}."
        elif facts:
            headline = f"The answer is {name}, with {facts[0]}."
        else:
            headline = f"The answer is {name}."
        extra = []
        for phrase in facts[1:4]:
            sentence = phrase[0].upper() + phrase[1:]
            extra.append(sentence if sentence.endswith(".") else sentence + ".")
        return {"headline": headline, "detail": " ".join(extra)}

    snippets = []
    for row in rows[:5]:
        name = _pretty_value(row.get(label))
        facts = _row_facts(row, facts_cols[:1], short=True)
        snippets.append(f"{name} ({facts[0]})" if facts else name)
    listed = _join_phrases(snippets)
    extra = len(rows) - len(snippets)
    if extra > 0:
        headline = f"The answer is {listed}, plus {extra} more."
    else:
        headline = f"The answer is {listed}."
    return {"headline": headline, "detail": ""}


def _parse_answer_json(text: str) -> Dict[str, str]:
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?", "", cleaned, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"```$", "", cleaned).strip()
    payload = None
    try:
        payload = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                payload = json.loads(match.group(0))
            except json.JSONDecodeError:
                payload = None
    if isinstance(payload, dict):
        return {
            "headline": str(payload.get("headline") or "").strip(),
            "detail": str(payload.get("detail") or "").strip(),
        }
    parts = re.split(r"(?<=[.!?])\s+", cleaned, maxsplit=1)
    return {"headline": parts[0].strip(), "detail": parts[1].strip() if len(parts) > 1 else ""}


def _answer_is_grounded(headline: str, columns: List[str], rows: List[Dict[str, Any]]) -> bool:
    if not headline or len(headline) < 8 or len(headline) > 320:
        return False
    lowered = headline.lower()
    if any(phrase in lowered for phrase in ("the query", "retrieved", "inspected the database", "based on the", "the rows show", "according to", " matches")):
        return False
    if not rows:
        return any(word in lowered for word in ("nothing", "no ", "none", "zero", "does not", "doesn't"))

    for row in rows[:12]:
        for key, value in row.items():
            if value is None or _is_id_column(key):
                continue
            text_value = str(value).strip()
            if len(text_value) >= 3 and text_value.lower() in lowered:
                return True
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                token = str(int(value)) if float(value).is_integer() else str(value)
                if len(token) >= 2 and re.search(rf"(?<!\d){re.escape(token)}(?!\d)", headline.replace(",", "")):
                    return True
    return any(phrase in lowered for phrase in ("does not answer", "doesn't answer", "not enough", "nothing in the database"))


def _compact_rows(rows: List[Dict[str, Any]], limit: int = 30) -> List[Dict[str, Any]]:
    compact = []
    for row in rows[:limit]:
        item = {}
        for key, value in row.items():
            if _is_id_column(key):
                continue
            if isinstance(value, str) and len(value) > 160:
                value = value[:157] + "..."
            item[key] = value
        compact.append(item)
    return compact


def polish_answer(prompt: str, columns: List[str], rows: List[Dict[str, Any]], draft: Dict[str, str]) -> Dict[str, Any]:
    """Ask the configured model to rewrite the draft into a direct answer. Keep the draft if it wanders."""
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    sql_model = last_gemini_model or ""
    if not gemini_key and not openai_key:
        return {**draft, "engine": "keyword-fallback", "used_llm": False}

    preview = json.dumps(_compact_rows(rows), default=str)
    omitted = max(0, len(rows) - 30)
    instruction = (
        "The user asked a question. Reply to that question in plain English, using only these rows.\n"
        "Return JSON only, with no markdown:\n"
        '{"headline":"...","detail":"..."}\n'
        "headline: the reply to the question, one or two sentences. Name the thing they asked about "
        "and give the actual answer (names and numbers from the rows). "
        "Do not say 'matches', 'results', or 'records'. Do not describe the search.\n"
        "If they asked for one winner, name that one item and its number.\n"
        "If they asked which or what items, name those items.\n"
        "If these rows are about a different subject than the question, say that the database "
        "result does not answer the question. Do not pretend that it does.\n"
        "detail: one extra sentence of supporting names and numbers, or an empty string.\n"
        f"Question: {prompt}\n"
        f"Matching row count: {len(rows)}\n"
        f"Rows: {preview}\n"
        + (f"{omitted} additional rows were omitted from this sample.\n" if omitted else "")
        + f"Draft headline: {draft['headline']}\nDraft detail: {draft['detail']}"
    )
    try:
        if gemini_key:
            raw = call_gemini_text(gemini_key, instruction, json_mode=True)
            engine_name = last_gemini_model or sql_model or "gemini"
        else:
            raw = call_openai_text(openai_key, instruction, json_mode=True)
            engine_name = "gpt-4o-mini"
        parsed = _parse_answer_json(raw)
    except Exception as exc:
        print(f"Answer rewrite failed, using the row summary: {exc}")
        return {**draft, "engine": sql_model or "keyword-fallback", "used_llm": bool(sql_model)}

    headline = parsed["headline"]
    detail = parsed["detail"]
    if not _answer_is_grounded(headline, columns, rows):
        headline = draft["headline"]
    if not detail or any(phrase in detail.lower() for phrase in ("the query", "retrieved", "inspected the database")):
        detail = draft["detail"]
    if headline == detail:
        detail = draft["detail"] if draft["detail"] != headline else ""
    return {"headline": headline, "detail": detail, "engine": engine_name, "used_llm": True}


def _validate_readonly_sql(sql: str):
    clean_sql = extract_sql(sql).strip().strip(";").strip()
    first_token = clean_sql.split()[0].upper() if clean_sql else ""
    has_write_kw = bool(re.search(
        r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|GRANT|REVOKE)\b",
        clean_sql,
        re.IGNORECASE,
    ))
    if first_token not in ["SELECT", "WITH", "SHOW", "DESCRIBE", "EXPLAIN"] or has_write_kw:
        return "", "Only a single read-only SELECT is allowed."
    return clean_sql, ""


def _run_select(clean_sql: str):
    with engine.connect() as conn:
        res = conn.execute(text(clean_sql))
        columns = list(res.keys())
        raw_rows = res.fetchall()

    serialized_rows = []
    for raw in raw_rows:
        row_dict = {}
        for col, val in zip(columns, raw):
            if isinstance(val, bool):
                row_dict[col] = val
            elif hasattr(val, "__float__"):
                row_dict[col] = float(val)
            else:
                row_dict[col] = str(val) if val is not None else None
        serialized_rows.append(row_dict)
    return columns, serialized_rows


def _blocked_query(prompt: str, sql: str) -> Dict[str, Any]:
    return {
        "prompt": prompt,
        "sql": sql,
        "success": False,
        "error": "Security Restriction: Only read-only queries (SELECT) are permitted via Natural Language LLM interface.",
        "columns": [],
        "rows": [],
        "headline": "That question was blocked.",
        "detail": "Only read-only SELECT questions can run here.",
        "explanation": "Query execution blocked for database safety.",
        "answer": "That question was blocked.",
    }


def execute_nl_query(prompt: str) -> Dict[str, Any]:
    """
    Executes a natural language query:
    1. Generates SQL aimed at the question that was asked
    2. Retries once if that SQL errors, misses the subject, or returns nothing
    3. Writes the answer from the rows that belong to the question
    """
    global gemini_blocked
    gemini_blocked = False
    failure = ""
    last_error = ""
    best = None

    for attempt in range(2):
        sql = generate_sql_from_prompt(prompt, failure)
        clean_sql, blocked = _validate_readonly_sql(sql)
        if blocked:
            failure = f"{blocked}\nPrevious output:\n{sql[:800]}"
            last_error = blocked
            if attempt == 1 and best is None:
                return _blocked_query(prompt, sql)
            continue

        try:
            columns, rows = _run_select(clean_sql)
        except Exception as exc:
            last_error = str(exc)
            failure = f"MySQL error: {exc}\nPrevious SQL: {clean_sql}"
            continue

        miss = sql_misses_question(prompt, clean_sql) if rows else "The query returned zero rows, so it did not answer the question."
        candidate = (clean_sql, columns, rows, miss)
        if best is None:
            best = candidate
        elif rows and not miss:
            best = candidate
        elif rows and not best[2]:
            best = candidate
        if rows and not miss:
            break
        failure = f"{miss}\nPrevious SQL: {clean_sql}"

    if best is None:
        return {
            "prompt": prompt,
            "sql": "",
            "success": False,
            "error": last_error,
            "columns": [],
            "rows": [],
            "headline": "The database could not answer that.",
            "detail": last_error,
            "explanation": f"Database execution error: {last_error}",
            "answer": "The database could not answer that.",
        }

    clean_sql, columns, serialized_rows, miss = best
    if miss:
        headline = "I couldn't answer that question from the database."
        detail = miss
        engine_name = last_gemini_model or "keyword-fallback"
        used_llm = bool(last_gemini_model)
    else:
        written = polish_answer(prompt, columns, serialized_rows, draft_answer(prompt, columns, serialized_rows))
        headline = written["headline"]
        detail = written["detail"]
        engine_name = written["engine"]
        used_llm = written["used_llm"]
    print(f"NL question: {prompt}")
    print(f"NL answer: {headline}")

    return {
        "prompt": prompt,
        "sql": clean_sql + ";",
        "success": True,
        "error": None,
        "count": len(serialized_rows),
        "columns": columns,
        "rows": serialized_rows,
        "headline": headline,
        "detail": detail,
        "explanation": detail or headline,
        "answer": headline,
        "engine": engine_name,
        "used_llm": used_llm,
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
