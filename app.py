"""
Flask Web Application & REST API for Bloons TD 6 Database System.
Provides:
  - Full CRUD Web GUI Front-End (Extra Credit Requirement 7a)
  - Natural Language LLM to SQL Query Assistant (Extra Credit Requirement 7b)
  - REST API Endpoints (Requirement 6e)
  - Interactive ERD & View / Stored Procedure Explorer
"""

import os
from decimal import Decimal
from flask import Flask, render_template, request, jsonify, send_file
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, OperationalError
from database import SessionFactory, init_views_and_procedures
from models import Tower, Hero, Bloon, GameMap, Category
from crud import (
    get_all_towers, create_tower, update_tower, delete_tower, get_tower_by_id,
    get_all_heroes, create_hero, update_hero, delete_hero, get_hero_by_id,
    get_all_bloons, create_bloon, update_bloon, delete_bloon, get_bloon_by_id,
    get_all_maps, create_map, update_map, delete_map, get_map_by_id,
    query_multi_join_round_danger, query_tower_upgrades_summary_view,
    query_moab_class_view, call_sp_get_round_danger_report
)
from import_data import get_total_row_count
from nl_sql import execute_nl_query

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "btd6_secret_key_super_monkey_2026")


# =====================================================================
# HTML Web Pages
# =====================================================================

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/erd")
def erd_page():
    drawio_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "btd6_erd.drawio")
    drawio_xml = ""
    if os.path.exists(drawio_path):
        with open(drawio_path, "r", encoding="utf-8") as f:
            drawio_xml = f.read()
    return render_template("erd.html", drawio_xml=drawio_xml)


@app.route("/download-drawio")
def download_drawio():
    path = os.path.abspath("btd6_erd.drawio")
    return send_file(path, as_attachment=True, download_name="btd6_erd.drawio")


@app.route("/download-sql")
def download_sql():
    path = os.path.abspath("drawio_import_sql.sql")
    return send_file(path, as_attachment=True, download_name="drawio_import_sql.sql")


# =====================================================================
# REST API: Stats
# =====================================================================

@app.route("/api/stats", methods=["GET"])
def get_stats():
    session = SessionFactory()
    try:
        total = get_total_row_count(session)
        return jsonify({"total_rows": total})
    finally:
        session.close()


ALLOWED_DB_TABLES = [
    "categories", "damage_types", "towers", "upgrade_paths",
    "tower_upgrades", "tower_damage_types", "heroes", "hero_levels",
    "hero_skins", "bloons", "bloon_immunities", "maps",
    "game_modes", "game_rounds", "round_bloon_spawns", "monkey_knowledge"
]


@app.route("/api/db/tables", methods=["GET"])
def api_db_tables():
    """Return all 16 tables and their live row counts."""
    session = SessionFactory()
    try:
        tables = []
        total_rows = 0
        for tname in ALLOWED_DB_TABLES:
            cnt = session.execute(text(f"SELECT COUNT(*) FROM `{tname}`")).scalar() or 0
            tables.append({"name": tname, "count": int(cnt)})
            total_rows += int(cnt)
        return jsonify({"total_rows": total_rows, "tables": tables})
    finally:
        session.close()


@app.route("/api/db/table/<table_name>", methods=["GET"])
def api_db_table_rows(table_name):
    """Return all columns and rows for an allowlisted table."""
    if table_name not in ALLOWED_DB_TABLES:
        return jsonify({"error": "Invalid table name"}), 404
    session = SessionFactory()
    try:
        result = session.execute(text(f"SELECT * FROM `{table_name}`"))
        columns = list(result.keys())
        rows = []
        for row in result.fetchall():
            formatted = []
            for val in row:
                if isinstance(val, Decimal):
                    formatted.append(float(val))
                else:
                    formatted.append(val)
            rows.append(formatted)
        return jsonify({
            "table_name": table_name,
            "columns": columns,
            "rows": rows,
            "total_count": len(rows)
        })
    finally:
        session.close()


# =====================================================================
# REST API: Towers (CRUD)
# =====================================================================

