"""Read-only comparison of a stopped pre-upgrade fixture and its 0.7.3 SQLite copy.

python3 tests/verify_sqlite_upgrade.py old.db upgraded.db
Does not replace MySQL deployment-dialect verification.
"""
import sqlite3
import sys

WORKFLOW_PERMISSION_FIXES = {
    48003: "GET:/api/v1/workflow/definition/{id:long}",
    48004: "GET:/api/v1/workflow/definition/versions/{id:long}",
    48009: "DELETE:/api/v1/workflow/definition/{id:long}",
    48042: "POST:/api/v1/workflow/outbox/{id:long}/replay",
}


def open_readonly(path):
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


with open_readonly(sys.argv[1]) as old, open_readonly(sys.argv[2]) as new:
    for table in ["sys_user", "sys_role", "sys_org", "sys_menu", "sys_role_menu",
                  "sys_user_role", "sys_role_data_scope", "sys_config", "biz_crm_customer"]:
        columns = [row[1] for row in old.execute(f"pragma table_info({table})")
                   if row[1] not in ("LastSuccessfulLoginAt", "UpdateTime", "UpdateUserId")]
        # Framework structural seeds intentionally synchronize on a schema bump.
        # Consumer-owned rows/customizations and customer data must be preserved.
        where = "" if table == "biz_crm_customer" else " where Id >= 1000"
        query = f"select {','.join(columns)} from {table}{where} order by Id"
        before, after = old.execute(query).fetchall(), new.execute(query).fetchall()
        if table == "sys_menu":
            # Only the four published structural seed permission fields may change.
            # Original menu IDs, titles and every role association remain checked.
            id_index, permission_index = columns.index("Id"), columns.index("Permission")
            expected = []
            for row in before:
                row = list(row)
                if row[id_index] in WORKFLOW_PERMISSION_FIXES:
                    row[permission_index] = WORKFLOW_PERMISSION_FIXES[row[id_index]]
                expected.append(tuple(row))
            before = expected
        assert all(row in after for row in before), f"Old rows changed or lost: {table}"
        print(f"PASS: {table}: {len(before)} original rows preserved")
    tables = [row[0] for row in new.execute("select name from sqlite_master where type='table' and name like 'wf_%'")]
    assert len(tables) == 17
    assert new.execute("select count(*) from sys_menu where Id >= 48000 and Id < 48100").fetchone()[0] == 35
    assert new.execute("select count(*) from sys_role_menu where RoleId between 1000 and 1002 and MenuId between 48000 and 48099").fetchone()[0] == 0
    assert new.execute("select count(*) from sys_module where Id=1000 and Code='crm'").fetchone()[0] == 1
    for menu_id, permission in WORKFLOW_PERMISSION_FIXES.items():
        assert new.execute("select Permission from sys_menu where Id=?", (menu_id,)).fetchone()[0] == permission
    for menu_id, action in [(48043, "force-transfer"), (48044, "terminate"), (48045, "skip")]:
        assert new.execute("select Permission from sys_menu where Id=?", (menu_id,)).fetchone()[0] == "POST:/api/v1/workflow/instance/" + action
    assert new.execute("pragma integrity_check").fetchone()[0] == "ok"
    print("PASS: four repaired permission seeds, 17 workflow tables, 35 non-conflicting menus including intervention grants, no workflow trial grants, integrity_check=ok")
