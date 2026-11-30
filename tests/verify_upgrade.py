"""Real HTTP checks against an explicitly created, loopback-only validation host.

See docs/upgrade-tenonadmin-0.7.3.md. Credentials and state stay outside git.
Run seed before upgrade, crm before/after upgrade, workflow on a fresh fixture,
persisted after restart, and demo with ReadOnly + ImportDryRun enabled.
"""
import io
import json
import os
from pathlib import Path
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zipfile
import xml.etree.ElementTree as ET

BASE = os.environ["TENON_VALIDATION_API"].rstrip("/")
assert urllib.parse.urlsplit(BASE).hostname in ("127.0.0.1", "localhost", "::1")
STATE = Path(os.environ["TENON_VALIDATION_STATE"])
PASSWORD = os.environ["TENON_VALIDATION_PASSWORD"]
ADMIN_PASSWORD = os.environ["TENON_VALIDATION_ADMIN_PASSWORD"]


def request(method, path, token=None, body=None, raw=False, content_type="application/json"):
    data = body if isinstance(body, bytes) else None if body is None else json.dumps(body).encode()
    headers = {"Content-Type": content_type}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(BASE + path, data, headers, method=method)
    for attempt in range(3):
        try:
            res = urllib.request.urlopen(req, timeout=30)
        except urllib.error.HTTPError as error:
            res = error
        data = res.read()
        if res.status == 429 and attempt < 2:
            seconds = json.loads(data).get("args", {}).get("retryAfterSeconds", 60)
            assert 0 <= seconds <= 60
            print(f"INFO: honoring server rate-limit backoff ({seconds}s)")
            time.sleep(seconds + 1)
            continue
        return res.status, data if raw else json.loads(data)


def ok(method, path, token=None, body=None):
    status, result = request(method, path, token, body)
    assert status == 200 and result["code"] == 0, (method, path, status, result)
    return result["data"]


def denied(method, path, token, body=None, code=None):
    status, result = request(method, path, token, body)
    assert status in (200, 403) and result["code"] != 0, (path, status, result)
    if code is not None:
        assert result["code"] == code, (path, status, result)


def login(account, password=PASSWORD):
    return ok("POST", "/api/v1/auth/login", body={"account": account, "password": password})["accessToken"]


def save(state):
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2))


def seed():
    assert not STATE.exists(), "Use a new validation state file/database; never reseed shared data"
    admin = login("superAdmin", ADMIN_PASSWORD)
    ok("POST", "/api/v1/auth/reauth", admin, {"method": "password", "password": ADMIN_PASSWORD})
    role = ok("POST", "/api/v1/sys/role/add", admin, {
        "name": "Upgrade local CRM writer", "code": "upgrade_local_writer", "enabled": True,
        "isDelegatable": False, "remark": "Local validation only", "sort": 20,
    })
    menus = list(range(1000, 1009))
    for method, path in [("POST", "/add"), ("PUT", "/{id}"), ("DELETE", "/{id}")]:
        menus.append(ok("POST", "/api/v1/sys/menu/add", admin, {
            "parentId": 1000, "type": 3, "title": "Local validation " + method,
            "permission": method + ":/api/v1/biz/customer" + path, "enabled": True,
            "visible": False, "sort": 20,
        }))
    ok("PUT", "/api/v1/sys/role/menu", admin, {"roleId": role, "menuIds": menus})
    ok("PUT", "/api/v1/sys/role/datascope", admin, {"roleId": role, "scopeType": 2})
    users = {}
    for account in ["upgrade_writer", "upgrade_manager", "upgrade_applicant", "upgrade_approver", "upgrade_outsider"]:
        users[account] = ok("POST", "/api/v1/sys/user", admin, {
            "account": account, "name": account, "password": PASSWORD + "Initial1!",
            "orgId": 1002, "enabled": True, "roleIds": [role] if account == "upgrade_writer" else [],
        })["id"]
        initial = login(account, PASSWORD + "Initial1!")
        ok("PUT", "/api/v1/personal/password", initial, {"oldPassword": PASSWORD + "Initial1!", "newPassword": PASSWORD})
    org = ok("POST", "/api/v1/sys/org/add", admin, {
        "parentId": 1002, "name": "Upgrade local org", "code": "upgrade_local_org", "enabled": True,
    })
    config = ok("POST", "/api/v1/sys/config", admin, {
        "name": "Upgrade local config", "configKey": "upgrade.local.fixture", "configValue": "keep-me",
    })
    writer = login("upgrade_writer")
    customer = ok("POST", "/api/v1/biz/customer/add", writer, {
        "name": "Upgrade local customer", "contact": "Local fixture", "intendedAmount": 123.45, "status": 1,
    })
    save({"users": users, "role": role, "menus": menus, "org": org, "config": config, "customer": customer})
    print("PASS: old-version representative user/role/org/customer/menu/grants/config created via HTTP")


