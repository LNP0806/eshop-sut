"""
Build Postman Collections (Full Suite, CI Baseline Suite, Data-Driven Suite),
Local & CI Environments, and DDT CSV files from the audited HW06 test cases.

Single source of truth: test-cases/api{1,2,3}_*_audited.json
"""
import csv
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TC_DIR = os.path.join(ROOT, "test-cases")
POSTMAN_DIR = os.path.join(ROOT, "postman")
DATA_DIR = os.path.join(POSTMAN_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

STUDENT_ID = "23120321"

SCHEMAS_JS = r"""
const SCHEMAS = {
  message: {
    type: "object",
    required: ["message"],
    properties: { message: { type: "string", minLength: 1 } },
    additionalProperties: false
  },
  error: {
    type: "object",
    required: ["error"],
    properties: { error: { type: "string", minLength: 1 } },
    additionalProperties: false
  },
  product_created: {
    type: "object",
    required: ["message", "id"],
    properties: {
      message: { type: "string", minLength: 1 },
      id: { type: "integer", minimum: 1 }
    },
    additionalProperties: false
  },
  user_profile_strict: {
    type: "object",
    required: ["id", "name", "email", "role"],
    properties: {
      id: { type: "integer" },
      name: { type: ["string", "null"] },
      email: { type: "string" },
      role: { type: "string", enum: ["user", "admin"] },
      shipping_address: { type: ["string", "null"] },
      phone: { type: ["string", "null"] },
      login_attempts: { type: ["integer", "null"] },
      locked_until: { type: ["string", "null"] }
    },
    additionalProperties: false
  }
};
""".strip().splitlines()


def load_audited(filename: str):
    with open(os.path.join(TC_DIR, filename), "r", encoding="utf-8") as f:
        return json.load(f)


def collection_events():
    return [
        {
            "listen": "prerequest",
            "script": {
                "type": "text/javascript",
                "exec": [
                    'const sid = pm.environment.get("studentId") || pm.collectionVariables.get("studentId") || "23120321";',
                    'pm.request.headers.upsert({ key: "X-Student-Id", value: sid });',
                    'console.log("[X-Student-Id] " + sid + " | " + pm.request.method + " " + pm.request.url.toString());',
                ],
            },
        },
        {
            "listen": "test",
            "script": {
                "type": "text/javascript",
                "exec": [
                    'pm.test("Header X-Student-Id: 23120321 is attached", function () {',
                    '  pm.expect(pm.request.headers.get("X-Student-Id")).to.eql("23120321");',
                    "});",
                    'pm.test("Response time is acceptable (< 2000ms)", function () {',
                    "  pm.expect(pm.response.responseTime).to.be.below(2000);",
                    "});",
                ],
            },
        },
    ]


def collection_variables():
    return [
        {"key": "studentId", "value": STUDENT_ID},
        {
            "key": "invalidJwt",
            "value": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6OTk5LCJyb2xlIjoiYWRtaW4ifQ.INVALID_SIG_23120321",
        },
        {
            "key": "algNoneJwt",
            "value": "eyJhbGciOiJub25lIiwidHlwIjoiSldUIn0.eyJpZCI6MSwicm9sZSI6ImFkbWluIn0.",
        },
        {"key": "adminToken", "value": ""},
        {"key": "userToken", "value": ""},
        {"key": "otherUserToken", "value": ""},
        {"key": "disposableUserToken", "value": ""},
        {"key": "escalationUserToken", "value": ""},
        {"key": "escalationEmail", "value": ""},
        {"key": "order_id", "value": "1"},
        {"key": "order_b_id", "value": "2"},
        {"key": "created_id", "value": "1"},
        {"key": "prev_product_id", "value": "0"},
    ]


def auth_headers(auth_mode: str):
    if auth_mode == "user":
        return [{"key": "Authorization", "value": "Bearer {{userToken}}"}]
    if auth_mode == "admin":
        return [{"key": "Authorization", "value": "Bearer {{adminToken}}"}]
    if auth_mode == "other_user":
        return [{"key": "Authorization", "value": "Bearer {{otherUserToken}}"}]
    if auth_mode == "user_disposable":
        return [{"key": "Authorization", "value": "Bearer {{disposableUserToken}}"}]
    if auth_mode == "user_escalation":
        return [{"key": "Authorization", "value": "Bearer {{escalationUserToken}}"}]
    if auth_mode == "invalid_jwt":
        return [{"key": "Authorization", "value": "Bearer {{invalidJwt}}"}]
    if auth_mode == "alg_none_jwt":
        return [{"key": "Authorization", "value": "Bearer {{algNoneJwt}}"}]
    if auth_mode == "malformed_auth":
        return [{"key": "Authorization", "value": "{{userToken}}"}]
    return []


def make_json_request(name, method, path, headers=None, body=None, prerequest=None, test_exec=None, responses=None):
    hdrs = list(headers or [])
    req = {
        "method": method,
        "header": hdrs,
        "url": "{{baseUrl}}" + path,
    }
    if body is not None:
        hdrs.append({"key": "Content-Type", "value": "application/json"})
        raw = body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)
        req["body"] = {"mode": "raw", "raw": raw}

    events = []
    if prerequest:
        events.append({"listen": "prerequest", "script": {"type": "text/javascript", "exec": prerequest}})
    if test_exec:
        events.append({"listen": "test", "script": {"type": "text/javascript", "exec": test_exec}})

    item = {"name": name, "request": req}
    if events:
        item["event"] = events
    if responses:
        item["response"] = responses
    return item


