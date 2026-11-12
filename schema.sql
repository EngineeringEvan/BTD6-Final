-- ===================================================================
-- Bloons TD 6 (BTD6) Relational Database Schema (3NF Normalized)
-- Database Systems CMSC 4323 - Final Project
-- Target RDBMS: MySQL 8.0+ / MySQL 26+
-- ===================================================================

CREATE DATABASE IF NOT EXISTS `bloons_td6_db`
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `bloons_td6_db`;

-- Drop existing views and procedures if any
DROP VIEW IF EXISTS `vw_moab_class_bloons`;
DROP VIEW IF EXISTS `vw_tower_upgrades_summary`;
DROP PROCEDURE IF EXISTS `sp_calculate_tower_cost`;
DROP PROCEDURE IF EXISTS `sp_get_round_danger_report`;

-- Drop child tables first
DROP TABLE IF EXISTS `round_bloon_spawns`;
DROP TABLE IF EXISTS `game_rounds`;
DROP TABLE IF EXISTS `bloon_immunities`;
DROP TABLE IF EXISTS `tower_damage_types`;
DROP TABLE IF EXISTS `tower_upgrades`;
DROP TABLE IF EXISTS `hero_skins`;
DROP TABLE IF EXISTS `hero_levels`;
DROP TABLE IF EXISTS `monkey_knowledge`;
DROP TABLE IF EXISTS `maps`;
DROP TABLE IF EXISTS `game_modes`;
DROP TABLE IF EXISTS `bloons`;
DROP TABLE IF EXISTS `heroes`;
DROP TABLE IF EXISTS `upgrade_paths`;
DROP TABLE IF EXISTS `towers`;
DROP TABLE IF EXISTS `damage_types`;
DROP TABLE IF EXISTS `categories`;

