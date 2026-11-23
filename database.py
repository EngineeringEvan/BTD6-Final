"""
Database connection, session management, and schema initialization using SQLAlchemy.
"""

import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, scoped_session
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")
DB_NAME = os.getenv("DB_NAME", "bloons_td6_db")

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"

engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_recycle=3600,
    echo=False
)

SessionFactory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
ScopedSession = scoped_session(SessionFactory)


def get_db():
    """Dependency / generator for database sessions."""
    db = ScopedSession()
    try:
        yield db
    finally:
        db.close()


def test_connection():
    """Test connectivity to MySQL."""
    with engine.connect() as conn:
        res = conn.execute(text("SELECT DATABASE(), VERSION();")).fetchone()
        return {"database": res[0], "version": res[1]}


def init_schema():
    """Create the ORM tables if they do not already exist."""
    from models import Base
    Base.metadata.create_all(bind=engine)
    print("Tables initialized successfully.")


def init_views_and_procedures():
    """Initialize tables, SQL views, and stored procedures."""
    init_schema()
    with engine.connect() as conn:
        # Create or replace views
        conn.execute(text("""
        CREATE OR REPLACE VIEW vw_tower_upgrades_summary AS
        SELECT 
            t.tower_id,
            t.name AS tower_name,
            c.category_name,
            t.base_cost,
            t.range_val,
            COUNT(u.upgrade_id) AS total_upgrades_available,
            COALESCE(AVG(u.cost_medium), 0) AS avg_upgrade_cost,
            COALESCE(MAX(u.cost_medium), 0) AS max_single_upgrade_cost
        FROM towers t
        JOIN categories c ON t.category_id = c.category_id
        LEFT JOIN tower_upgrades u ON t.tower_id = u.tower_id
        GROUP BY t.tower_id, t.name, c.category_name, t.base_cost, t.range_val;
        """))

        conn.execute(text("""
        CREATE OR REPLACE VIEW vw_moab_class_bloons AS
        SELECT 
            b.bloon_id,
            b.name AS bloon_name,
            b.rbe,
            b.speed,
            b.is_boss,
            COUNT(bi.damage_type_id) AS active_immunities_count
        FROM bloons b
        LEFT JOIN bloon_immunities bi ON b.bloon_id = bi.bloon_id
        WHERE b.is_moab_class = TRUE
        GROUP BY b.bloon_id, b.name, b.rbe, b.speed, b.is_boss
        ORDER BY b.rbe DESC;
        """))

        conn.execute(text("DROP PROCEDURE IF EXISTS sp_calculate_tower_cost"))
        conn.execute(text("""
        CREATE PROCEDURE sp_calculate_tower_cost(
            IN in_tower_name VARCHAR(100),
            OUT out_base_cost INT,
            OUT out_all_upgrades_total INT,
            OUT out_grand_total INT
        )
        BEGIN
            DECLARE v_tower_id INT;

            SELECT tower_id, base_cost
              INTO v_tower_id, out_base_cost
              FROM towers
             WHERE LOWER(name) = LOWER(in_tower_name)
             LIMIT 1;

            IF v_tower_id IS NOT NULL THEN
                SELECT COALESCE(SUM(cost_medium), 0)
                  INTO out_all_upgrades_total
                  FROM tower_upgrades
                 WHERE tower_id = v_tower_id;

                SET out_grand_total = out_base_cost + out_all_upgrades_total;
            ELSE
                SET out_base_cost = 0;
                SET out_all_upgrades_total = 0;
                SET out_grand_total = 0;
            END IF;
        END
        """))

        conn.execute(text("DROP PROCEDURE IF EXISTS sp_get_round_danger_report"))
        conn.execute(text("""
        CREATE PROCEDURE sp_get_round_danger_report(
            IN in_round_number INT
        )
        BEGIN
            SELECT
                r.round_number,
                r.total_rbe,
                s.spawn_id,
                b.name AS bloon_name,
                s.count AS bloon_count,
                s.is_camo,
                s.is_regrow,
                s.is_fortified,
                b.is_moab_class,
                COALESCE(GROUP_CONCAT(dt.type_name SEPARATOR ', '), 'None') AS immune_to_damage_types
            FROM game_rounds r
            JOIN round_bloon_spawns s ON r.round_id = s.round_id
            JOIN bloons b ON s.bloon_id = b.bloon_id
            LEFT JOIN bloon_immunities bi ON b.bloon_id = bi.bloon_id
            LEFT JOIN damage_types dt ON bi.damage_type_id = dt.damage_type_id
            WHERE r.round_number = in_round_number
            GROUP BY r.round_number, r.total_rbe, s.spawn_id, b.name, s.count,
                     s.is_camo, s.is_regrow, s.is_fortified, b.is_moab_class
            ORDER BY s.spawn_id;
        END
        """))

        conn.commit()
    print("Views and stored procedures initialized successfully.")


if __name__ == "__main__":
    print("Testing connection:", test_connection())
    init_views_and_procedures()