def build_bootstrap_folder():
    items = [
        make_json_request(
            "00.1 Login Admin (admin@eshop.com)",
            "POST",
            "/api/login",
            body={"email": "admin@eshop.com", "password": "Admin123!"},
            test_exec=[
                'pm.test("Admin login succeeds (200)", function () { pm.response.to.have.status(200); });',
                "const d = pm.response.json();",
                'pm.collectionVariables.set("adminToken", d.token);',
            ],
        ),
        make_json_request(
            "00.2 Login Test User (test@eshop.com)",
            "POST",
            "/api/login",
            body={"email": "test@eshop.com", "password": "Test1234!"},
            test_exec=[
                'pm.test("User login succeeds (200)", function () { pm.response.to.have.status(200); });',
                "const d = pm.response.json();",
                'pm.collectionVariables.set("userToken", d.token);',
            ],
        ),
        make_json_request(
            "00.3 Register & Login User B (IDOR Testing)",
            "POST",
            "/api/register",
            prerequest=[
                'const ts = Date.now();',
                'pm.collectionVariables.set("otherUserEmail", "userb_" + ts + "@eshop.com");',
            ],
            body={"name": "User B IDOR", "email": "{{otherUserEmail}}", "password": "UserB123!"},
            test_exec=[
                'pm.test("User B registered (200)", function () { pm.response.to.have.status(200); });',
                "pm.sendRequest({",
                '  url: pm.environment.get("baseUrl") + "/api/login",',
                '  method: "POST",',
                '  header: { "Content-Type": "application/json", "X-Student-Id": "23120321" },',
                '  body: { mode: "raw", raw: JSON.stringify({ email: pm.collectionVariables.get("otherUserEmail"), password: "UserB123!" }) }',
                "}, function (err, res) {",
                '  if (!err && res.code === 200) pm.collectionVariables.set("otherUserToken", res.json().token);',
                "});",
            ],
        ),
        make_json_request(
            "00.4 Register & Login Disposable User (SEC-06 TC26)",
            "POST",
            "/api/register",
            prerequest=[
                'const ts = Date.now();',
                'pm.collectionVariables.set("disposableEmail", "disp_" + ts + "@eshop.com");',
            ],
            body={"name": "Disposable User", "email": "{{disposableEmail}}", "password": "Disp1234!"},
            test_exec=[
                'pm.test("Disposable user registered (200)", function () { pm.response.to.have.status(200); });',
                "pm.sendRequest({",
                '  url: pm.environment.get("baseUrl") + "/api/login",',
                '  method: "POST",',
                '  header: { "Content-Type": "application/json", "X-Student-Id": "23120321" },',
                '  body: { mode: "raw", raw: JSON.stringify({ email: pm.collectionVariables.get("disposableEmail"), password: "Disp1234!" }) }',
                "}, function (err, res) {",
                '  if (!err && res.code === 200) pm.collectionVariables.set("disposableUserToken", res.json().token);',
                "});",
            ],
        ),
        make_json_request(
            "00.5 Register & Login Escalation User (SEC-06 EXT01)",
            "POST",
            "/api/register",
            prerequest=[
                'const ts = Date.now();',
                'pm.collectionVariables.set("escalationEmail", "esc_" + ts + "@eshop.com");',
            ],
            body={"name": "Escalation Target", "email": "{{escalationEmail}}", "password": "Esc12345!"},
            test_exec=[
                'pm.test("Escalation user registered (200)", function () { pm.response.to.have.status(200); });',
                "pm.sendRequest({",
                '  url: pm.environment.get("baseUrl") + "/api/login",',
                '  method: "POST",',
                '  header: { "Content-Type": "application/json", "X-Student-Id": "23120321" },',
                '  body: { mode: "raw", raw: JSON.stringify({ email: pm.collectionVariables.get("escalationEmail"), password: "Esc12345!" }) }',
                "}, function (err, res) {",
                '  if (!err && res.code === 200) pm.collectionVariables.set("escalationUserToken", res.json().token);',
                "});",
            ],
        ),
    ]
    return {"name": "00_Setup_Auth_Bootstrap", "item": items}