-- -------------------------------------------------------------------
-- 1. categories
-- -------------------------------------------------------------------
CREATE TABLE `categories` (
    `category_id` INT AUTO_INCREMENT PRIMARY KEY,
    `category_name` VARCHAR(50) NOT NULL UNIQUE,
    `description` VARCHAR(255) NULL
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 2. damage_types
-- -------------------------------------------------------------------
CREATE TABLE `damage_types` (
    `damage_type_id` INT AUTO_INCREMENT PRIMARY KEY,
    `type_name` VARCHAR(50) NOT NULL UNIQUE,
    `description` VARCHAR(255) NULL
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 3. towers
-- -------------------------------------------------------------------
CREATE TABLE `towers` (
    `tower_id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL UNIQUE,
    `category_id` INT NOT NULL,
    `base_cost` INT NOT NULL,
    `attack_type` VARCHAR(50) NOT NULL,
    `range_val` DECIMAL(6,2) NOT NULL,
    `footprint` VARCHAR(50) NOT NULL,
    `description` TEXT NULL,
    CONSTRAINT `chk_tower_base_cost` CHECK (`base_cost` >= 0),
    CONSTRAINT `chk_tower_range` CHECK (`range_val` >= 0),
    CONSTRAINT `fk_towers_category` FOREIGN KEY (`category_id`)
        REFERENCES `categories` (`category_id`) ON DELETE RESTRICT,
    INDEX `idx_towers_category` (`category_id`)
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 4. upgrade_paths
-- -------------------------------------------------------------------
CREATE TABLE `upgrade_paths` (
    `path_id` INT AUTO_INCREMENT PRIMARY KEY,
    `path_number` INT NOT NULL UNIQUE,
    `path_name` VARCHAR(50) NOT NULL,
    CONSTRAINT `chk_path_number` CHECK (`path_number` BETWEEN 1 AND 3)
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 5. tower_upgrades
-- -------------------------------------------------------------------
CREATE TABLE `tower_upgrades` (
    `upgrade_id` INT AUTO_INCREMENT PRIMARY KEY,
    `tower_id` INT NOT NULL,
    `path_id` INT NOT NULL,
    `tier` INT NOT NULL,
    `upgrade_name` VARCHAR(100) NOT NULL,
    `cost_medium` INT NOT NULL,
    `description` TEXT NULL,
    CONSTRAINT `chk_upgrade_tier` CHECK (`tier` BETWEEN 1 AND 5),
    CONSTRAINT `chk_upgrade_cost` CHECK (`cost_medium` >= 0),
    CONSTRAINT `fk_upgrades_tower` FOREIGN KEY (`tower_id`)
        REFERENCES `towers` (`tower_id`) ON DELETE CASCADE,
    CONSTRAINT `fk_upgrades_path` FOREIGN KEY (`path_id`)
        REFERENCES `upgrade_paths` (`path_id`) ON DELETE RESTRICT,
    CONSTRAINT `uq_tower_path_tier` UNIQUE (`tower_id`, `path_id`, `tier`),
    INDEX `idx_upgrades_cost` (`cost_medium`)
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 6. tower_damage_types (Composite PK Junction)
-- -------------------------------------------------------------------
CREATE TABLE `tower_damage_types` (
    `tower_id` INT NOT NULL,
    `damage_type_id` INT NOT NULL,
    `is_innate` BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (`tower_id`, `damage_type_id`),
    CONSTRAINT `fk_tdt_tower` FOREIGN KEY (`tower_id`)
        REFERENCES `towers` (`tower_id`) ON DELETE CASCADE,
    CONSTRAINT `fk_tdt_damage_type` FOREIGN KEY (`damage_type_id`)
        REFERENCES `damage_types` (`damage_type_id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 7. heroes
-- -------------------------------------------------------------------
CREATE TABLE `heroes` (
    `hero_id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL UNIQUE,
    `base_cost` INT NOT NULL,
    `leveling_speed` VARCHAR(50) NOT NULL,
    `default_attack_type` VARCHAR(50) NOT NULL,
    `description` TEXT NULL,
    CONSTRAINT `chk_hero_base_cost` CHECK (`base_cost` >= 0)
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 8. hero_levels
-- -------------------------------------------------------------------
CREATE TABLE `hero_levels` (
    `hero_level_id` INT AUTO_INCREMENT PRIMARY KEY,
    `hero_id` INT NOT NULL,
    `level` INT NOT NULL,
    `xp_required` INT NOT NULL,
    `benefits` TEXT NOT NULL,
    CONSTRAINT `chk_hero_level` CHECK (`level` BETWEEN 1 AND 20),
    CONSTRAINT `chk_hero_xp` CHECK (`xp_required` >= 0),
    CONSTRAINT `fk_levels_hero` FOREIGN KEY (`hero_id`)
        REFERENCES `heroes` (`hero_id`) ON DELETE CASCADE,
    CONSTRAINT `uq_hero_level` UNIQUE (`hero_id`, `level`)
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 9. hero_skins
-- -------------------------------------------------------------------
CREATE TABLE `hero_skins` (
    `skin_id` INT AUTO_INCREMENT PRIMARY KEY,
    `hero_id` INT NOT NULL,
    `skin_name` VARCHAR(100) NOT NULL,
    `monkey_money_cost` INT NOT NULL DEFAULT 0,
    `release_version` VARCHAR(50) NULL,
    CONSTRAINT `chk_skin_cost` CHECK (`monkey_money_cost` >= 0),
    CONSTRAINT `fk_skins_hero` FOREIGN KEY (`hero_id`)
        REFERENCES `heroes` (`hero_id`) ON DELETE CASCADE,
    CONSTRAINT `uq_hero_skin` UNIQUE (`hero_id`, `skin_name`)
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 10. bloons
-- -------------------------------------------------------------------
CREATE TABLE `bloons` (
    `bloon_id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL UNIQUE,
    `speed` DECIMAL(6,2) NOT NULL,
    `rbe` INT NOT NULL,
    `is_camo_default` BOOLEAN NOT NULL DEFAULT FALSE,
    `is_moab_class` BOOLEAN NOT NULL DEFAULT FALSE,
    `is_boss` BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT `chk_bloon_speed` CHECK (`speed` > 0),
    CONSTRAINT `chk_bloon_rbe` CHECK (`rbe` > 0),
    INDEX `idx_bloons_moab` (`is_moab_class`)
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 11. bloon_immunities (Composite PK Junction)
-- -------------------------------------------------------------------
CREATE TABLE `bloon_immunities` (
    `bloon_id` INT NOT NULL,
    `damage_type_id` INT NOT NULL,
    `immunity_notes` VARCHAR(255) NULL,
    PRIMARY KEY (`bloon_id`, `damage_type_id`),
    CONSTRAINT `fk_bi_bloon` FOREIGN KEY (`bloon_id`)
        REFERENCES `bloons` (`bloon_id`) ON DELETE CASCADE,
    CONSTRAINT `fk_bi_damage_type` FOREIGN KEY (`damage_type_id`)
        REFERENCES `damage_types` (`damage_type_id`) ON DELETE CASCADE
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 12. maps
-- -------------------------------------------------------------------
CREATE TABLE `maps` (
    `map_id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL UNIQUE,
    `difficulty` VARCHAR(50) NOT NULL,
    `track_length_meters` DECIMAL(6,2) NOT NULL DEFAULT 100.0,
    `number_of_entrances` INT NOT NULL DEFAULT 1,
    `number_of_exits` INT NOT NULL DEFAULT 1,
    CONSTRAINT `chk_map_difficulty` CHECK (`difficulty` IN ('Beginner', 'Intermediate', 'Advanced', 'Expert')),
    CONSTRAINT `chk_map_length` CHECK (`track_length_meters` > 0),
    CONSTRAINT `chk_map_entrances` CHECK (`number_of_entrances` >= 1),
    CONSTRAINT `chk_map_exits` CHECK (`number_of_exits` >= 1),
    INDEX `idx_maps_diff` (`difficulty`)
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 13. game_modes
-- -------------------------------------------------------------------
CREATE TABLE `game_modes` (
    `mode_id` INT AUTO_INCREMENT PRIMARY KEY,
    `mode_name` VARCHAR(100) NOT NULL UNIQUE,
    `difficulty_category` VARCHAR(50) NOT NULL,
    `starting_cash` INT NOT NULL DEFAULT 650,
    `starting_lives` INT NOT NULL DEFAULT 100,
    `end_round` INT NOT NULL DEFAULT 80,
    CONSTRAINT `chk_mode_cash` CHECK (`starting_cash` >= 0),
    CONSTRAINT `chk_mode_lives` CHECK (`starting_lives` >= 1),
    CONSTRAINT `chk_mode_end_round` CHECK (`end_round` >= 1)
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 14. game_rounds
-- -------------------------------------------------------------------
CREATE TABLE `game_rounds` (
    `round_id` INT AUTO_INCREMENT PRIMARY KEY,
    `round_number` INT NOT NULL UNIQUE,
    `total_rbe` INT NOT NULL DEFAULT 0,
    `is_freeplay` BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT `chk_round_num` CHECK (`round_number` BETWEEN 1 AND 200),
    CONSTRAINT `chk_round_rbe` CHECK (`total_rbe` >= 0)
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 15. round_bloon_spawns
-- -------------------------------------------------------------------
CREATE TABLE `round_bloon_spawns` (
    `spawn_id` INT AUTO_INCREMENT PRIMARY KEY,
    `round_id` INT NOT NULL,
    `bloon_id` INT NOT NULL,
    `count` INT NOT NULL,
    `spacing_seconds` DECIMAL(6,2) NOT NULL DEFAULT 0.10,
    `is_camo` BOOLEAN NOT NULL DEFAULT FALSE,
    `is_regrow` BOOLEAN NOT NULL DEFAULT FALSE,
    `is_fortified` BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT `chk_spawn_count` CHECK (`count` > 0),
    CONSTRAINT `chk_spawn_spacing` CHECK (`spacing_seconds` >= 0),
    CONSTRAINT `fk_spawns_round` FOREIGN KEY (`round_id`)
        REFERENCES `game_rounds` (`round_id`) ON DELETE CASCADE,
    CONSTRAINT `fk_spawns_bloon` FOREIGN KEY (`bloon_id`)
        REFERENCES `bloons` (`bloon_id`) ON DELETE CASCADE,
    INDEX `idx_spawns_round` (`round_id`),
    INDEX `idx_spawns_bloon` (`bloon_id`)
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- 16. monkey_knowledge
-- -------------------------------------------------------------------
CREATE TABLE `monkey_knowledge` (
    `knowledge_id` INT AUTO_INCREMENT PRIMARY KEY,
    `category_id` INT NOT NULL,
    `name` VARCHAR(100) NOT NULL UNIQUE,
    `tier` INT NOT NULL DEFAULT 1,
    `monkey_money_cost` INT NOT NULL DEFAULT 0,
    `effect_description` TEXT NOT NULL,
    CONSTRAINT `chk_mk_tier` CHECK (`tier` BETWEEN 1 AND 5),
    CONSTRAINT `chk_mk_cost` CHECK (`monkey_money_cost` >= 0),
    CONSTRAINT `fk_mk_category` FOREIGN KEY (`category_id`)
        REFERENCES `categories` (`category_id`) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- -------------------------------------------------------------------
-- VIEWS
-- -------------------------------------------------------------------

-- VIEW 1: Aggregated summary of towers with category, total upgrades, max tier 5 cost
CREATE OR REPLACE VIEW `vw_tower_upgrades_summary` AS
SELECT 
    t.`tower_id`,
    t.`name` AS `tower_name`,
    c.`category_name`,
    t.`base_cost`,
    t.`range_val`,
    COUNT(u.`upgrade_id`) AS `total_upgrades_available`,
    COALESCE(AVG(u.`cost_medium`), 0) AS `avg_upgrade_cost`,
    COALESCE(MAX(u.`cost_medium`), 0) AS `max_single_upgrade_cost`
FROM `towers` t
JOIN `categories` c ON t.`category_id` = c.`category_id`
LEFT JOIN `tower_upgrades` u ON t.`tower_id` = u.`tower_id`
GROUP BY t.`tower_id`, t.`name`, c.`category_name`, t.`base_cost`, t.`range_val`;

-- VIEW 2: MOAB-Class Bloon analysis with danger metrics
CREATE OR REPLACE VIEW `vw_moab_class_bloons` AS
SELECT 
    b.`bloon_id`,
    b.`name` AS `bloon_name`,
    b.`rbe`,
    b.`speed`,
    b.`is_boss`,
    COUNT(bi.`damage_type_id`) AS `active_immunities_count`
FROM `bloons` b
LEFT JOIN `bloon_immunities` bi ON b.`bloon_id` = bi.`bloon_id`
WHERE b.`is_moab_class` = TRUE
GROUP BY b.`bloon_id`, b.`name`, b.`rbe`, b.`speed`, b.`is_boss`
ORDER BY b.`rbe` DESC;

-- -------------------------------------------------------------------
-- STORED PROCEDURES
-- -------------------------------------------------------------------

DELIMITER $$

-- Procedure 1: Calculate total cost to buy a tower and max out a specific path
CREATE PROCEDURE `sp_calculate_tower_cost`(
    IN in_tower_name VARCHAR(100),
    OUT out_base_cost INT,
    OUT out_all_upgrades_total INT,
    OUT out_grand_total INT
)
BEGIN
    DECLARE v_tower_id INT;

    SELECT `tower_id`, `base_cost`
      INTO v_tower_id, out_base_cost
      FROM `towers`
     WHERE LOWER(`name`) = LOWER(in_tower_name)
     LIMIT 1;

    IF v_tower_id IS NOT NULL THEN
        SELECT COALESCE(SUM(`cost_medium`), 0)
          INTO out_all_upgrades_total
          FROM `tower_upgrades`
         WHERE `tower_id` = v_tower_id;

        SET out_grand_total = out_base_cost + out_all_upgrades_total;
    ELSE
        SET out_base_cost = 0;
        SET out_all_upgrades_total = 0;
        SET out_grand_total = 0;
    END IF;
END$$

-- Procedure 2: Get round danger report (spawns, immunities involved)
CREATE PROCEDURE `sp_get_round_danger_report`(
    IN in_round_number INT
)
BEGIN
    SELECT 
        r.`round_number`,
        r.`total_rbe`,
        s.`spawn_id`,
        b.`name` AS `bloon_name`,
        s.`count` AS `bloon_count`,
        s.`is_camo`,
        s.`is_regrow`,
        s.`is_fortified`,
        b.`is_moab_class`,
        COALESCE(GROUP_CONCAT(dt.`type_name` SEPARATOR ', '), 'None') AS `immune_to_damage_types`
    FROM `game_rounds` r
    JOIN `round_bloon_spawns` s ON r.`round_id` = s.`round_id`
    JOIN `bloons` b ON s.`bloon_id` = b.`bloon_id`
    LEFT JOIN `bloon_immunities` bi ON b.`bloon_id` = bi.`bloon_id`
    LEFT JOIN `damage_types` dt ON bi.`damage_type_id` = dt.`damage_type_id`
    WHERE r.`round_number` = in_round_number
    GROUP BY r.`round_number`, r.`total_rbe`, s.`spawn_id`, b.`name`, s.`count`, s.`is_camo`, s.`is_regrow`, s.`is_fortified`, b.`is_moab_class`
    ORDER BY s.`spawn_id`;
END$$

DELIMITER ;
