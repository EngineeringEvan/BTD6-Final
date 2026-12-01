"""
Script to generate a 100% valid Draw.io / diagrams.net ERD file (btd6_erd.drawio)
using standard draw.io XML attributes, including exact `as="geometry"`.
"""

import xml.etree.ElementTree as ET
import os

TABLES = [
    {
        "name": "categories",
        "title": "categories",
        "pos": (80, 80),
        "fields": [
            ("+ category_id : INT", "PK, AUTO_INC"),
            ("+ category_name : VARCHAR(50)", "UNIQUE, NOT NULL"),
            ("  description : VARCHAR(255)", "NULL")
        ]
    },
    {
        "name": "damage_types",
        "title": "damage_types",
        "pos": (80, 260),
        "fields": [
            ("+ damage_type_id : INT", "PK, AUTO_INC"),
            ("+ type_name : VARCHAR(50)", "UNIQUE, NOT NULL"),
            ("  description : VARCHAR(255)", "NULL")
        ]
    },
    {
        "name": "towers",
        "title": "towers",
        "pos": (440, 80),
        "fields": [
            ("+ tower_id : INT", "PK, AUTO_INC"),
            ("+ name : VARCHAR(100)", "UNIQUE, NOT NULL"),
            ("# category_id : INT", "FK -> categories"),
            ("  base_cost : INT", "CHECK >= 0"),
            ("  attack_type : VARCHAR(50)", "NOT NULL"),
            ("  range_val : DECIMAL(6,2)", "CHECK >= 0"),
            ("  footprint : VARCHAR(50)", "NOT NULL"),
            ("  description : TEXT", "NULL")
        ]
    },
    {
        "name": "upgrade_paths",
        "title": "upgrade_paths",
        "pos": (840, 80),
        "fields": [
            ("+ path_id : INT", "PK, AUTO_INC"),
            ("+ path_number : INT", "UNIQUE, CHECK 1..3"),
            ("  path_name : VARCHAR(50)", "NOT NULL")
        ]
    },
    {
        "name": "tower_upgrades",
        "title": "tower_upgrades",
        "pos": (840, 260),
        "fields": [
            ("+ upgrade_id : INT", "PK, AUTO_INC"),
            ("# tower_id : INT", "FK -> towers"),
            ("# path_id : INT", "FK -> upgrade_paths"),
            ("  tier : INT", "CHECK 1..5"),
            ("  upgrade_name : VARCHAR(100)", "NOT NULL"),
            ("  cost_medium : INT", "INDEX, CHECK >= 0"),
            ("  description : TEXT", "NULL")
        ]
    },
    {
        "name": "tower_damage_types",
        "title": "tower_damage_types",
        "pos": (440, 360),
        "fields": [
            ("+# tower_id : INT", "PK, FK -> towers"),
            ("+# damage_type_id : INT", "PK, FK -> damage_types"),
            ("   is_innate : BOOLEAN", "DEFAULT TRUE")
        ]
    },
    {
        "name": "heroes",
        "title": "heroes",
        "pos": (80, 520),
        "fields": [
            ("+ hero_id : INT", "PK, AUTO_INC"),
            ("+ name : VARCHAR(100)", "UNIQUE, NOT NULL"),
            ("  base_cost : INT", "CHECK >= 0"),
            ("  leveling_speed : VARCHAR(50)", "NOT NULL"),
            ("  default_attack_type : VARCHAR(50)", "NOT NULL"),
            ("  description : TEXT", "NULL")
        ]
    },
    {
        "name": "hero_levels",
        "title": "hero_levels",
        "pos": (440, 520),
        "fields": [
            ("+ hero_level_id : INT", "PK, AUTO_INC"),
            ("# hero_id : INT", "FK -> heroes"),
            ("  level : INT", "CHECK 1..20"),
            ("  xp_required : INT", "CHECK >= 0"),
            ("  benefits : TEXT", "NOT NULL")
        ]
    },
    {
        "name": "hero_skins",
        "title": "hero_skins",
        "pos": (80, 780),
        "fields": [
            ("+ skin_id : INT", "PK, AUTO_INC"),
            ("# hero_id : INT", "FK -> heroes"),
            ("  skin_name : VARCHAR(100)", "NOT NULL"),
            ("  monkey_money_cost : INT", "CHECK >= 0"),
            ("  release_version : VARCHAR(50)", "NULL")
        ]
    },
    {
        "name": "bloons",
        "title": "bloons",
        "pos": (1240, 80),
        "fields": [
            ("+ bloon_id : INT", "PK, AUTO_INC"),
            ("+ name : VARCHAR(100)", "UNIQUE, NOT NULL"),
            ("  speed : DECIMAL(6,2)", "CHECK > 0"),
            ("  rbe : INT", "CHECK > 0"),
            ("  is_camo_default : BOOLEAN", "DEFAULT FALSE"),
            ("  is_moab_class : BOOLEAN", "INDEX"),
            ("  is_boss : BOOLEAN", "NOT NULL")
        ]
    },
    {
        "name": "bloon_immunities",
        "title": "bloon_immunities",
        "pos": (1240, 360),
        "fields": [
            ("+# bloon_id : INT", "PK, FK -> bloons"),
            ("+# damage_type_id : INT", "PK, FK -> damage_types"),
            ("   immunity_notes : VARCHAR(255)", "NULL")
        ]
    },
    {
        "name": "maps",
        "title": "maps",
        "pos": (840, 560),
        "fields": [
            ("+ map_id : INT", "PK, AUTO_INC"),
            ("+ name : VARCHAR(100)", "UNIQUE, NOT NULL"),
            ("  difficulty : VARCHAR(50)", "INDEX, CHECK IN (...)"),
            ("  track_length_meters : DECIMAL(6,2)", "CHECK > 0"),
            ("  number_of_entrances : INT", "CHECK >= 1"),
            ("  number_of_exits : INT", "CHECK >= 1")
        ]
    },
    {
        "name": "game_modes",
        "title": "game_modes",
        "pos": (840, 800),
        "fields": [
            ("+ mode_id : INT", "PK, AUTO_INC"),
            ("+ mode_name : VARCHAR(100)", "UNIQUE, NOT NULL"),
            ("  difficulty_category : VARCHAR(50)", "NOT NULL"),
            ("  starting_cash : INT", "CHECK >= 0"),
            ("  starting_lives : INT", "CHECK >= 1"),
            ("  end_round : INT", "CHECK >= 1")
        ]
    },
    {
        "name": "game_rounds",
        "title": "game_rounds",
        "pos": (1640, 80),
        "fields": [
            ("+ round_id : INT", "PK, AUTO_INC"),
            ("+ round_number : INT", "UNIQUE, CHECK 1..200"),
            ("  total_rbe : INT", "CHECK >= 0"),
            ("  is_freeplay : BOOLEAN", "NOT NULL")
        ]
    },
    {
        "name": "round_bloon_spawns",
        "title": "round_bloon_spawns",
        "pos": (1640, 300),
        "fields": [
            ("+ spawn_id : INT", "PK, AUTO_INC"),
            ("# round_id : INT", "FK -> game_rounds, INDEX"),
            ("# bloon_id : INT", "FK -> bloons, INDEX"),
            ("  round_set : VARCHAR(50)", "INDEX, NOT NULL"),
            ("  count : INT", "CHECK > 0"),
            ("  spacing_seconds : DECIMAL(6,2)", "CHECK >= 0"),
            ("  is_camo : BOOLEAN", "DEFAULT FALSE"),
            ("  is_regrow : BOOLEAN", "DEFAULT FALSE"),
            ("  is_fortified : BOOLEAN", "DEFAULT FALSE")
        ]
    },
    {
        "name": "monkey_knowledge",
        "title": "monkey_knowledge",
        "pos": (440, 780),
        "fields": [
            ("+ knowledge_id : INT", "PK, AUTO_INC"),
            ("# category_id : INT", "FK -> categories"),
            ("+ name : VARCHAR(100)", "UNIQUE, NOT NULL"),
            ("  tier : INT", "CHECK 1..5"),
            ("  monkey_money_cost : INT", "CHECK >= 0"),
            ("  effect_description : TEXT", "NOT NULL")
        ]
    }
]

