"""
SQLAlchemy ORM Models for Bloons TD 6 Database (3NF Normalized).
Compatible with SQLAlchemy 2.0+.
"""

from sqlalchemy import (
    Column, Integer, String, Boolean, Numeric, Text, ForeignKey,
    CheckConstraint, UniqueConstraint, Index
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Category(Base):
    __tablename__ = "categories"

    category_id = Column(Integer, primary_key=True, autoincrement=True)
    category_name = Column(String(50), nullable=False, unique=True)
    description = Column(String(255), nullable=True)

    towers = relationship("Tower", back_populates="category", cascade="all, delete-orphan")
    knowledge_items = relationship("MonkeyKnowledge", back_populates="category")

    def __repr__(self):
        return f"<Category(id={self.category_id}, name='{self.category_name}')>"


class DamageType(Base):
    __tablename__ = "damage_types"

    damage_type_id = Column(Integer, primary_key=True, autoincrement=True)
    type_name = Column(String(50), nullable=False, unique=True)
    description = Column(String(255), nullable=True)

    towers = relationship("TowerDamageType", back_populates="damage_type")
    bloon_immunities = relationship("BloonImmunity", back_populates="damage_type")

    def __repr__(self):
        return f"<DamageType(id={self.damage_type_id}, name='{self.type_name}')>"


class Tower(Base):
    __tablename__ = "towers"

    tower_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    category_id = Column(Integer, ForeignKey("categories.category_id", ondelete="RESTRICT"), nullable=False)
    base_cost = Column(Integer, nullable=False)
    attack_type = Column(String(50), nullable=False)
    range_val = Column(Numeric(6, 2), nullable=False)
    footprint = Column(String(50), nullable=False)
    description = Column(Text, nullable=True)

    __table_args__ = (
        CheckConstraint("base_cost >= 0", name="chk_tower_base_cost"),
        CheckConstraint("range_val >= 0", name="chk_tower_range"),
        Index("idx_towers_category", "category_id"),
    )

    category = relationship("Category", back_populates="towers")
    upgrades = relationship("TowerUpgrade", back_populates="tower", cascade="all, delete-orphan")
    damage_types = relationship("TowerDamageType", back_populates="tower", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Tower(id={self.tower_id}, name='{self.name}', cost={self.base_cost})>"


class UpgradePath(Base):
    __tablename__ = "upgrade_paths"

    path_id = Column(Integer, primary_key=True, autoincrement=True)
    path_number = Column(Integer, nullable=False, unique=True)
    path_name = Column(String(50), nullable=False)

    __table_args__ = (
        CheckConstraint("path_number BETWEEN 1 AND 3", name="chk_path_number"),
    )

    upgrades = relationship("TowerUpgrade", back_populates="path")

    def __repr__(self):
        return f"<UpgradePath(id={self.path_id}, num={self.path_number}, name='{self.path_name}')>"


class TowerUpgrade(Base):
    __tablename__ = "tower_upgrades"

    upgrade_id = Column(Integer, primary_key=True, autoincrement=True)
    tower_id = Column(Integer, ForeignKey("towers.tower_id", ondelete="CASCADE"), nullable=False)
    path_id = Column(Integer, ForeignKey("upgrade_paths.path_id", ondelete="RESTRICT"), nullable=False)
    tier = Column(Integer, nullable=False)
    upgrade_name = Column(String(100), nullable=False)
    cost_medium = Column(Integer, nullable=False)
    description = Column(Text, nullable=True)

    __table_args__ = (
        CheckConstraint("tier BETWEEN 1 AND 5", name="chk_upgrade_tier"),
        CheckConstraint("cost_medium >= 0", name="chk_upgrade_cost"),
        UniqueConstraint("tower_id", "path_id", "tier", name="uq_tower_path_tier"),
        Index("idx_upgrades_cost", "cost_medium"),
    )

    tower = relationship("Tower", back_populates="upgrades")
    path = relationship("UpgradePath", back_populates="upgrades")

    def __repr__(self):
        return f"<TowerUpgrade(id={self.upgrade_id}, name='{self.upgrade_name}', tier={self.tier}, cost={self.cost_medium})>"


class TowerDamageType(Base):
    __tablename__ = "tower_damage_types"

    tower_id = Column(Integer, ForeignKey("towers.tower_id", ondelete="CASCADE"), primary_key=True)
    damage_type_id = Column(Integer, ForeignKey("damage_types.damage_type_id", ondelete="CASCADE"), primary_key=True)
    is_innate = Column(Boolean, nullable=False, default=True)

    tower = relationship("Tower", back_populates="damage_types")
    damage_type = relationship("DamageType", back_populates="towers")


class Hero(Base):
    __tablename__ = "heroes"

    hero_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    base_cost = Column(Integer, nullable=False)
    leveling_speed = Column(String(50), nullable=False)
    default_attack_type = Column(String(50), nullable=False)
    description = Column(Text, nullable=True)

    __table_args__ = (
        CheckConstraint("base_cost >= 0", name="chk_hero_base_cost"),
    )

    levels = relationship("HeroLevel", back_populates="hero", cascade="all, delete-orphan")
    skins = relationship("HeroSkin", back_populates="hero", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Hero(id={self.hero_id}, name='{self.name}', cost={self.base_cost})>"


class HeroLevel(Base):
    __tablename__ = "hero_levels"

    hero_level_id = Column(Integer, primary_key=True, autoincrement=True)
    hero_id = Column(Integer, ForeignKey("heroes.hero_id", ondelete="CASCADE"), nullable=False)
    level = Column(Integer, nullable=False)
    xp_required = Column(Integer, nullable=False)
    benefits = Column(Text, nullable=False)

    __table_args__ = (
        CheckConstraint("level BETWEEN 1 AND 20", name="chk_hero_level"),
        CheckConstraint("xp_required >= 0", name="chk_hero_xp"),
        UniqueConstraint("hero_id", "level", name="uq_hero_level"),
    )

    hero = relationship("Hero", back_populates="levels")


class HeroSkin(Base):
    __tablename__ = "hero_skins"

    skin_id = Column(Integer, primary_key=True, autoincrement=True)
    hero_id = Column(Integer, ForeignKey("heroes.hero_id", ondelete="CASCADE"), nullable=False)
    skin_name = Column(String(100), nullable=False)
    monkey_money_cost = Column(Integer, nullable=False, default=0)
    release_version = Column(String(50), nullable=True)

    __table_args__ = (
        CheckConstraint("monkey_money_cost >= 0", name="chk_skin_cost"),
        UniqueConstraint("hero_id", "skin_name", name="uq_hero_skin"),
    )

    hero = relationship("Hero", back_populates="skins")


class Bloon(Base):
    __tablename__ = "bloons"

    bloon_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    speed = Column(Numeric(6, 2), nullable=False)
    rbe = Column(Integer, nullable=False)
    is_camo_default = Column(Boolean, nullable=False, default=False)
    is_moab_class = Column(Boolean, nullable=False, default=False)
    is_boss = Column(Boolean, nullable=False, default=False)

    __table_args__ = (
        CheckConstraint("speed > 0", name="chk_bloon_speed"),
        CheckConstraint("rbe > 0", name="chk_bloon_rbe"),
        Index("idx_bloons_moab", "is_moab_class"),
    )

    immunities = relationship("BloonImmunity", back_populates="bloon", cascade="all, delete-orphan")
    spawns = relationship("RoundBloonSpawn", back_populates="bloon", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Bloon(id={self.bloon_id}, name='{self.name}', rbe={self.rbe})>"


class BloonImmunity(Base):
    __tablename__ = "bloon_immunities"

    bloon_id = Column(Integer, ForeignKey("bloons.bloon_id", ondelete="CASCADE"), primary_key=True)
    damage_type_id = Column(Integer, ForeignKey("damage_types.damage_type_id", ondelete="CASCADE"), primary_key=True)
    immunity_notes = Column(String(255), nullable=True)

    bloon = relationship("Bloon", back_populates="immunities")
    damage_type = relationship("DamageType", back_populates="bloon_immunities")


class GameMap(Base):
    __tablename__ = "maps"

    map_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    difficulty = Column(String(50), nullable=False)
    track_length_meters = Column(Numeric(6, 2), nullable=False, default=100.0)
    number_of_entrances = Column(Integer, nullable=False, default=1)
    number_of_exits = Column(Integer, nullable=False, default=1)

    __table_args__ = (
        CheckConstraint("difficulty IN ('Beginner', 'Intermediate', 'Advanced', 'Expert')", name="chk_map_difficulty"),
        CheckConstraint("track_length_meters > 0", name="chk_map_length"),
        CheckConstraint("number_of_entrances >= 1", name="chk_map_entrances"),
        CheckConstraint("number_of_exits >= 1", name="chk_map_exits"),
        Index("idx_maps_diff", "difficulty"),
    )

    def __repr__(self):
        return f"<Map(id={self.map_id}, name='{self.name}', difficulty='{self.difficulty}')>"


class GameMode(Base):
    __tablename__ = "game_modes"

    mode_id = Column(Integer, primary_key=True, autoincrement=True)
    mode_name = Column(String(100), nullable=False, unique=True)
    difficulty_category = Column(String(50), nullable=False)
    starting_cash = Column(Integer, nullable=False, default=650)
    starting_lives = Column(Integer, nullable=False, default=100)
    end_round = Column(Integer, nullable=False, default=80)

    __table_args__ = (
        CheckConstraint("starting_cash >= 0", name="chk_mode_cash"),
        CheckConstraint("starting_lives >= 1", name="chk_mode_lives"),
        CheckConstraint("end_round >= 1", name="chk_mode_end_round"),
    )


class GameRound(Base):
    __tablename__ = "game_rounds"

    round_id = Column(Integer, primary_key=True, autoincrement=True)
    round_number = Column(Integer, nullable=False, unique=True)
    total_rbe = Column(Integer, nullable=False, default=0)
    is_freeplay = Column(Boolean, nullable=False, default=False)

    __table_args__ = (
        CheckConstraint("round_number BETWEEN 1 AND 200", name="chk_round_num"),
        CheckConstraint("total_rbe >= 0", name="chk_round_rbe"),
    )

    spawns = relationship("RoundBloonSpawn", back_populates="round", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<GameRound(round={self.round_number}, total_rbe={self.total_rbe})>"


class RoundBloonSpawn(Base):
    __tablename__ = "round_bloon_spawns"

    spawn_id = Column(Integer, primary_key=True, autoincrement=True)
    round_id = Column(Integer, ForeignKey("game_rounds.round_id", ondelete="CASCADE"), nullable=False)
    bloon_id = Column(Integer, ForeignKey("bloons.bloon_id", ondelete="CASCADE"), nullable=False)
    round_set = Column(String(50), nullable=False, default="DefaultRoundSet")
    count = Column(Integer, nullable=False)
    spacing_seconds = Column(Numeric(6, 2), nullable=False, default=0.10)
    is_camo = Column(Boolean, nullable=False, default=False)
    is_regrow = Column(Boolean, nullable=False, default=False)
    is_fortified = Column(Boolean, nullable=False, default=False)

    __table_args__ = (
        CheckConstraint("count > 0", name="chk_spawn_count"),
        CheckConstraint("spacing_seconds >= 0", name="chk_spawn_spacing"),
        Index("idx_spawns_round", "round_id"),
        Index("idx_spawns_bloon", "bloon_id"),
        Index("idx_spawns_round_set", "round_set"),
    )

    round = relationship("GameRound", back_populates="spawns")
    bloon = relationship("Bloon", back_populates="spawns")


class MonkeyKnowledge(Base):
    __tablename__ = "monkey_knowledge"

    knowledge_id = Column(Integer, primary_key=True, autoincrement=True)
    category_id = Column(Integer, ForeignKey("categories.category_id", ondelete="RESTRICT"), nullable=False)
    name = Column(String(100), nullable=False, unique=True)
    tier = Column(Integer, nullable=False, default=1)
    monkey_money_cost = Column(Integer, nullable=False, default=0)
    effect_description = Column(Text, nullable=False)

    __table_args__ = (
        CheckConstraint("tier BETWEEN 1 AND 5", name="chk_mk_tier"),
        CheckConstraint("monkey_money_cost >= 0", name="chk_mk_cost"),
    )

    category = relationship("Category", back_populates="knowledge_items")