@app.route("/api/towers", methods=["GET"])
def api_get_towers():
    session = SessionFactory()
    try:
        towers = get_all_towers(session)
        out = []
        for t in towers:
            out.append({
                "tower_id": t.tower_id,
                "name": t.name,
                "category_id": t.category_id,
                "category_name": t.category.category_name if t.category else "Unknown",
                "base_cost": t.base_cost,
                "attack_type": t.attack_type,
                "range_val": float(t.range_val),
                "footprint": t.footprint,
                "description": t.description
            })
        return jsonify(out)
    finally:
        session.close()


@app.route("/api/towers", methods=["POST"])
def api_create_tower():
    data = request.get_json() or {}
    session = SessionFactory()
    try:
        t = create_tower(
            db=session,
            name=data.get("name", "").strip(),
            category_id=int(data.get("category_id", 1)),
            base_cost=int(data.get("base_cost", 0)),
            attack_type=data.get("attack_type", "Darts").strip(),
            range_val=float(data.get("range_val", 32.0)),
            footprint=data.get("footprint", "Small"),
            description=data.get("description")
        )
        return jsonify({"success": True, "tower_id": t.tower_id}), 201
    except (IntegrityError, OperationalError) as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e.orig)}), 400
    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        session.close()


@app.route("/api/towers/<int:tower_id>", methods=["PUT"])
def api_update_tower(tower_id):
    data = request.get_json() or {}
    session = SessionFactory()
    try:
        updated = update_tower(
            db=session,
            tower_id=tower_id,
            base_cost=int(data["base_cost"]) if "base_cost" in data else None,
            range_val=float(data["range_val"]) if "range_val" in data else None,
            description=data.get("description")
        )
        if not updated:
            return jsonify({"success": False, "error": "Tower not found"}), 404
        return jsonify({"success": True, "tower_id": updated.tower_id})
    except (IntegrityError, OperationalError) as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e.orig)}), 400
    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        session.close()


@app.route("/api/towers/<int:tower_id>", methods=["DELETE"])
def api_delete_tower(tower_id):
    session = SessionFactory()
    try:
        ok = delete_tower(session, tower_id)
        return jsonify({"success": ok})
    finally:
        session.close()


# =====================================================================
# REST API: Heroes (CRUD)
# =====================================================================

@app.route("/api/heroes", methods=["GET"])
def api_get_heroes():
    session = SessionFactory()
    try:
        heroes = get_all_heroes(session)
        out = [{
            "hero_id": h.hero_id,
            "name": h.name,
            "base_cost": h.base_cost,
            "leveling_speed": h.leveling_speed,
            "default_attack_type": h.default_attack_type,
            "description": h.description
        } for h in heroes]
        return jsonify(out)
    finally:
        session.close()


@app.route("/api/heroes", methods=["POST"])
def api_create_hero():
    data = request.get_json() or {}
    session = SessionFactory()
    try:
        h = create_hero(
            db=session,
            name=data.get("name", "").strip(),
            base_cost=int(data.get("base_cost", 0)),
            leveling_speed=data.get("leveling_speed", "1.0x").strip(),
            default_attack_type=data.get("default_attack_type", "Standard").strip(),
            description=data.get("description")
        )
        return jsonify({"success": True, "hero_id": h.hero_id}), 201
    except (IntegrityError, OperationalError) as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e.orig)}), 400
    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        session.close()


@app.route("/api/heroes/<int:hero_id>", methods=["PUT"])
def api_update_hero(hero_id):
    data = request.get_json() or {}
    session = SessionFactory()
    try:
        updated = update_hero(
            db=session,
            hero_id=hero_id,
            base_cost=int(data["base_cost"]) if "base_cost" in data else None,
            leveling_speed=data.get("leveling_speed"),
            description=data.get("description")
        )
        if not updated:
            return jsonify({"success": False, "error": "Hero not found"}), 404
        return jsonify({"success": True, "hero_id": updated.hero_id})
    except (IntegrityError, OperationalError) as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e.orig)}), 400
    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        session.close()


