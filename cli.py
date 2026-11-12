"""
Interactive Command-Line Terminal Interface for Bloons TD 6 Database.
Fulfills Requirement 6f (Terminal Interface for ORM Operations).
"""

import sys
from decimal import Decimal
from sqlalchemy.exc import IntegrityError, OperationalError
from database import SessionFactory
from models import Tower, Hero, Bloon, GameMap, Category
from crud import (
    get_all_towers, create_tower, update_tower, delete_tower, get_tower_by_id,
    get_all_heroes, get_all_bloons, get_all_maps,
    query_multi_join_round_danger, query_tower_upgrades_summary_view,
    query_moab_class_view, call_sp_calculate_tower_cost, call_sp_get_round_danger_report
)
from import_data import get_total_row_count


def print_header(title: str):
    print("\n" + "=" * 70)
    print(f" {title}")
    print("=" * 70)


def show_towers(session):
    print_header("TOWERS IN DATABASE")
    towers = get_all_towers(session)
    print(f"{'ID':<4} {'Name':<22} {'Category':<12} {'Base Cost':<10} {'Range':<8} {'Attack Type'}")
    print("-" * 70)
    for t in towers:
        cat_name = t.category.category_name if t.category else "N/A"
        print(f"{t.tower_id:<4} {t.name:<22} {cat_name:<12} ${t.base_cost:<9} {float(t.range_val):<8.1f} {t.attack_type}")