RELATIONSHIPS = [
    ("categories", "towers", "1:N"),
    ("categories", "monkey_knowledge", "1:N"),
    ("towers", "tower_upgrades", "1:N"),
    ("upgrade_paths", "tower_upgrades", "1:N"),
    ("towers", "tower_damage_types", "1:N"),
    ("damage_types", "tower_damage_types", "1:N"),
    ("heroes", "hero_levels", "1:N"),
    ("heroes", "hero_skins", "1:N"),
    ("bloons", "bloon_immunities", "1:N"),
    ("damage_types", "bloon_immunities", "1:N"),
    ("game_rounds", "round_bloon_spawns", "1:N"),
    ("bloons", "round_bloon_spawns", "1:N")
]

def generate_drawio():
    mxfile = ET.Element("mxfile", host="app.diagrams.net", modified="2026-11-12T19:50:00.000Z", agent="draw.io", version="21.0.0", type="device")
    diagram = ET.SubElement(mxfile, "diagram", id="btd6_3nf_erd", name="BTD6 ERD (3NF)")
    model = ET.SubElement(diagram, "mxGraphModel", dx="2000", dy="1400", grid="1", gridSize="10", guides="1", tooltips="1", connect="1", arrows="1", fold="1", page="1", pageScale="1", pageWidth="2400", pageHeight="1600", math="0", shadow="0")
    root = ET.SubElement(model, "root")

    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")

    table_id_map = {}

    for t in TABLES:
        t_id = f"tbl_{t['name']}"
        table_id_map[t['name']] = t_id
        x, y = t["pos"]
        field_count = len(t["fields"])
        height = 30 + (field_count * 26)
        width = 300

        # Swimlane table container
        t_cell = ET.SubElement(
            root, "mxCell",
            id=t_id,
            value=t["title"].upper(),
            style="swimlane;fontStyle=1;align=center;verticalAlign=top;childLayout=stackLayout;horizontal=1;startSize=30;horizontalFlip=0;fillColor=#1e293b;fontColor=#f8fafc;strokeColor=#475569;rounded=1;arcSize=10;shadow=1;fontSize=13;fontFamily=Helvetica;",
            vertex="1",
            parent="1"
        )
        geom = ET.SubElement(t_cell, "mxGeometry", x=str(x), y=str(y), width=str(width), height=str(height))
        geom.set("as", "geometry")

        for idx, (col_name, col_meta) in enumerate(t["fields"]):
            c_id = f"{t_id}_c_{idx}"
            is_pk = "+" in col_name
            is_fk = "#" in col_name

            text_color = "#38bdf8" if is_pk else ("#fb7185" if is_fk else "#e2e8f0")
            bg_color = "#0f172a" if (idx % 2 == 0) else "#1e293b"
            display_val = f"<b>{col_name}</b> | <font color='#94a3b8'>{col_meta}</font>"

            c_cell = ET.SubElement(
                root, "mxCell",
                id=c_id,
                value=display_val,
                style=f"text;html=1;strokeColor=none;fillColor={bg_color};align=left;verticalAlign=middle;spacingLeft=10;spacingRight=10;overflow=hidden;rotatable=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;fontColor={text_color};fontSize=11;fontFamily=Consolas;",
                vertex="1",
                parent=t_id
            )
            c_geom = ET.SubElement(c_cell, "mxGeometry", y=str(30 + idx * 26), width=str(width), height="26")
            c_geom.set("as", "geometry")

    # Connectors
    for idx, (src, tgt, label) in enumerate(RELATIONSHIPS):
        edge_id = f"rel_{idx}"
        e_cell = ET.SubElement(
            root, "mxCell",
            id=edge_id,
            value=label,
            style="edgeStyle=entityRelationEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;strokeColor=#38bdf8;strokeWidth=2;fontSize=11;fontColor=#38bdf8;fontFamily=Helvetica;startArrow=ERone;startFill=0;endArrow=ERmany;endFill=0;",
            edge="1",
            source=table_id_map[src],
            target=table_id_map[tgt],
            parent="1"
        )
        e_geom = ET.SubElement(e_cell, "mxGeometry", relative="1")
        e_geom.set("as", "geometry")

    tree = ET.ElementTree(mxfile)
    ET.indent(tree, space="  ")
    out_path = "btd6_erd.drawio"
    tree.write(out_path, encoding="utf-8", xml_declaration=True)
    print(f"Generated 100% valid Draw.io XML at: {os.path.abspath(out_path)}")

if __name__ == "__main__":
    generate_drawio()