def build_order_setup_prerequest(state: str):
    """Build prerequest JS that creates a fresh order and transitions it to the desired FR-10 state."""
    is_admin_owner = state == "admin_pending"
    token_var = "adminToken" if is_admin_owner else "userToken"
    total_amt = 350000 if state == "pending_integrity" else 200000
    ship_addr = "227 Nguyen Van Cu" if state == "pending_integrity" else "123 Le Loi, Q1"

    lines = [
        'const base = pm.environment.get("baseUrl");',
        f'const ownerTok = pm.collectionVariables.get("{token_var}");',
        'const adminTok = pm.collectionVariables.get("adminToken");',
        "function createOrder(amt, addr, cb) {",
        "  pm.sendRequest({",
        '    url: base + "/api/checkout",',
        '    method: "POST",',
        '    header: { "Content-Type": "application/json", "Authorization": "Bearer " + ownerTok, "X-Student-Id": "23120321" },',
        "    body: { mode: 'raw', raw: JSON.stringify({ total_amount: amt, shipping_address: addr }) }",
        "  }, function (err, res) { cb(res && res.code === 200 ? res.json().orderId : null); });",
        "}",
        "function setStatus(id, st, cb) {",
        "  pm.sendRequest({",
        '    url: base + "/api/admin/orders/" + id + "/status",',
        '    method: "PUT",',
        '    header: { "Content-Type": "application/json", "Authorization": "Bearer " + adminTok, "X-Student-Id": "23120321" },',
        "    body: { mode: 'raw', raw: JSON.stringify({ status: st }) }",
        "  }, function () { if (cb) cb(); });",
        "}",
    ]

    if state in ("pending", "admin_pending", "pending_integrity"):
        lines.append(
            f'createOrder({total_amt}, "{ship_addr}", function (id) {{ pm.collectionVariables.set("order_id", String(id)); }});'
        )
    elif state == "pending_pair":
        lines.extend([
            f'createOrder({total_amt}, "{ship_addr}", function (idA) {{',
            '  pm.collectionVariables.set("order_id", String(idA));',
            '  createOrder(250000, "Order B Address", function (idB) {',
            '    pm.collectionVariables.set("order_b_id", String(idB));',
            "  });",
            "});",
        ])
    elif state == "confirmed":
        lines.extend([
            f'createOrder({total_amt}, "{ship_addr}", function (id) {{',
            '  pm.collectionVariables.set("order_id", String(id));',
            '  setStatus(id, "confirmed");',
            "});",
        ])
    elif state == "shipping":
        lines.extend([
            f'createOrder({total_amt}, "{ship_addr}", function (id) {{',
            '  pm.collectionVariables.set("order_id", String(id));',
            '  setStatus(id, "confirmed", function () { setStatus(id, "shipping"); });',
            "});",
        ])
    elif state == "delivered":
        lines.extend([
            f'createOrder({total_amt}, "{ship_addr}", function (id) {{',
            '  pm.collectionVariables.set("order_id", String(id));',
            '  setStatus(id, "confirmed", function () {',
            '    setStatus(id, "shipping", function () { setStatus(id, "delivered"); });',
            "  });",
            "});",
        ])
    elif state == "canceled":
        lines.extend([
            f'createOrder({total_amt}, "{ship_addr}", function (id) {{',
            '  pm.collectionVariables.set("order_id", String(id));',
            '  setStatus(id, "canceled");',
            "});",
        ])
    return lines