@app.route("/api/heroes/<int:hero_id>", methods=["DELETE"])
def api_delete_hero(hero_id):
    session = SessionFactory()
    try:
        ok = delete_hero(session, hero_id)
        return jsonify({"success": ok})
    finally:
        session.close()


# =====================================================================
# REST API: Bloons (CRUD)
# =====================================================================

@app.route("/api/bloons", methods=["GET"])
def api_get_bloons():
    session = SessionFactory()
    try:
        bloons = get_all_bloons(session)
        out = [{
            "bloon_id": b.bloon_id,
            "name": b.name,
            "speed": float(b.speed),
            "rbe": b.rbe,
            "is_camo_default": b.is_camo_default,
            "is_moab_class": b.is_moab_class,
            "is_boss": b.is_boss
        } for b in bloons]
        return jsonify(out)
    finally:
        session.close()


@app.route("/api/bloons", methods=["POST"])
def api_create_bloon():
    data = request.get_json() or {}
    session = SessionFactory()
    try:
        b = create_bloon(
            db=session,
            name=data.get("name", "").strip(),
            speed=float(data.get("speed", 1.0)),
            rbe=int(data.get("rbe", 1)),
            is_camo_default=bool(data.get("is_camo_default", False)),
            is_moab_class=bool(data.get("is_moab_class", False)),
            is_boss=bool(data.get("is_boss", False))
        )
        return jsonify({"success": True, "bloon_id": b.bloon_id}), 201
    except (IntegrityError, OperationalError) as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e.orig)}), 400
    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        session.close()


@app.route("/api/bloons/<int:bloon_id>", methods=["PUT"])
def api_update_bloon(bloon_id):
    data = request.get_json() or {}
    session = SessionFactory()
    try:
        updated = update_bloon(
            db=session,
            bloon_id=bloon_id,
            speed=float(data["speed"]) if "speed" in data else None,
            rbe=int(data["rbe"]) if "rbe" in data else None
        )
        if not updated:
            return jsonify({"success": False, "error": "Bloon not found"}), 404
        return jsonify({"success": True, "bloon_id": updated.bloon_id})
    except (IntegrityError, OperationalError) as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e.orig)}), 400
    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        session.close()


@app.route("/api/bloons/<int:bloon_id>", methods=["DELETE"])
def api_delete_bloon(bloon_id):
    session = SessionFactory()
    try:
        ok = delete_bloon(session, bloon_id)
        return jsonify({"success": ok})
    finally:
        session.close()


# =====================================================================
# REST API: Maps (CRUD)
# =====================================================================

@app.route("/api/maps", methods=["GET"])
def api_get_maps():
    session = SessionFactory()
    try:
        maps = get_all_maps(session)
        out = [{
            "map_id": m.map_id,
            "name": m.name,
            "difficulty": m.difficulty,
            "track_length_meters": float(m.track_length_meters),
            "number_of_entrances": m.number_of_entrances,
            "number_of_exits": m.number_of_exits
        } for m in maps]
        return jsonify(out)
    finally:
        session.close()


@app.route("/api/maps", methods=["POST"])
def api_create_map():
    data = request.get_json() or {}
    session = SessionFactory()
    try:
        m = create_map(
            db=session,
            name=data.get("name", "").strip(),
            difficulty=data.get("difficulty", "Beginner").strip(),
            track_length_meters=float(data.get("track_length_meters", 100.0)),
            number_of_entrances=int(data.get("number_of_entrances", 1)),
            number_of_exits=int(data.get("number_of_exits", 1))
        )
        return jsonify({"success": True, "map_id": m.map_id}), 201
    except (IntegrityError, OperationalError) as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e.orig)}), 400
    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        session.close()


@app.route("/api/maps/<int:map_id>", methods=["PUT"])
def api_update_map(map_id):
    data = request.get_json() or {}
    session = SessionFactory()
    try:
        updated = update_map(
            db=session,
            map_id=map_id,
            difficulty=data.get("difficulty"),
            track_length_meters=float(data["track_length_meters"]) if "track_length_meters" in data else None
        )
        if not updated:
            return jsonify({"success": False, "error": "Map not found"}), 404
        return jsonify({"success": True, "map_id": updated.map_id})
    except (IntegrityError, OperationalError) as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e.orig)}), 400
    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        session.close()


