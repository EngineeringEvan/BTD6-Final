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


def init_views_and_procedures():
    """Initialize SQL Views and Stored Procedures directly."""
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

        conn.commit()
    print("Views initialized successfully.")


if __name__ == "__main__":
    print("Testing connection:", test_connection())
    init_views_and_procedures()