def build_test_script(tc: dict, api_num: int):
    lines = list(SCHEMAS_JS)
    exp = tc["expected_status"]
    if isinstance(exp, list):
        lines.append(f'pm.test("{tc["id"]}: Status is in {exp}", function () {{')
        lines.append(f"  pm.expect({json.dumps(exp)}).to.include(pm.response.code);")
        lines.append("});")
    else:
        lines.append(f'pm.test("{tc["id"]}: Status is {exp}", function () {{')
        lines.append(f"  pm.response.to.have.status({exp});")
        lines.append("});")

    schema_key = tc.get("expected_schema", "none")
    if schema_key != "none" and schema_key != "user_profile_strict":
        lines.extend([
            f'pm.test("{tc["id"]}: Response Content-Type is JSON & matches {schema_key} schema", function () {{',
            '  pm.expect(pm.response.headers.get("Content-Type") || "").to.include("application/json");',
            f'  pm.response.to.have.jsonSchema(SCHEMAS["{schema_key}"]);',
            "});",
        ])

    # Special assertions for specific test cases
    if tc["id"] == "API3-TC22" or tc["id"] == "API3-TC24" or tc["id"] == "API3-TC25":
        lines.extend([
            "try {",
            "  const body = pm.response.json();",
            '  if (body && body.id) { pm.collectionVariables.set("created_id", String(body.id)); pm.collectionVariables.set("prev_product_id", String(body.id)); }',
            "} catch (e) {}",
        ])
    if tc["id"] == "API3-TC23":
        lines.extend([
            'pm.test("API3-TC23: Sequential product id strictly increments", function () {',
            "  const body = pm.response.json();",
            '  const prev = parseInt(pm.collectionVariables.get("prev_product_id") || "0", 10);',
            "  pm.expect(body.id).to.be.above(prev);",
            '  pm.collectionVariables.set("prev_product_id", String(body.id));',
            "});",
        ])
    if tc.get("assert_not_id") is not None:
        lines.extend([
            f'pm.test("{tc["id"]}: Returned id must not equal client-injected id {tc["assert_not_id"]}", function () {{',
            "  const body = pm.response.json();",
            f'  pm.expect(body.id).to.not.eql({tc["assert_not_id"]});',
            "});",
        ])
    if tc["id"] == "API1-EXT01":
        # Chained privilege escalation proof: re-login & assert role !== 'admin'
        lines.extend([
            "pm.sendRequest({",
            '  url: pm.environment.get("baseUrl") + "/api/login",',
            '  method: "POST",',
            '  header: { "Content-Type": "application/json", "X-Student-Id": "23120321" },',
            '  body: { mode: "raw", raw: JSON.stringify({ email: pm.collectionVariables.get("escalationEmail"), password: "Esc12345!" }) }',
            "}, function (err, res) {",
            '  pm.test("API1-EXT01: Re-login MUST NOT return escalated admin role (SEC-06)", function () {',
            "    pm.expect(err).to.be.null;",
            '    pm.expect(res.json().user.role).to.eql("user");',
            "  });",
            "});",
        ])

    vf = tc.get("verify_followup")
    if vf:
        vf_auth = vf.get("auth_mode", tc.get("auth_mode", "user"))
        tok_map = {
            "user": "userToken",
            "admin": "adminToken",
            "other_user": "otherUserToken",
            "user_disposable": "disposableUserToken",
            "user_escalation": "escalationUserToken",
        }
        tok_var = tok_map.get(vf_auth, "userToken")
        vf_path = vf["path"]
        # Replace {{order_id}}, {{order_b_id}}, {{created_id}} dynamically at runtime
        lines.extend([
            f'let vfPath = "{vf_path}";',
            'vfPath = vfPath.replace("{{order_id}}", pm.collectionVariables.get("order_id") || "");',
            'vfPath = vfPath.replace("{{order_b_id}}", pm.collectionVariables.get("order_b_id") || "");',
            'vfPath = vfPath.replace("{{created_id}}", pm.collectionVariables.get("created_id") || "");',
            "pm.sendRequest({",
            '  url: pm.environment.get("baseUrl") + vfPath,',
            f'  method: "{vf["method"]}",',
            f'  header: {{ "Authorization": "Bearer " + pm.collectionVariables.get("{tok_var}"), "X-Student-Id": "23120321" }}',
            "}, function (err, res) {",
        ])
        if "assert_field" in vf:
            val_json = json.dumps(vf["assert_equals"], ensure_ascii=False)
            lines.extend([
                f'  pm.test("{tc["id"]} [Follow-up Verify]: {vf["assert_field"]} equals {vf["assert_equals"]}", function () {{',
                "    pm.expect(err).to.be.null;",
                f'    pm.expect(res.json()["{vf["assert_field"]}"]).to.eql({val_json});',
                "  });",
            ])
        if "assert_no_fields" in vf:
            for fld in vf["assert_no_fields"]:
                lines.extend([
                    f'  pm.test("{tc["id"]} [Follow-up SEC-01]: GET /api/users/me must NOT expose {fld}", function () {{',
                    "    pm.expect(err).to.be.null;",
                    f'    pm.expect(res.json()).to.not.have.property("{fld}");',
                    "  });",
                ])
        if "assert_not_null" in vf:
            for fld in vf["assert_not_null"]:
                lines.extend([
                    f'  pm.test("{tc["id"]} [Follow-up State]: {fld} must NOT be overwritten to null", function () {{',
                    "    pm.expect(err).to.be.null;",
                    f'    pm.expect(res.json()["{fld}"]).to.not.be.null;',
                    "  });",
                ])
        if "assert_array_min_length" in vf:
            lines.extend([
                f'  pm.test("{tc["id"]} [Follow-up Verify]: array length >= {vf["assert_array_min_length"]}", function () {{',
                "    pm.expect(err).to.be.null;",
                f'    pm.expect(res.json().length).to.be.at.least({vf["assert_array_min_length"]});',
                "  });",
            ])
        if "assert_type" in vf:
            fld = vf["assert_type"]["field"]
            tp = vf["assert_type"]["type"]
            lines.extend([
                f'  pm.test("{tc["id"]} [Follow-up Schema]: {fld} must be {tp} even on even product ID", function () {{',
                "    pm.expect(err).to.be.null;",
                f'    pm.expect(typeof res.json()["{fld}"]).to.eql("{tp}");',
                "  });",
            ])
        lines.append("});")

    return lines


