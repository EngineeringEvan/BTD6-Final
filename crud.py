"""
CRUD operations, Multi-Join Query, View Query, and Stored Procedure Execution
using SQLAlchemy ORM for Bloons TD 6 Database.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import text, func, case
from models import (
    Tower, Category, UpgradePath, TowerUpgrade, TowerDamageType,
    Hero, HeroLevel, HeroSkin, Bloon, BloonImmunity, DamageType,
    GameMap, GameMode, GameRound, RoundBloonSpawn, MonkeyKnowledge
)


# =====================================================================
# 1. TOWER CRUD OPERATIONS
# =====================================================================

def create_tower(
    db: Session,
    name: str,
    category_id: int,
    base_cost: int,
    attack_type: str,
    range_val: float,
    footprint: str = "Medium",
    description: Optional[str] = None
) -> Tower:
    """Create a new tower."""
    tower = Tower(
        name=name,
        category_id=category_id,
        base_cost=base_cost,
        attack_type=attack_type,
        range_val=range_val,
        footprint=footprint,
        description=description
    )
    db.add(tower)
    db.commit()
    db.refresh(tower)
    return tower


def get_tower_by_id(db: Session, tower_id: int) -> Optional[Tower]:
    """Retrieve a single tower by primary key."""
    return db.query(Tower).filter(Tower.tower_id == tower_id).first()


def get_tower_by_name(db: Session, name: str) -> Optional[Tower]:
    """Retrieve a single tower by unique name."""
    return db.query(Tower).filter(Tower.name == name).first()


def get_all_towers(db: Session, skip: int = 0, limit: int = 100) -> List[Tower]:
    """Retrieve all towers with category information."""
    return db.query(Tower).order_by(Tower.tower_id).offset(skip).limit(limit).all()


def update_tower(
    db: Session,
    tower_id: int,
    base_cost: Optional[int] = None,
    range_val: Optional[float] = None,
    description: Optional[str] = None
) -> Optional[Tower]:
    """Update tower cost, range, or description (UPDATE query demo)."""
    tower = get_tower_by_id(db, tower_id)
    if not tower:
        return None
    if base_cost is not None:
        tower.base_cost = base_cost
    if range_val is not None:
        tower.range_val = range_val
    if description is not None:
        tower.description = description
    db.commit()
    db.refresh(tower)
    return tower


def delete_tower(db: Session, tower_id: int) -> bool:
    """Delete a tower by ID (cascades to upgrades and damage types)."""
    tower = get_tower_by_id(db, tower_id)
    if not tower:
        return False
    db.delete(tower)
    db.commit()
    return True


# =====================================================================
# 2. HERO CRUD OPERATIONS
# =====================================================================

def create_hero(
    db: Session,
    name: str,
    base_cost: int,
    leveling_speed: str,
    default_attack_type: str,
    description: Optional[str] = None
) -> Hero:
    """Create a new hero."""
    hero = Hero(
        name=name,
        base_cost=base_cost,
        leveling_speed=leveling_speed,
        default_attack_type=default_attack_type,
        description=description
    )
    db.add(hero)
    db.commit()
    db.refresh(hero)
    return hero


def get_hero_by_id(db: Session, hero_id: int) -> Optional[Hero]:
    return db.query(Hero).filter(Hero.hero_id == hero_id).first()


def get_all_heroes(db: Session) -> List[Hero]:
    return db.query(Hero).order_by(Hero.hero_id).all()


def update_hero(
    db: Session,
    hero_id: int,
    base_cost: Optional[int] = None,
    leveling_speed: Optional[str] = None,
    description: Optional[str] = None
) -> Optional[Hero]:
    hero = get_hero_by_id(db, hero_id)
    if not hero:
        return None
    if base_cost is not None:
        hero.base_cost = base_cost
    if leveling_speed is not None:
        hero.leveling_speed = leveling_speed
    if description is not None:
        hero.description = description
    db.commit()
    db.refresh(hero)
    return hero


def delete_hero(db: Session, hero_id: int) -> bool:
    hero = get_hero_by_id(db, hero_id)
    if not hero:
        return False
    db.delete(hero)
    db.commit()
    return True


# =====================================================================
# 3. BLOON CRUD OPERATIONS
# =====================================================================

def create_bloon(
    db: Session,
    name: str,
    speed: float,
    rbe: int,
    is_camo_default: bool = False,
    is_moab_class: bool = False,
    is_boss: bool = False
) -> Bloon:
    bloon = Bloon(
        name=name,
        speed=speed,
        rbe=rbe,
        is_camo_default=is_camo_default,
        is_moab_class=is_moab_class,
        is_boss=is_boss
    )
    db.add(bloon)
    db.commit()
    db.refresh(bloon)
    return bloon


def get_all_bloons(db: Session) -> List[Bloon]:
    return db.query(Bloon).order_by(Bloon.rbe).all()


def get_bloon_by_id(db: Session, bloon_id: int) -> Optional[Bloon]:
    return db.query(Bloon).filter(Bloon.bloon_id == bloon_id).first()


def update_bloon(
    db: Session,
    bloon_id: int,
    speed: Optional[float] = None,
    rbe: Optional[int] = None
) -> Optional[Bloon]:
    bloon = get_bloon_by_id(db, bloon_id)
    if not bloon:
        return None
    if speed is not None:
        bloon.speed = speed
    if rbe is not None:
        bloon.rbe = rbe
    db.commit()
    db.refresh(bloon)
    return bloon


def delete_bloon(db: Session, bloon_id: int) -> bool:
    bloon = get_bloon_by_id(db, bloon_id)
    if not bloon:
        return False
    db.delete(bloon)
    db.commit()
    return True


# =====================================================================
# 4. MAP CRUD OPERATIONS
# =====================================================================

def create_map(
    db: Session,
    name: str,
    difficulty: str,
    track_length_meters: float = 100.0,
    number_of_entrances: int = 1,
    number_of_exits: int = 1
) -> GameMap:
    game_map = GameMap(
        name=name,
        difficulty=difficulty,
        track_length_meters=track_length_meters,
        number_of_entrances=number_of_entrances,
        number_of_exits=number_of_exits
    )
    db.add(game_map)
    db.commit()
    db.refresh(game_map)
    return game_map


def get_all_maps(db: Session) -> List[GameMap]:
    difficulty_rank = case(
        (GameMap.difficulty == "Beginner", 1),
        (GameMap.difficulty == "Intermediate", 2),
        (GameMap.difficulty == "Advanced", 3),
        (GameMap.difficulty == "Expert", 4),
        else_=5,
    )
    return db.query(GameMap).order_by(difficulty_rank, GameMap.name).all()


def get_map_by_id(db: Session, map_id: int) -> Optional[GameMap]:
    return db.query(GameMap).filter(GameMap.map_id == map_id).first()


def update_map(
    db: Session,
    map_id: int,
    difficulty: Optional[str] = None,
    track_length_meters: Optional[float] = None
) -> Optional[GameMap]:
    m = get_map_by_id(db, map_id)
    if not m:
        return None
    if difficulty:
        m.difficulty = difficulty
    if track_length_meters:
        m.track_length_meters = track_length_meters
    db.commit()
    db.refresh(m)
    return m


def delete_map(db: Session, map_id: int) -> bool:
    m = get_map_by_id(db, map_id)
    if not m:
        return False
    db.delete(m)
    db.commit()
    return True


# =====================================================================
# 5. MULTIPLE JOINS QUERY (Requirement 6b)
# =====================================================================

def query_multi_join_round_danger(
    db: Session,
    min_rbe: int = 1000,
    round_set: str = "DefaultRoundSet"
) -> List[Dict[str, Any]]:
    """
    Complex Query with Multiple Joins:
    Joins 5 tables:
      - game_rounds (r)
      - round_bloon_spawns (s)
      - bloons (b)
      - bloon_immunities (bi)
      - damage_types (dt)
    Aggregates RBE, total bloons, max speed, and immune damage types per round
    for a specific round_set (or 'All' combined) without duplicate counting
    from multi-immunity bloons.
    """
    filter_by_set = bool(round_set and round_set != "All")
    set_clause = "WHERE s.round_set = :round_set" if filter_by_set else ""

    sql = text(f"""
        SELECT 
            r.round_number,
            agg.total_rbe,
            r.is_freeplay,
            agg.total_spawn_groups,
            agg.total_bloons_spawned,
            agg.max_bloon_speed,
            agg.total_camo_bloons,
            agg.total_fortified_bloons,
            COALESCE(imm.resisted_damage_types, 'None') AS resisted_damage_types
        FROM game_rounds r
        JOIN (
            SELECT 
                s.round_id,
                SUM(s.count * b.rbe) AS total_rbe,
                COUNT(DISTINCT s.spawn_id) AS total_spawn_groups,
                SUM(s.count) AS total_bloons_spawned,
                MAX(b.speed) AS max_bloon_speed,
                SUM(CASE WHEN s.is_camo = 1 THEN s.count ELSE 0 END) AS total_camo_bloons,
                SUM(CASE WHEN s.is_fortified = 1 THEN s.count ELSE 0 END) AS total_fortified_bloons
            FROM round_bloon_spawns s
            JOIN bloons b ON s.bloon_id = b.bloon_id
            {set_clause}
            GROUP BY s.round_id
        ) agg ON r.round_id = agg.round_id
        LEFT JOIN (
            SELECT 
                s.round_id,
                GROUP_CONCAT(DISTINCT dt.type_name ORDER BY dt.type_name SEPARATOR ', ') AS resisted_damage_types
            FROM round_bloon_spawns s
            JOIN bloons b ON s.bloon_id = b.bloon_id
            JOIN bloon_immunities bi ON b.bloon_id = bi.bloon_id
            JOIN damage_types dt ON bi.damage_type_id = dt.damage_type_id
            {set_clause}
            GROUP BY s.round_id
        ) imm ON r.round_id = imm.round_id
        WHERE agg.total_rbe >= :min_rbe
        ORDER BY r.round_number ASC;
    """)

    params: Dict[str, Any] = {"min_rbe": min_rbe}
    if filter_by_set:
        params["round_set"] = round_set

    result = db.execute(sql, params).mappings().all()
    out = []
    for row in result:
        d = dict(row)
        d["total_rbe"] = int(d["total_rbe"]) if d["total_rbe"] is not None else 0
        out.append(d)
    return out


# =====================================================================
# 6. ACCESS TO A VIEW (Requirement 6c)
# =====================================================================

def query_tower_upgrades_summary_view(db: Session) -> List[Dict[str, Any]]:
    """Access the vw_tower_upgrades_summary view via ORM."""
    sql = text("""
        SELECT 
            tower_id,
            tower_name,
            category_name,
            base_cost,
            range_val,
            total_upgrades_available,
            ROUND(avg_upgrade_cost, 2) AS avg_upgrade_cost,
            max_single_upgrade_cost
        FROM vw_tower_upgrades_summary
        ORDER BY category_name, tower_name;
    """)
    result = db.execute(sql).mappings().all()
    return [dict(row) for row in result]


def query_moab_class_view(db: Session) -> List[Dict[str, Any]]:
    """Access the vw_moab_class_bloons view via ORM."""
    sql = text("""
        SELECT 
            bloon_id,
            bloon_name,
            rbe,
            speed,
            is_boss,
            active_immunities_count
        FROM vw_moab_class_bloons
        ORDER BY rbe DESC;
    """)
    result = db.execute(sql).mappings().all()
    return [dict(row) for row in result]


# =====================================================================
# 7. ACCESS TO A STORED PROCEDURE (Requirement 6d)
# =====================================================================

def call_sp_get_round_danger_report(
    db: Session,
    round_number: int,
    round_set: str = "DefaultRoundSet"
) -> List[Dict[str, Any]]:
    """
    Executes stored procedure sp_get_round_danger_report to get full bloon spawn breakdown.
    """
    with db.connection().connection.cursor() as cursor:
        cursor.execute("CALL sp_get_round_danger_report(%s, %s);", (round_number, round_set))
        columns = [col[0] for col in cursor.description]
        rows = cursor.fetchall()
        return [dict(zip(columns, row)) for row in rows]