def sheet_rows(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        root = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))
        return root.findall(".//{*}sheetData/{*}row")


def crm():
    state = json.loads(STATE.read_text())
    snapshot = {}
    for account in ["总部管理员", "华南区域经理", "深圳专员"]:
        token = login(account, "Trial@123456")
        page = ok("GET", "/api/v1/biz/customer/page?Current=1&Size=100", token)
        current = 2
        while len(page["items"]) < page["total"]:
            batch = ok("GET", f"/api/v1/biz/customer/page?Current={current}&Size=100", token)["items"]
            assert batch, "Pagination stopped before the declared total"
            page["items"].extend(batch)
            current += 1
        assert len(page["items"]) == page["total"]
        ids = [row["id"] for row in page["items"]]
        scope = ok("GET", "/api/v1/biz/customer/scope", token)
        snapshot[account] = {"ids": sorted(ids, key=int), "scope": scope}
        modules = ok("GET", "/api/v1/personal/modules", token)
        assert modules["defaultModuleId"] == 1000
        assert not any(m["id"] == 2 for m in modules["modules"]), "Trial accounts must not gain workflow menus"
        detail = ok("GET", f"/api/v1/biz/customer/{ids[0]}", token)
        assert detail["id"] == ids[0]
        filtered = ok("GET", "/api/v1/biz/customer/page?Current=1&Size=1&Name=" + urllib.parse.quote(detail["name"]), token)
        assert filtered["total"] == 1 and filtered["items"][0]["id"] == ids[0]
        second = ok("GET", "/api/v1/biz/customer/page?Current=2&Size=1", token)
        assert second["items"][0]["id"] != ids[0]
        status, data = request("GET", "/api/v1/biz/customer/export", token, raw=True)
        assert status == 200 and len(sheet_rows(data)) - 1 == page["total"]
        rows = [{"index": 1, "cells": {"Name": "Upgrade dry run only", "Contact": "Local", "IntendedAmount": "12", "Status": "新增"}}]
        preview = ok("POST", "/api/v1/biz/customer/import/validate", token, {"rows": rows})
        assert not preview["rows"][0]["errors"]
        result = ok("POST", "/api/v1/biz/customer/import/commit", token, {"rows": rows, "strategy": 0})
        assert result["dryRun"] and result["inserted"] == 1
        assert ok("GET", "/api/v1/biz/customer/page?Current=1&Size=1", token)["total"] == page["total"]
        invalid = [{"index": 1, "cells": {"Name": "", "Contact": "", "IntendedAmount": "not-a-number"}}]
        assert ok("POST", "/api/v1/biz/customer/import/validate", token, {"rows": invalid})["rows"][0]["errors"]
        # Upload a real exported workbook through the preview multipart endpoint.
        boundary = "tenon-validation-boundary"
        body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"customers.xlsx\"\r\n"
                "Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet\r\n\r\n").encode()
        body += data + f"\r\n--{boundary}--\r\n".encode()
        status, result = request("POST", "/api/v1/biz/customer/import/preview", token, body, content_type="multipart/form-data; boundary=" + boundary)
        assert status == 200 and result["code"] == 0 and len(result["data"]["rows"]) == page["total"]
        denied("POST", "/api/v1/biz/customer/add", token, {"name": "Forbidden", "contact": "Local"}, 41001)
    hq, south, sz = [set(snapshot[a]["ids"]) for a in snapshot]
    assert sz < south < hq
    cross_id = next(iter(hq - south))
    denied("GET", f"/api/v1/biz/customer/{cross_id}", login("华南区域经理", "Trial@123456"), code=60001)
    writer = login("upgrade_writer")
    denied("PUT", f"/api/v1/biz/customer/{cross_id}", writer, {"name": "Forbidden", "contact": "Local"}, 60001)
    denied("DELETE", f"/api/v1/biz/customer/{cross_id}", writer, code=60001)
    if "crm" in state:
        assert snapshot == state["crm"], "Upgrade widened or changed the fixed baseline data scope"
    else:
        state["crm"] = snapshot
        save(state)
    print("PASS: CRM HTTP login/default module/filter/page/detail/IDOR/preview/validation/dry-run/scoped export; baseline sets match")


