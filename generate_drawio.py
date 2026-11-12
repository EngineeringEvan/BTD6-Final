"""
Script to generate a comprehensive, valid Draw.io / diagrams.net ERD XML file
for the 16 normalized tables of the Bloons TD 6 Database in 3rd Normal Form (3NF).
"""

import xml.etree.ElementTree as ET
import os

TABLES = [
    {
        "name": "categories",
        "pos": (60, 60),
        "fields": [
            ("category_id", "INT [PK, AUTO_INC]"),
            ("category_name", "VARCHAR(50) [UNIQUE, NOT NULL]"),
            ("description", "VARCHAR(255)")
        ]
    },
    {
        "name": "damage_types",
        "pos": (60, 260),
        "fields": [
            ("damage_type_id", "INT [PK, AUTO_INC]"),
            ("type_name", "VARCHAR(50) [UNIQUE, NOT NULL]"),
            ("description", "VARCHAR(255)")
        ]
    },
    {
        "name": "towers",
        "pos": (380, 60),
        "fields": [
            ("tower_id", "INT [PK, AUTO_INC]"),
            ("name", "VARCHAR(100) [UNIQUE, NOT NULL]"),
            ("category_id", "INT [FK -> categories, NOT NULL]"),
            ("base_cost", "INT [CHECK >= 0]"),
            ("attack_type", "VARCHAR(50) [NOT NULL]"),
            ("range_val", "DECIMAL(6,2) [CHECK >= 0]"),
            ("footprint", "VARCHAR(50) [NOT NULL]"),
            ("description", "TEXT")
        ]
    },
    {
        "name": "upgrade_paths",
        "pos": (720, 60),
        "fields": [
            ("path_id", "INT [PK, AUTO_INC]"),
            ("path_number", "INT [CHECK 1..3, UNIQUE]"),
            ("path_name", "VARCHAR(50) [NOT NULL]")
        ]
    },
    {
        "name": "tower_upgrades",
        "pos": (720, 240),
        "fields": [
            ("upgrade_id", "INT [PK, AUTO_INC]"),
            ("tower_id", "INT [FK -> towers, NOT NULL]"),
            ("path_id", "INT [FK -> upgrade_paths, NOT NULL]"),
            ("tier", "INT [CHECK 1..5, NOT NULL]"),
            ("upgrade_name", "VARCHAR(100) [NOT NULL]"),
            ("cost_medium", "INT [CHECK >= 0, INDEX]"),
            ("description", "TEXT")
        ]
    },
    {
        "name": "tower_damage_types",
        "pos": (380, 360),
        "fields": [
            ("tower_id", "INT [PK, FK -> towers]"),
            ("damage_type_id", "INT [PK, FK -> damage_types]"),
            ("is_innate", "BOOLEAN [DEFAULT TRUE]")
        ]
    },
    {
        "name": "heroes",
        "pos": (60, 520),
        "fields": [
            ("hero_id", "INT [PK, AUTO_INC]"),
            ("name", "VARCHAR(100) [UNIQUE, NOT NULL]"),
            ("base_cost", "INT [CHECK >= 0]"),
            ("leveling_speed", "VARCHAR(50) [NOT NULL]"),
            ("default_attack_type", "VARCHAR(50) [NOT NULL]"),
            ("description", "TEXT")
        ]
    },
    {
        "name": "hero_levels",
        "pos": (380, 520),
        "fields": [
            ("hero_level_id", "INT [PK, AUTO_INC]"),
            ("hero_id", "INT [FK -> heroes, NOT NULL]"),
            ("level", "INT [CHECK 1..20, NOT NULL]"),
            ("xp_required", "INT [CHECK >= 0]"),
            ("benefits", "TEXT [NOT NULL]")
        ]
    },
    {
        "name": "hero_skins",
        "pos": (60, 780),
        "fields": [
            ("skin_id", "INT [PK, AUTO_INC]"),
            ("hero_id", "INT [FK -> heroes, NOT NULL]"),
            ("skin_name", "VARCHAR(100) [NOT NULL]"),
            ("monkey_money_cost", "INT [CHECK >= 0]"),
            ("release_version", "VARCHAR(50)")
        ]
    },
    {
        "name": "bloons",
        "pos": (1100, 60),
        "fields": [
            ("bloon_id", "INT [PK, AUTO_INC]"),
            ("name", "VARCHAR(100) [UNIQUE, NOT NULL]"),
            ("speed", "DECIMAL(6,2) [CHECK > 0]"),
            ("rbe", "INT [CHECK > 0]"),
            ("is_camo_default", "BOOLEAN [DEFAULT FALSE]"),
            ("is_moab_class", "BOOLEAN [INDEX, NOT NULL]"),
            ("is_boss", "BOOLEAN [NOT NULL]")
        ]
    },
    {
        "name": "bloon_immunities",
        "pos": (1100, 320),
        "fields": [
            ("bloon_id", "INT [PK, FK -> bloons]"),
            ("damage_type_id", "INT [PK, FK -> damage_types]"),
            ("immunity_notes", "VARCHAR(255)")
        ]
    },
    {
        "name": "maps",
        "pos": (720, 520),
        "fields": [
            ("map_id", "INT [PK, AUTO_INC]"),
            ("name", "VARCHAR(100) [UNIQUE, NOT NULL]"),
            ("difficulty", "VARCHAR(50) [CHECK IN (...), INDEX]"),
            ("track_length_meters", "DECIMAL(6,2) [CHECK > 0]"),
            ("number_of_entrances", "INT [CHECK >= 1]"),
            ("number_of_exits", "INT [CHECK >= 1]")
        ]
    },
    {
        "name": "game_modes",
        "pos": (720, 780),
        "fields": [
            ("mode_id", "INT [PK, AUTO_INC]"),
            ("mode_name", "VARCHAR(100) [UNIQUE, NOT NULL]"),
            ("difficulty_category", "VARCHAR(50) [NOT NULL]"),
            ("starting_cash", "INT [CHECK >= 0]"),
            ("starting_lives", "INT [CHECK >= 1]"),
            ("end_round", "INT [CHECK >= 1]")
        ]
    },
    {
        "name": "game_rounds",
        "pos": (1480, 60),
        "fields": [
            ("round_id", "INT [PK, AUTO_INC]"),
            ("round_number", "INT [CHECK 1..200, UNIQUE]"),
            ("total_rbe", "INT [CHECK >= 0]"),
            ("is_freeplay", "BOOLEAN [NOT NULL]")
        ]
    },
    {
        "name": "round_bloon_spawns",
        "pos": (1480, 260),
        "fields": [
            ("spawn_id", "INT [PK, AUTO_INC]"),
            ("round_id", "INT [FK -> game_rounds, INDEX]"),
            ("bloon_id", "INT [FK -> bloons, INDEX]"),
            ("count", "INT [CHECK > 0]"),
            ("spacing_seconds", "DECIMAL(6,2) [CHECK >= 0]"),
            ("is_camo", "BOOLEAN [DEFAULT FALSE]"),
            ("is_regrow", "BOOLEAN [DEFAULT FALSE]"),
            ("is_fortified", "BOOLEAN [DEFAULT FALSE]")
        ]
    },
    {
        "name": "monkey_knowledge",
        "pos": (380, 780),
        "fields": [
            ("knowledge_id", "INT [PK, AUTO_INC]"),
            ("category_id", "INT [FK -> categories, NOT NULL]"),
            ("name", "VARCHAR(100) [UNIQUE, NOT NULL]"),
            ("tier", "INT [CHECK 1..5]"),
            ("monkey_money_cost", "INT [CHECK >= 0]"),
            ("effect_description", "TEXT [NOT NULL]")
        ]
    }
]

