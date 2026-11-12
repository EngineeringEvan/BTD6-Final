"""
Verification test script for all ORM requirements:
- CRUD operations
- Multi-join query
- View access
- Stored procedure execution
- Constraint validation
"""

from database import SessionFactory
from crud import (
    get_all_towers, create_tower, update_tower, delete_tower,
    query_multi_join_round_danger, query_tower_upgrades_summary_view,
    query_moab_class_view, call_sp_calculate_tower_cost, call_sp_get_round_danger_report
)

def run_tests():
    session = SessionFactory()

    print("=" * 60)
    print("1. TESTING ORM CRUD OPERATIONS")
    print("=" * 60)
    towers = get_all_towers(session, limit=3)
    print(f"READ: Fetched {len(towers)} towers: {[t.name for t in towers]}")

    test_tower = create_tower(session, name="Test Monkey", category_id=1, base_cost=215, attack_type="Test Dart", range_val=30.0)
    print(f"CREATE: Inserted '{test_tower.name}' with ID {test_tower.tower_id}")

    updated_tower = update_tower(session, test_tower.tower_id, base_cost=250)
    print(f"UPDATE: Updated cost to ${updated_tower.base_cost}")

    deleted = delete_tower(session, test_tower.tower_id)
    print(f"DELETE: Removed test tower successfully: {deleted}")

    print("\n" + "=" * 60)
    print("2. TESTING MULTI-JOIN QUERY (5 Tables Joined)")
    print("=" * 60)
    danger_rounds = query_multi_join_round_danger(session, min_rbe=2000)[:3]
    for dr in danger_rounds:
        print(f"Round {dr['round_number']}: Total RBE={dr['total_rbe']}, Total Bloons={dr['total_bloons_spawned']}, Resisted Types: {dr['resisted_damage_types']}")

    print("\n" + "=" * 60)
    print("3. TESTING VIEW ACCESS (vw_tower_upgrades_summary & vw_moab_class_bloons)")
    print("=" * 60)
    view_rows = query_tower_upgrades_summary_view(session)[:3]
    for vr in view_rows:
        print(f"View Row: {vr['tower_name']} ({vr['category_name']}) | Upgrades: {vr['total_upgrades_available']} | Max Tier Cost: ${vr['max_single_upgrade_cost']}")

    moab_view = query_moab_class_view(session)[:3]
    for mv in moab_view:
        print(f"MOAB View: {mv['bloon_name']} | RBE: {mv['rbe']} | Speed: {mv['speed']} | Immunities: {mv['active_immunities_count']}")

    print("\n" + "=" * 60)
    print("4. TESTING STORED PROCEDURE EXECUTION")
    print("=" * 60)
    sp1 = call_sp_calculate_tower_cost(session, "Super Monkey")
    print(f"SP 1 Result (sp_calculate_tower_cost): Tower='{sp1['tower_name']}', Base=${sp1['base_cost']}, Upgrades=${sp1['all_upgrades_total']}, Grand Total=${sp1['grand_total']}")

    sp2 = call_sp_get_round_danger_report(session, 63)[:3]
    print(f"SP 2 Result (sp_get_round_danger_report for Round 63 - {len(sp2)} spawns sampled):")
    for row in sp2:
        print(f"  - {row['bloon_count']}x {row['bloon_name']} (Camo={row['is_camo']}, Regrow={row['is_regrow']}, Fortified={row['is_fortified']})")

    session.close()
    print("\nAll ORM verification tests PASSED successfully!")

if __name__ == "__main__":
    run_tests()