def build_tc_item(tc: dict, api_num: int):
    if api_num == 1:
        method = tc.get("custom_method", "PUT")
        path = tc.get("custom_path", "/api/users/me")
    elif api_num == 2:
        method = tc.get("http_method_override") or tc.get("custom_method") or "PUT"
        if tc.get("custom_path"):
            path = tc["custom_path"]
        else:
            path = f"/api/orders/{tc['path_param']}/cancel"
    else:
        method = tc.get("custom_method", "POST")
        path = tc.get("custom_path", "/api/products")

    prerequest = None
    if api_num == 2 and tc.get("order_setup_state"):
        prerequest = build_order_setup_prerequest(tc["order_setup_state"])
    elif tc["id"] == "API1-EXT03":
        # Ensure phone & shipping_address are non-null before partial PUT
        prerequest = [
            "pm.sendRequest({",
            '  url: pm.environment.get("baseUrl") + "/api/users/me",',
            '  method: "PUT",',
            '  header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.collectionVariables.get("userToken"), "X-Student-Id": "23120321" },',
            '  body: { mode: "raw", raw: JSON.stringify({ name: "Before Partial", shipping_address: "123 Le Loi", phone: "0912345678" }) }',
            "}, function () {});",
        ]
    elif tc["id"] == "API3-EXT02":
        # Create a product as admin first so user can try DELETE on it
        prerequest = [
            "pm.sendRequest({",
            '  url: pm.environment.get("baseUrl") + "/api/products",',
            '  method: "POST",',
            '  header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.collectionVariables.get("adminToken"), "X-Student-Id": "23120321" },',
            '  body: { mode: "raw", raw: JSON.stringify({ name: "Protected Admin Product", price: 100000, description: "Do not delete", imageUrl: "", category_id: 1 }) }',
            "}, function (err, res) { if (!err && res.code === 200) pm.collectionVariables.set('created_id', String(res.json().id)); });",
        ]

    # Attach Mock Server example responses on the primary happy-path & error test cases
    mock_responses = None
    if tc["id"] == "API1-TC01":
        mock_responses = [
            {
                "name": "Mock 200 - Profile Updated",
                "status": "OK",
                "code": 200,
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": json.dumps({"message": "Profile updated"}),
            }
        ]
    elif tc["id"] == "API2-TC01":
        mock_responses = [
            {
                "name": "Mock 200 - Order Canceled",
                "status": "OK",
                "code": 200,
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": json.dumps({"message": "Order canceled successfully"}),
            }
        ]
    elif tc["id"] == "API3-TC01":
        mock_responses = [
            {
                "name": "Mock 200 - Product Created",
                "status": "OK",
                "code": 200,
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": json.dumps({"message": "Product created", "id": 101}),
            }
        ]

    return make_json_request(
        name=f"{tc['id']} | [{tc['category']}] {tc['title']}",
        method=method,
        path=path,
        headers=auth_headers(tc.get("auth_mode", "none")),
        body=tc.get("request_body"),
        prerequest=prerequest,
        test_exec=build_test_script(tc, api_num),
        responses=mock_responses,
    )