def workflow():
    state = json.loads(STATE.read_text())
    admin = login("superAdmin", ADMIN_PASSWORD)
    ok("POST", "/api/v1/auth/reauth", admin, {"method": "password", "password": ADMIN_PASSWORD})
    # Grants exist only on these local accounts; no public trial role is changed.
    tree = ok("GET", "/api/v1/sys/menu/tree", admin)
    def flatten(nodes):
        return [item for node in nodes for item in [node, *flatten(node.get("children") or [])]]
    all_menus = flatten(tree)
    wf_menus = [m for m in all_menus if 48000 <= int(m["id"]) < 48100]
    assert len(wf_menus) >= 30 and all(int(m["id"]) >= 48000 for m in wf_menus)
    for account, manager in [("upgrade_manager", True), ("upgrade_applicant", False), ("upgrade_approver", False), ("upgrade_outsider", False)]:
        role = ok("POST", "/api/v1/sys/role/add", admin, {
            "name": account, "code": account, "enabled": True, "isDelegatable": False,
        })
        ids = [m["id"] for m in wf_menus if (int(m["id"]) in ([48000, 48001, 48002, 48003, 48004, 48005, 48006, 48007, 48023] if manager else [48050, 48020, 48021, 48024, 48025, 48011, 48012]))]
        if manager:
            # Resolve the scoped read grants by their actual published endpoints.
            # Do not accidentally grant user-detail/org-create instead of picker reads.
            picker_grants = [m["id"] for m in all_menus if m.get("permission") in {
                "GET:/api/v1/sys/user/page", "GET:/api/v1/sys/org/list",
            }]
            assert len(picker_grants) == 2
            ids += picker_grants
        ok("PUT", "/api/v1/sys/role/menu", admin, {"roleId": role, "menuIds": ids})
        ok("PUT", "/api/v1/sys/role/datascope", admin, {"roleId": role, "scopeType": 2})
        ok("PUT", "/api/v1/sys/user/" + str(state["users"][account]), admin, {
            "name": account, "orgId": 1002, "enabled": True, "roleIds": [role],
        })
    manager, applicant, approver, outsider = [login(a) for a in ["upgrade_manager", "upgrade_applicant", "upgrade_approver", "upgrade_outsider"]]
    denied("GET", "/api/v1/workflow/definition/page", outsider, code=41001)
    denied("POST", "/api/v1/workflow/definition/add", outsider, {"name": "Forbidden"}, 41001)
    model = {"version": 1, "root": {"id": "start", "type": "start", "name": "Start", "props": {
        "initiatorScope": [{"type": "user", "id": state["users"]["upgrade_applicant"]}]},
        "next": {"id": "approval", "type": "approval", "name": "Human approval", "props": {
            "assignee": {"provider": "user", "params": {"userIds": [state["users"]["upgrade_approver"]]}},
            "mode": "any", "onReject": "terminate", "nobody": "block"}}}}
    definition = ok("POST", "/api/v1/workflow/definition/add", manager, {"name": "Local manual validation", "model": model})
    assert ok("POST", "/api/v1/workflow/definition/publish", manager, {"id": definition}) == 1
    assert any(d["id"] == definition for d in ok("GET", "/api/v1/workflow/instance/startable", applicant))
    denied("POST", "/api/v1/workflow/instance/start", outsider, {"definitionId": definition, "requestId": str(uuid.uuid4())}, 48016)
    instances = []
    for action, terminal in [("approve", 2), ("reject", 3), (None, 1)]:
        body = {"definitionId": definition, "businessKey": "validation-" + str(uuid.uuid4()), "requestId": str(uuid.uuid4())}
        started = ok("POST", "/api/v1/workflow/instance/start", applicant, body)
        assert ok("POST", "/api/v1/workflow/instance/start", applicant, body) == started
        instance = started["instanceId"]
        tasks = ok("GET", "/api/v1/workflow/task/todo?Current=1&Size=100", approver)["items"]
        task = next(t for t in tasks if t["instanceId"] == instance)
        task_body = {"taskId": task["taskId"], "comment": "Local manual check", "requestId": str(uuid.uuid4())}
        denied("POST", "/api/v1/workflow/task/approve", outsider, task_body, 48007)
        denied("GET", f"/api/v1/workflow/instance/{instance}", outsider, code=48015)
        if action:
            result = ok("POST", "/api/v1/workflow/task/" + action, approver, task_body)
            before = ok("GET", f"/api/v1/workflow/instance/history/{instance}", applicant)
            assert ok("POST", "/api/v1/workflow/task/" + action, approver, task_body) == result
            assert ok("GET", f"/api/v1/workflow/instance/history/{instance}", applicant) == before
            assert len(ok("GET", "/api/v1/workflow/task/done?Current=1&Size=100", approver)["items"]) == len(instances) + 1
        detail = ok("GET", f"/api/v1/workflow/instance/{instance}", applicant)
        assert detail["status"] == terminal
        history = ok("GET", f"/api/v1/workflow/instance/history/{instance}", applicant)
        assert history
        instances.append({"id": instance, "status": terminal, "history": history, "taskId": task["taskId"]})
    state["workflow"] = {"definition": definition, "instances": instances}
    save(state)
    print("PASS: ordinary manager create/publish, ordinary applicant start, designated approver approve/reject, RBAC/participant isolation, idempotent start/handle")