RELATIONSHIPS = [
    # (source_table, target_table, label)
    ("categories", "towers", "1 : N (has)"),
    ("categories", "monkey_knowledge", "1 : N (categorizes)"),
    ("towers", "tower_upgrades", "1 : N (possesses)"),
    ("upgrade_paths", "tower_upgrades", "1 : N (defines)"),
    ("towers", "tower_damage_types", "1 : N (inflicts)"),
    ("damage_types", "tower_damage_types", "1 : N (applied_to)"),
    ("heroes", "hero_levels", "1 : N (progresses)"),
    ("heroes", "hero_skins", "1 : N (customizes)"),
    ("bloons", "bloon_immunities", "1 : N (immune_to)"),
    ("damage_types", "bloon_immunities", "1 : N (resisted_by)"),
    ("game_rounds", "round_bloon_spawns", "1 : N (spawns)"),
    ("bloons", "round_bloon_spawns", "1 : N (appears_in)"),
]

def generate_drawio():
    mxfile = ET.Element("mxfile", host="app.diagrams.net", agent="BTD6-Database-Modeler", version="21.0.0")
    diagram = ET.SubElement(mxfile, "diagram", id="btd6_3nf_erd", name="BTD6 ERD (3NF Normalized)")
    model = ET.SubElement(diagram, "mxGraphModel", dx="1900", dy="1300", grid="1", gridSize="10", guides="1", tooltips="1", connect="1", arrows="1", fold="1", page="1", pageScale="1", pageWidth="2400", pageHeight="1600", math="0", shadow="0")
    root = ET.SubElement(model, "root")

    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")

    cell_id = 100
    table_id_map = {}

    for t in TABLES:
        t_id = f"tbl_{t['name']}"
        table_id_map[t['name']] = t_id
        x, y = t["pos"]
        field_count = len(t["fields"])
        height = 36 + (field_count * 24)
        width = 280

        # Title / Table box
        title_style = (
            "swimlane;fontStyle=1;align=center;verticalAlign=top;childLayout=stackLayout;"
            "horizontal=1;startSize=30;horizontalFlip=0;fillColor=#1e293b;fontColor=#ffffff;"
            "strokeColor=#334155;rounded=1;shadow=1;arcSize=8;fontSize=14;fontFamily=Helvetica;"
        )
        t_cell = ET.SubElement(
            root, "mxCell",
            id=t_id,
            value=f"<b>{t['name'].upper()}</b>",
            style=title_style,
            vertex="1",
            parent="1"
        )
        geom = ET.SubElement(t_cell, "mxGeometry", x=str(x), y=str(y), width=str(width), height=str(height), as_="geometry")

        for idx, (fname, ftype) in enumerate(t["fields"]):
            c_id = f"{t_id}_col_{idx}"
            is_pk = "[PK" in ftype
            is_fk = "[FK" in ftype
            
            fill = "#0f172a" if (idx % 2 == 0) else "#1e293b"
            text_color = "#38bdf8" if is_pk else ("#f43f5e" if is_fk else "#e2e8f0")
            font_style = "1" if (is_pk or is_fk) else "0"
            
            row_style = (
                f"text;strokeColor=none;fillColor={fill};align=left;verticalAlign=middle;"
                f"spacingLeft=8;spacingRight=8;overflow=hidden;rotatable=0;points=[[0,0.5],[1,0.5]];"
                f"portConstraint=eastwest;fontColor={text_color};fontSize=11;fontStyle={font_style};fontFamily=Consolas;"
            )
            col_val = f"{fname} : {ftype}"
            c_cell = ET.SubElement(
                root, "mxCell",
                id=c_id,
                value=col_val,
                style=row_style,
                vertex="1",
                parent=t_id
            )
            ET.SubElement(c_cell, "mxGeometry", y=str(30 + idx * 24), width=str(width), height="24", as_="geometry")

    # Connectors (Crows foot ERD edges)
    edge_idx = 500
    for src, tgt, label in RELATIONSHIPS:
        edge_id = f"edge_{edge_idx}"
        edge_idx += 1
        src_id = table_id_map[src]
        tgt_id = table_id_map[tgt]

        edge_style = (
            "edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;"
            "html=1;strokeColor=#06b6d4;strokeWidth=2;fontSize=10;fontColor=#38bdf8;"
            "startArrow=ERone;startFill=0;endArrow=ERmany;endFill=0;"
        )
        e_cell = ET.SubElement(
            root, "mxCell",
            id=edge_id,
            value=label,
            style=edge_style,
            edge="1",
            source=src_id,
            target=tgt_id,
            parent="1"
        )
        ET.SubElement(e_cell, "mxGeometry", relative="1", as_="geometry")

    tree = ET.ElementTree(mxfile)
    ET.indent(tree, space="  ")
    out_path = "btd6_erd.drawio"
    tree.write(out_path, encoding="utf-8", xml_declaration=True)
    print(f"Generated Draw.io ERD at {os.path.abspath(out_path)}")

if __name__ == "__main__":
    generate_drawio()