def build_collections():
    api1 = load_audited("api1_users_me_audited.json")
    api2 = load_audited("api2_orders_cancel_audited.json")
    api3 = load_audited("api3_products_create_audited.json")

    # Verify audit counts match reality
    for label, data in [("API1", api1), ("API2", api2), ("API3", api3)]:
        tcs = data["test_cases"]
        counts = {
            "ai_generated": sum(1 for t in tcs if t["source"] == "AI-Generated"),
            "valid": sum(1 for t in tcs if t["audit_status"] == "VALID"),
            "invalid": sum(1 for t in tcs if t["audit_status"] == "INVALID"),
            "incomplete": sum(1 for t in tcs if t["audit_status"] == "INCOMPLETE"),
            "human_extended": sum(1 for t in tcs if t["source"] == "Human-Extended"),
            "total_final": len(tcs),
        }
        assert counts == data["summary"], f"{label} summary mismatch: {counts} vs {data['summary']}"
        print(f"[VERIFIED] {label}: {counts}")

    # Cleanup item after API 1 so test@eshop.com profile is tidy
    api1_cleanup = make_json_request(
        "API1-CLEANUP | Restore test@eshop.com clean profile",
        "PUT",
        "/api/users/me",
        headers=auth_headers("user"),
        body={"name": "Test User", "shipping_address": "123 Le Loi, Q1", "phone": "0912345678"},
        test_exec=['pm.test("Cleanup profile restored", function () { pm.response.to.have.status(200); });'],
    )

    # 1. FULL SUITE (all 126 test cases with strict SRS expectations)
    full_collection = {
        "info": {
            "name": "23120321_EShop_HW06_Full_API_Test_Suite",
            "description": "HW06 API Testing Full Suite (126 test cases across PUT /api/users/me, PUT /api/orders/:id/cancel, POST /api/products). Strict SRS assertions expose genuine SUT bugs.",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "event": collection_events(),
        "variable": collection_variables(),
        "item": [
            build_bootstrap_folder(),
            {
                "name": "01_PoolA_PUT_users_me (42 TCs)",
                "item": [build_tc_item(tc, 1) for tc in api1["test_cases"]] + [api1_cleanup],
            },
            {
                "name": "02_PoolB_PUT_orders_cancel (42 TCs)",
                "item": [build_tc_item(tc, 2) for tc in api2["test_cases"]],
            },
            {
                "name": "03_PoolC_POST_products (42 TCs)",
                "item": [build_tc_item(tc, 3) for tc in api3["test_cases"]],
            },
        ],
    }

    with open(os.path.join(POSTMAN_DIR, "23120321_EShop_HW06.postman_collection.json"), "w", encoding="utf-8") as f:
        json.dump(full_collection, f, indent=2, ensure_ascii=False)

    # 2. CI REGRESSION BASELINE SUITE (all passing contract tests on current SUT)
    ci_api1 = [tc for tc in api1["test_cases"] if tc.get("in_ci_baseline")]
    ci_api2 = [tc for tc in api2["test_cases"] if tc.get("in_ci_baseline")]
    ci_api3 = [tc for tc in api3["test_cases"] if tc.get("in_ci_baseline")]
    print(f"[CI BASELINE] API1={len(ci_api1)}, API2={len(ci_api2)}, API3={len(ci_api3)}, Total={len(ci_api1)+len(ci_api2)+len(ci_api3)}")

    ci_collection = {
        "info": {
            "name": "23120321_EShop_HW06_CI_Regression_Suite",
            "description": "Automated CI/CD Regression Suite for GitHub Actions (passing contract & security baseline across Pool A, B, C).",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "event": collection_events(),
        "variable": collection_variables(),
        "item": [
            build_bootstrap_folder(),
            {
                "name": f"01_CI_PoolA_PUT_users_me ({len(ci_api1)} TCs)",
                "item": [build_tc_item(tc, 1) for tc in ci_api1] + [api1_cleanup],
            },
            {
                "name": f"02_CI_PoolB_PUT_orders_cancel ({len(ci_api2)} TCs)",
                "item": [build_tc_item(tc, 2) for tc in ci_api2],
            },
            {
                "name": f"03_CI_PoolC_POST_products ({len(ci_api3)} TCs)",
                "item": [build_tc_item(tc, 3) for tc in ci_api3],
            },
        ],
    }

    with open(os.path.join(POSTMAN_DIR, "23120321_EShop_HW06_CI.postman_collection.json"), "w", encoding="utf-8") as f:
        json.dump(ci_collection, f, indent=2, ensure_ascii=False)

    # 3. DATA-DRIVEN TESTING COLLECTION + CSV DATA FILES
    ddt_collection = {
        "info": {
            "name": "23120321_EShop_HW06_DataDriven_Suite",
            "description": "Data-Driven Testing (Collection Runner / Newman -d CSV) demonstrating Postman parameterized runs for all 3 APIs.",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "event": collection_events(),
        "variable": collection_variables(),
        "item": [
            {
                "name": "API1_DDT_UsersMe",
                "item": [
                    make_json_request(
                        "DDT Login User",
                        "POST",
                        "/api/login",
                        body={"email": "test@eshop.com", "password": "Test1234!"},
                        test_exec=['pm.collectionVariables.set("userToken", pm.response.json().token);'],
                    ),
                    make_json_request(
                        "DDT PUT /api/users/me - {{case_id}}",
                        "PUT",
                        "/api/users/me",
                        headers=[{"key": "Authorization", "value": "Bearer {{userToken}}"}],
                        body={"name": "{{name}}", "shipping_address": "{{shipping_address}}", "phone": "{{phone}}"},
                        test_exec=[
                            'const exp = parseInt(pm.iterationData.get("expected_status"), 10);',
                            'pm.test("DDT " + pm.iterationData.get("case_id") + " expects HTTP " + exp, function () {',
                            "  pm.response.to.have.status(exp);",
                            "});",
                        ],
                    ),
                ],
            },
            {
                "name": "API2_DDT_OrdersCancel",
                "item": [
                    make_json_request(
                        "DDT Login User",
                        "POST",
                        "/api/login",
                        body={"email": "test@eshop.com", "password": "Test1234!"},
                        test_exec=['pm.collectionVariables.set("userToken", pm.response.json().token);'],
                    ),
                    make_json_request(
                        "DDT PUT /api/orders/{{order_id}}/cancel - {{case_id}}",
                        "PUT",
                        "/api/orders/{{order_id}}/cancel",
                        headers=[{"key": "Authorization", "value": "Bearer {{userToken}}"}],
                        body={},
                        test_exec=[
                            'const exp = parseInt(pm.iterationData.get("expected_status"), 10);',
                            'pm.test("DDT " + pm.iterationData.get("case_id") + " expects HTTP " + exp, function () {',
                            "  pm.response.to.have.status(exp);",
                            "});",
                        ],
                    ),
                ],
            },
            {
                "name": "API3_DDT_ProductsCreate",
                "item": [
                    make_json_request(
                        "DDT Login Admin",
                        "POST",
                        "/api/login",
                        body={"email": "admin@eshop.com", "password": "Admin123!"},
                        test_exec=['pm.collectionVariables.set("adminToken", pm.response.json().token);'],
                    ),
                    make_json_request(
                        "DDT POST /api/products - {{case_id}}",
                        "POST",
                        "/api/products",
                        headers=[{"key": "Authorization", "value": "Bearer {{adminToken}}"}],
                        body='{"name": "{{name}}", "price": {{price}}, "description": "{{description}}", "imageUrl": "", "category_id": {{category_id}}}',
                        test_exec=[
                            'const exp = parseInt(pm.iterationData.get("expected_status"), 10);',
                            'pm.test("DDT " + pm.iterationData.get("case_id") + " expects HTTP " + exp, function () {',
                            "  pm.response.to.have.status(exp);",
                            "});",
                        ],
                    ),
                ],
            },
        ],
    }

    with open(os.path.join(POSTMAN_DIR, "23120321_EShop_HW06_DDT.postman_collection.json"), "w", encoding="utf-8") as f:
        json.dump(ddt_collection, f, indent=2, ensure_ascii=False)

    # Write DDT CSV files
    with open(os.path.join(DATA_DIR, "api1_users_me_ddt.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["case_id", "name", "shipping_address", "phone", "expected_status"])
        w.writerows([
            ["DDT-A1-01", "Nguyen Van An", "123 Le Loi Q1", "0912345678", 200],
            ["DDT-A1-02", "Tran Thi Binh", "45 Nguyen Hue Q1", "02812345678", 200],
            ["DDT-A1-03", "Le Van Cuong", "77 Hai Ba Trung", "091234567", 400],
            ["DDT-A1-04", "Pham Minh Duc", "88 Vo Van Tan", "1912345678", 400],
            ["DDT-A1-05", "Hoang Thu Ha", "99 Pasteur", "09123abcde", 400],
        ])

    with open(os.path.join(DATA_DIR, "api2_orders_cancel_ddt.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["case_id", "order_id", "expected_status"])
        w.writerows([
            ["DDT-A2-01", "999999", 404],
            ["DDT-A2-02", "0", 404],
            ["DDT-A2-03", "-1", 404],
            ["DDT-A2-04", "abc", 404],
            ["DDT-A2-05", "1.5", 404],
            ["DDT-A2-06", "null", 404],
        ])

    with open(os.path.join(DATA_DIR, "api3_products_create_ddt.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["case_id", "name", "price", "description", "category_id", "expected_status"])
        w.writerows([
            ["DDT-A3-01", "DDT Valid Phone", 15000000, "Valid item", 1, 200],
            ["DDT-A3-02", "DDT Min Price", 1, "Lower positive bound", 2, 200],
            ["DDT-A3-03", "DDT Zero Price", 0, "Invalid zero price", 3, 400],
            ["DDT-A3-04", "DDT Negative Price", -50000, "Invalid negative", 1, 400],
            ["DDT-A3-05", "DDT Invalid Cat", 200000, "Non-existent category", 9999, 400],
        ])

    # 4. Local & CI Environments
    for env_name, base_url, fname in [
        ("EShop Local (localhost:3000)", "http://localhost:3000", "23120321_EShop_Local.postman_environment.json"),
        ("EShop CI (127.0.0.1:3000)", "http://127.0.0.1:3000", "23120321_EShop_CI.postman_environment.json"),
    ]:
        env_obj = {
            "name": env_name,
            "values": [
                {"key": "baseUrl", "value": base_url, "type": "default", "enabled": True},
                {"key": "studentId", "value": STUDENT_ID, "type": "default", "enabled": True},
            ],
            "_postman_variable_scope": "environment",
        }
        with open(os.path.join(POSTMAN_DIR, fname), "w", encoding="utf-8") as f:
            json.dump(env_obj, f, indent=2, ensure_ascii=False)

    print("[DONE] Generated Postman collections, environments, and DDT CSVs successfully.")


if __name__ == "__main__":
    build_collections()