def definition_rbac():
    """Red-capable reproduction of the published definition-menu grant mismatch."""
    definition = json.loads(STATE.read_text())["workflow"]["definition"]
    manager = login("upgrade_manager")
    grants = ok("GET", "/api/v1/personal/permissions", manager)
    results = []
    for template, path in [("{id:long}", str(definition)), ("versions/{id:long}", "versions/" + str(definition))]:
        code = "GET:/api/v1/workflow/definition/" + template
        grant = next((c for c in (code, code.replace(":long", "")) if c in grants), None)
        assert grant, "Fixture must have the shipped grant before checking authorization"
        status, result = request("GET", "/api/v1/workflow/definition/" + path, manager)
        print(f"Definition RBAC: grant={grant}, HTTP={status}, code={result['code']}")
        results.append(status == 200 and result["code"] == 0)
    assert all(results), "Shipped definition detail/version grants must authorize ordinary managers"
    outsider = login("upgrade_outsider")
    for path in [str(definition), "versions/" + str(definition)]:
        denied("GET", "/api/v1/workflow/definition/" + path, outsider, code=41001)
    print("PASS: definition detail/version grants authorize the manager, not an ungranted user")


def persisted():
    state = json.loads(STATE.read_text())["workflow"]
    applicant, approver = login("upgrade_applicant"), login("upgrade_approver")
    todos = ok("GET", "/api/v1/workflow/task/todo?Current=1&Size=100", approver)["items"]
    for row in state["instances"]:
        assert ok("GET", f"/api/v1/workflow/instance/{row['id']}", applicant)["status"] == row["status"]
        assert ok("GET", f"/api/v1/workflow/instance/history/{row['id']}", applicant) == row["history"]
        if row["status"] == 1:
            assert any(t["taskId"] == row["taskId"] for t in todos)
    print("PASS: pending task, approved/rejected results and exact histories survive host restart")


def demo():
    state = json.loads(STATE.read_text())
    for account, password in [("superAdmin", ADMIN_PASSWORD), ("upgrade_manager", PASSWORD), ("upgrade_applicant", PASSWORD), ("upgrade_approver", PASSWORD)]:
        token = login(account, password)
        for path, body in [("definition/add", {"name": "Blocked"}), ("definition/publish", {"id": state["workflow"]["definition"]}),
                           ("instance/start", {"definitionId": state["workflow"]["definition"]}),
                           ("task/approve", {"taskId": state["workflow"]["instances"][-1]["taskId"]})]:
            denied("POST", "/api/v1/workflow/" + path, token, body, 41002)
    token = login("深圳专员", "Trial@123456")
    total = ok("GET", "/api/v1/biz/customer/page?Current=1&Size=1", token)["total"]
    rows = [{"index": 1, "cells": {"Name": "Demo dry run", "Contact": "Local"}}]
    assert ok("POST", "/api/v1/biz/customer/import/commit", token, {"rows": rows, "strategy": 0})["dryRun"]
    assert ok("GET", "/api/v1/biz/customer/page?Current=1&Size=1", token)["total"] == total
    assert request("GET", "/api/v1/biz/customer/export", token, raw=True)[0] == 200
    denied("POST", "/api/v1/biz/customer/add", token, {"name": "Blocked", "contact": "Local"}, 41002)
    print("PASS: demo rejects workflow writes (including superadmin), preserves CRM reads/import dry-run/export")


if __name__ == "__main__":
    {"seed": seed, "crm": crm, "workflow": workflow, "definition-rbac": definition_rbac,
     "persisted": persisted, "demo": demo}[sys.argv[1]]()