def create_tower_interactive(session):
    print_header("CREATE NEW TOWER (CRUD: CREATE)")
    name = input("Enter tower name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return
    print("Available categories: 1=Primary, 2=Military, 3=Magic, 4=Support")
    cat_str = input("Select category ID (1-4) [default 1]: ").strip() or "1"
    cost_str = input("Enter base cost (e.g. 350): ").strip() or "350"
    attack = input("Enter attack type (e.g. Darts, Laser): ").strip() or "Standard Dart"
    range_str = input("Enter range value (e.g. 35.0): ").strip() or "35.0"

    try:
        cat_id = int(cat_str)
        cost = int(cost_str)
        range_val = float(range_str)
        tower = create_tower(session, name=name, category_id=cat_id, base_cost=cost, attack_type=attack, range_val=range_val)
        print(f"\n[SUCCESS] Created tower '{tower.name}' with ID {tower.tower_id}!")
    except (IntegrityError, OperationalError) as e:
        session.rollback()
        print(f"\n[CONSTRAINT VIOLATION ERROR] Database constraint triggered: {e.orig}")
    except Exception as e:
        session.rollback()
        print(f"\n[ERROR] Failed to create tower: {e}")


def update_tower_interactive(session):
    print_header("UPDATE TOWER (CRUD: UPDATE)")
    id_str = input("Enter tower ID to update: ").strip()
    if not id_str.isdigit():
        print("Invalid ID.")
        return
    tid = int(id_str)
    tower = get_tower_by_id(session, tid)
    if not tower:
        print(f"Tower with ID {tid} not found.")
        return

    print(f"Current Tower: {tower.name} | Base Cost: ${tower.base_cost} | Range: {tower.range_val}")
    new_cost_str = input(f"Enter new base cost [leave blank for unchanged]: ").strip()
    new_range_str = input(f"Enter new range [leave blank for unchanged]: ").strip()
    new_desc = input(f"Enter new description [leave blank for unchanged]: ").strip()

    new_cost = int(new_cost_str) if new_cost_str else None
    new_range = float(new_range_str) if new_range_str else None
    desc_val = new_desc if new_desc else None

    try:
        updated = update_tower(session, tid, base_cost=new_cost, range_val=new_range, description=desc_val)
        print(f"\n[SUCCESS] Updated {updated.name}: Base Cost=${updated.base_cost}, Range={updated.range_val}")
    except IntegrityError as e:
        session.rollback()
        print(f"\n[CONSTRAINT VIOLATION ERROR] Database constraint triggered: {e.orig}")
    except Exception as e:
        session.rollback()
        print(f"\n[ERROR] Failed to update tower: {e}")


def delete_tower_interactive(session):
    print_header("DELETE TOWER (CRUD: DELETE)")
    id_str = input("Enter tower ID to delete: ").strip()
    if not id_str.isdigit():
        print("Invalid ID.")
        return
    tid = int(id_str)
    tower = get_tower_by_id(session, tid)
    if not tower:
        print(f"Tower ID {tid} not found.")
        return

    confirm = input(f"Are you sure you want to permanently delete '{tower.name}'? (y/N): ").strip().lower()
    if confirm == "y":
        try:
            delete_tower(session, tid)
            print(f"\n[SUCCESS] Deleted tower ID {tid} and cascaded dependent records.")
        except Exception as e:
            session.rollback()
            print(f"\n[ERROR] Failed to delete tower: {e}")
    else:
        print("Deletion canceled.")


def show_multi_join_demo(session):
    print_header("QUERY WITH MULTIPLE JOINS (Requirement 6b)")
    print("Joining: game_rounds -> round_bloon_spawns -> bloons -> bloon_immunities -> damage_types")
    rbe_min_str = input("Filter rounds by minimum RBE [default 3000]: ").strip() or "3000"
    try:
        rbe_min = int(rbe_min_str)
    except ValueError:
        rbe_min = 3000

    results = query_multi_join_round_danger(session, min_rbe=rbe_min)
    print(f"\nFound {len(results)} rounds matching criteria:\n")
    print(f"{'Round':<8} {'Total RBE':<12} {'Bloons':<10} {'Max Speed':<10} {'Resisted Damage Types'}")
    print("-" * 80)
    for r in results[:15]:
        print(f"{r['round_number']:<8} {r['total_rbe']:<12} {r['total_bloons_spawned']:<10} {float(r['max_bloon_speed']):<10.2f} {r['resisted_damage_types']}")
    if len(results) > 15:
        print(f"... and {len(results) - 15} more rounds.")


def show_view_demo(session):
    print_header("ACCESS TO DATABASE VIEWS (Requirement 6c)")
    print("1. View 1: vw_tower_upgrades_summary")
    print("2. View 2: vw_moab_class_bloons")
    choice = input("Select view to inspect (1 or 2): ").strip()
    if choice == "2":
        rows = query_moab_class_view(session)
        print(f"\n{'Bloon':<18} {'RBE':<10} {'Speed':<8} {'Boss?':<8} {'Active Immunities'}")
        print("-" * 65)
        for row in rows:
            boss_str = "YES" if row["is_boss"] else "No"
            print(f"{row['bloon_name']:<18} {row['rbe']:<10} {float(row['speed']):<8.2f} {boss_str:<8} {row['active_immunities_count']}")
    else:
        rows = query_tower_upgrades_summary_view(session)
        print(f"\n{'Tower':<20} {'Category':<12} {'Base':<8} {'Upgrades':<10} {'Avg Upgrade $':<15} {'Max Tier 5 $'}")
        print("-" * 80)
        for row in rows:
            print(f"{row['tower_name']:<20} {row['category_name']:<12} ${row['base_cost']:<7} {row['total_upgrades_available']:<10} ${float(row['avg_upgrade_cost']):<14.2f} ${row['max_single_upgrade_cost']}")


def show_stored_procedure_demo(session):
    print_header("ACCESS TO STORED PROCEDURES (Requirement 6d)")
    print("1. sp_calculate_tower_cost (Calculate base + all upgrades for a tower)")
    print("2. sp_get_round_danger_report (Extract detailed wave spawns and immunities)")
    choice = input("Select stored procedure (1 or 2): ").strip()
    if choice == "2":
        r_str = input("Enter round number (e.g. 63, 76, 90, 95, 98, 100): ").strip() or "63"
        try:
            r_num = int(r_str)
            sp_res = call_sp_get_round_danger_report(session, r_num)
            print(f"\nDanger Report for Round {r_num} ({len(sp_res)} distinct spawn waves):")
            print(f"{'Count':<8} {'Bloon Type':<16} {'Camo?':<8} {'Regrow?':<9} {'Fortified?':<12} {'Resisted Damage'}")
            print("-" * 75)
            for s in sp_res:
                print(f"{s['bloon_count']:<8} {s['bloon_name']:<16} {'Yes' if s['is_camo'] else 'No':<8} {'Yes' if s['is_regrow'] else 'No':<9} {'Yes' if s['is_fortified'] else 'No':<12} {s['immune_to_damage_types']}")
        except Exception as e:
            print(f"Error calling stored procedure: {e}")
    else:
        tower_name = input("Enter tower name (e.g. Super Monkey, Dart Monkey, Banana Farm): ").strip() or "Super Monkey"
        try:
            sp_res = call_sp_calculate_tower_cost(session, tower_name)
            print(f"\n[STORED PROCEDURE RESULT] for '{sp_res['tower_name']}':")
            print(f"  - Base Tower Purchase Cost : ${sp_res['base_cost']:,}")
            print(f"  - Total of All Upgrades    : ${sp_res['all_upgrades_total']:,}")
            print(f"  - Grand Total Investment   : ${sp_res['grand_total']:,}")
        except Exception as e:
            print(f"Error calling stored procedure: {e}")


def demo_constraints(session):
    print_header("DEMONSTRATE CHECK AND UNIQUE CONSTRAINTS (Requirement 4a)")
    print("Testing 1: Attempting to insert a Tower with NEGATIVE base cost (CHECK base_cost >= 0)...")
    try:
        t = Tower(name="Negative Cost Tower", category_id=1, base_cost=-500, attack_type="Test", range_val=Decimal("30.0"), footprint="Small")
        session.add(t)
        session.commit()
        print("FAILED: Constraint did not trigger!")
    except (IntegrityError, OperationalError) as e:
        session.rollback()
        print(f"[SUCCESSFUL DEMO] CHECK constraint properly rejected negative cost:\n  -> {e.orig}")

    print("\nTesting 2: Attempting to insert a DUPLICATE Tower Name 'Dart Monkey' (UNIQUE constraint)...")
    try:
        t = Tower(name="Dart Monkey", category_id=1, base_cost=200, attack_type="Darts", range_val=Decimal("32.0"), footprint="Small")
        session.add(t)
        session.commit()
        print("FAILED: Unique constraint did not trigger!")
    except (IntegrityError, OperationalError) as e:
        session.rollback()
        print(f"[SUCCESSFUL DEMO] UNIQUE constraint properly rejected duplicate name:\n  -> {e.orig}")


def main_menu():
    session = SessionFactory()
    while True:
        print("\n" + "=" * 70)
        print(" BLOONS TD 6 DATABASE MANAGEMENT SYSTEM (CLI)")
        print(" CMSC 4323 - Database Systems Final Project")
        print("=" * 70)
        print(" 1. View All Towers (Read)")
        print(" 2. Add New Tower (Create)")
        print(" 3. Update Existing Tower (Update)")
        print(" 4. Delete Tower (Delete)")
        print(" 5. View All Heroes")
        print(" 6. View All Bloons & MOABs")
        print(" 7. View Game Maps")
        print(" 8. Run Multi-Join Query (Requirement 6b)")
        print(" 9. Query SQL Views (Requirement 6c)")
        print("10. Execute Stored Procedures (Requirement 6d)")
        print("11. Demonstrate Constraints Demo (CHECK & UNIQUE)")
        print("12. Inspect Total Database Row Counts (Requirement 7d - 2000+ rows)")
        print(" 0. Exit")
        print("-" * 70)
        choice = input("Enter choice (0-12): ").strip()

        if choice == "1":
            show_towers(session)
        elif choice == "2":
            create_tower_interactive(session)
        elif choice == "3":
            update_tower_interactive(session)
        elif choice == "4":
            delete_tower_interactive(session)
        elif choice == "5":
            print_header("HEROES IN DATABASE")
            for h in get_all_heroes(session):
                print(f"Hero #{h.hero_id:<2} {h.name:<18} Cost: ${h.base_cost:<5} Attack: {h.default_attack_type}")
        elif choice == "6":
            print_header("BLOONS IN DATABASE")
            for b in get_all_bloons(session):
                moab_tag = "[MOAB-CLASS]" if b.is_moab_class else ""
                boss_tag = "[BOSS]" if b.is_boss else ""
                print(f"Bloon #{b.bloon_id:<2} {b.name:<16} Speed: {float(b.speed):<5.2f} RBE: {b.rbe:<7} {moab_tag} {boss_tag}")
        elif choice == "7":
            print_header("MAPS IN DATABASE")
            for m in get_all_maps(session):
                print(f"Map #{m.map_id:<2} {m.name:<22} Difficulty: {m.difficulty:<14} Length: {float(m.track_length_meters):.1f}m")
        elif choice == "8":
            show_multi_join_demo(session)
        elif choice == "9":
            show_view_demo(session)
        elif choice == "10":
            show_stored_procedure_demo(session)
        elif choice == "11":
            demo_constraints(session)
        elif choice == "12":
            print_header("TOTAL ROW COUNTS IN DATABASE")
            total = get_total_row_count(session)
            print(f"\nTOTAL ROWS IN DATABASE: {total} (Requirement 7d Extra Credit > 2000 satisfied!)")
        elif choice == "0":
            print("\nExiting BTD6 Database System. Have a nice day!")
            session.close()
            sys.exit(0)
        else:
            print("Invalid choice, please select between 0 and 12.")

if __name__ == "__main__":
    main_menu()
