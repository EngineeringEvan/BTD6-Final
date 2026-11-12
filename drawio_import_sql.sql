-- =====================================================================
-- BLOONS TD 6 (BTD6) - DRAW.IO SQL IMPORT SCRIPT (3NF NORMALIZED)
-- =====================================================================
-- INSTRUCTIONS FOR DRAW.IO (diagrams.net):
-- 1. Open https://app.diagrams.net/ (or Draw.io Desktop)
-- 2. Click: "+" (Insert) OR "Arrange" -> "Insert" -> "Advanced" -> "SQL"
-- 3. Paste the entire content of this file below into the text box
-- 4. Click "Insert" -> Draw.io will instantly generate and lay out all 16 tables
--    with Primary Keys, Foreign Keys, and Entity Relationships automatically!
-- =====================================================================

CREATE TABLE categories (
    category_id INT PRIMARY KEY AUTO_INCREMENT,
    category_name VARCHAR(50) UNIQUE NOT NULL,
    description VARCHAR(255)
);

CREATE TABLE damage_types (
    damage_type_id INT PRIMARY KEY AUTO_INCREMENT,
    type_name VARCHAR(50) UNIQUE NOT NULL,
    description VARCHAR(255)
);

CREATE TABLE towers (
    tower_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) UNIQUE NOT NULL,
    category_id INT NOT NULL,
    base_cost INT NOT NULL,
    attack_type VARCHAR(50) NOT NULL,
    range_val DECIMAL(6,2) NOT NULL,
    footprint VARCHAR(50) NOT NULL,
    description TEXT,
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

CREATE TABLE upgrade_paths (
    path_id INT PRIMARY KEY AUTO_INCREMENT,
    path_number INT UNIQUE NOT NULL,
    path_name VARCHAR(50) NOT NULL
);

CREATE TABLE tower_upgrades (
    upgrade_id INT PRIMARY KEY AUTO_INCREMENT,
    tower_id INT NOT NULL,
    path_id INT NOT NULL,
    tier INT NOT NULL,
    upgrade_name VARCHAR(100) NOT NULL,
    cost_medium INT NOT NULL,
    description TEXT,
    FOREIGN KEY (tower_id) REFERENCES towers(tower_id),
    FOREIGN KEY (path_id) REFERENCES upgrade_paths(path_id)
);

CREATE TABLE tower_damage_types (
    tower_id INT NOT NULL,
    damage_type_id INT NOT NULL,
    is_innate BOOLEAN DEFAULT TRUE,
    PRIMARY KEY (tower_id, damage_type_id),
    FOREIGN KEY (tower_id) REFERENCES towers(tower_id),
    FOREIGN KEY (damage_type_id) REFERENCES damage_types(damage_type_id)
);

CREATE TABLE heroes (
    hero_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) UNIQUE NOT NULL,
    base_cost INT NOT NULL,
    leveling_speed VARCHAR(50) NOT NULL,
    default_attack_type VARCHAR(50) NOT NULL,
    description TEXT
);

CREATE TABLE hero_levels (
    hero_level_id INT PRIMARY KEY AUTO_INCREMENT,
    hero_id INT NOT NULL,
    level INT NOT NULL,
    xp_required INT NOT NULL,
    benefits TEXT NOT NULL,
    FOREIGN KEY (hero_id) REFERENCES heroes(hero_id)
);

CREATE TABLE hero_skins (
    skin_id INT PRIMARY KEY AUTO_INCREMENT,
    hero_id INT NOT NULL,
    skin_name VARCHAR(100) NOT NULL,
    monkey_money_cost INT DEFAULT 0,
    release_version VARCHAR(50),
    FOREIGN KEY (hero_id) REFERENCES heroes(hero_id)
);

CREATE TABLE bloons (
    bloon_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) UNIQUE NOT NULL,
    speed DECIMAL(6,2) NOT NULL,
    rbe INT NOT NULL,
    is_camo_default BOOLEAN DEFAULT FALSE,
    is_moab_class BOOLEAN DEFAULT FALSE,
    is_boss BOOLEAN DEFAULT FALSE
);

CREATE TABLE bloon_immunities (
    bloon_id INT NOT NULL,
    damage_type_id INT NOT NULL,
    immunity_notes VARCHAR(255),
    PRIMARY KEY (bloon_id, damage_type_id),
    FOREIGN KEY (bloon_id) REFERENCES bloons(bloon_id),
    FOREIGN KEY (damage_type_id) REFERENCES damage_types(damage_type_id)
);

CREATE TABLE maps (
    map_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) UNIQUE NOT NULL,
    difficulty VARCHAR(50) NOT NULL,
    track_length_meters DECIMAL(6,2) DEFAULT 100.0,
    number_of_entrances INT DEFAULT 1,
    number_of_exits INT DEFAULT 1
);

CREATE TABLE game_modes (
    mode_id INT PRIMARY KEY AUTO_INCREMENT,
    mode_name VARCHAR(100) UNIQUE NOT NULL,
    difficulty_category VARCHAR(50) NOT NULL,
    starting_cash INT DEFAULT 650,
    starting_lives INT DEFAULT 100,
    end_round INT DEFAULT 80
);

CREATE TABLE game_rounds (
    round_id INT PRIMARY KEY AUTO_INCREMENT,
    round_number INT UNIQUE NOT NULL,
    total_rbe INT DEFAULT 0,
    is_freeplay BOOLEAN DEFAULT FALSE
);

CREATE TABLE round_bloon_spawns (
    spawn_id INT PRIMARY KEY AUTO_INCREMENT,
    round_id INT NOT NULL,
    bloon_id INT NOT NULL,
    count INT NOT NULL,
    spacing_seconds DECIMAL(6,2) DEFAULT 0.10,
    is_camo BOOLEAN DEFAULT FALSE,
    is_regrow BOOLEAN DEFAULT FALSE,
    is_fortified BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (round_id) REFERENCES game_rounds(round_id),
    FOREIGN KEY (bloon_id) REFERENCES bloons(bloon_id)
);

CREATE TABLE monkey_knowledge (
    knowledge_id INT PRIMARY KEY AUTO_INCREMENT,
    category_id INT NOT NULL,
    name VARCHAR(100) UNIQUE NOT NULL,
    tier INT DEFAULT 1,
    monkey_money_cost INT DEFAULT 0,
    effect_description TEXT NOT NULL,
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);