@app.route("/api/maps/<int:map_id>", methods=["DELETE"])
def api_delete_map(map_id):
    session = SessionFactory()
    try:
        ok = delete_map(session, map_id)
        return jsonify({"success": ok})
    finally:
        session.close()


# =====================================================================
# REST API: Multi-Join Query (Req 6b)
# =====================================================================

@app.route("/api/queries/multi-join", methods=["GET"])
def api_multi_join():
    min_rbe = int(request.args.get("min_rbe", 3000))
    round_set = request.args.get("round_set", "DefaultRoundSet")
    session = SessionFactory()
    try:
        data = query_multi_join_round_danger(session, min_rbe=min_rbe, round_set=round_set)
        # convert Decimal to float for JSON
        for r in data:
            if "max_bloon_speed" in r and r["max_bloon_speed"] is not None:
                r["max_bloon_speed"] = float(r["max_bloon_speed"])
            if "total_bloons_spawned" in r and r["total_bloons_spawned"] is not None:
                r["total_bloons_spawned"] = int(r["total_bloons_spawned"])
            if "total_camo_bloons" in r and r["total_camo_bloons"] is not None:
                r["total_camo_bloons"] = int(r["total_camo_bloons"])
            if "total_fortified_bloons" in r and r["total_fortified_bloons"] is not None:
                r["total_fortified_bloons"] = int(r["total_fortified_bloons"])
        return jsonify(data)
    finally:
        session.close()


# =====================================================================
# REST API: Views (Req 6c)
# =====================================================================

@app.route("/api/views/tower-upgrades", methods=["GET"])
def api_view_towers():
    session = SessionFactory()
    try:
        data = query_tower_upgrades_summary_view(session)
        for r in data:
            if "range_val" in r and r["range_val"] is not None:
                r["range_val"] = float(r["range_val"])
            if "avg_upgrade_cost" in r and r["avg_upgrade_cost"] is not None:
                r["avg_upgrade_cost"] = float(r["avg_upgrade_cost"])
        return jsonify(data)
    finally:
        session.close()


@app.route("/api/views/moab-class", methods=["GET"])
def api_view_moab():
    session = SessionFactory()
    try:
        data = query_moab_class_view(session)
        for r in data:
            if "speed" in r and r["speed"] is not None:
                r["speed"] = float(r["speed"])
        return jsonify(data)
    finally:
        session.close()


# =====================================================================
# REST API: Stored Procedures (Req 6d)
# =====================================================================

@app.route("/api/procedures/round-danger", methods=["POST"])
def api_sp_round_danger():
    data = request.get_json() or {}
    round_number = int(data.get("round_number", 63))
    round_set = data.get("round_set", "DefaultRoundSet")
    session = SessionFactory()
    try:
        res = call_sp_get_round_danger_report(session, round_number, round_set=round_set)
        return jsonify(res)
    finally:
        session.close()


# =====================================================================
# REST API: Natural Language LLM Query (Req 7b Extra Credit)
# =====================================================================

@app.route("/api/ai/query", methods=["POST"])
def api_ai_query():
    data = request.get_json() or {}
    prompt = data.get("prompt", "")
    if not prompt:
        return jsonify({"success": False, "error": "Prompt cannot be empty"}), 400
    res = execute_nl_query(prompt)
    return jsonify(res)


if __name__ == "__main__":
    init_views_and_procedures()
    port = int(os.getenv("PORT", 5000))
    print(f"\n==================================================================")
    print(f" Starting Bloons TD 6 Control Center on http://127.0.0.1:{port}")
    print(f" Web GUI: http://127.0.0.1:{port}/")
    print(f" Interactive ERD: http://127.0.0.1:{port}/erd")
    print(f"==================================================================\n")
    app.run(host="0.0.0.0", port=port, debug=False)
