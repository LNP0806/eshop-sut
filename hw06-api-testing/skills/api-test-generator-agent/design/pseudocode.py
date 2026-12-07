"""
Pseudocode — AI-Driven API Test Generator for EShop SUT (Bloom-AI G9.5 Create)
Author: Lâm Nhật Phong (MSSV: 23120321)

This file documents the formal modular design & pseudocode of the
5-stage AI-driven API Test Generator (spec -> test cases -> audit -> Postman/Newman).
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class EndpointSpec:
    method: str                          # GET | POST | PUT | DELETE
    path: str                            # e.g. "/api/products"
    requires_auth: bool                  # SEC-02
    admin_only: bool                     # SEC-03 / FR-12
    path_params: List[Dict[str, Any]]    # id, constraints
    body_schema: Dict[str, Any]          # properties, required, bounds, patterns
    state_machine: Optional[Dict[str, List[str]]] = None  # FR-10 transitions
    response_schemas: Dict[int, Dict[str, Any]] = field(default_factory=dict)


@dataclass
class GeneratedTestCase:
    id: str
    category: str                        # Domain Partition | State Transition | Security | Schema Validation
    technique: str
    title: str
    auth_mode: str
    path_override: Optional[str]
    request_body: Any
    expected_status: int
    expected_schema: str
    audit_status: str = "PENDING_HUMAN_REVIEW"


# =============================================================================
# STAGE 1: SPEC INGESTION & NORMALIZATION
# =============================================================================
def parse_api_specification(spec_path: str, target_endpoint: str) -> EndpointSpec:
    """
    Input : OpenAPI 3.0 YAML/JSON (or Markdown spec + SRS rules) and "METHOD /path"
    Output: Normalized EndpointSpec with extracted parameter bounds, security, and schemas
    """
    raw_spec = load_yaml_or_markdown(spec_path)
    method, path = split_method_and_path(target_endpoint)
    operation = raw_spec["paths"][path][method.lower()]

    return EndpointSpec(
        method=method,
        path=path,
        requires_auth=bool(operation.get("security")),
        admin_only=("admin" in operation.get("summary", "").lower()
                    or "admin" in operation.get("description", "").lower()),
        path_params=extract_path_parameters(operation),
        body_schema=resolve_schema_refs(operation.get("requestBody"), raw_spec),
        state_machine=detect_state_machine_rules(operation, raw_spec),
        response_schemas=extract_response_schemas(operation, raw_spec),
    )


# =============================================================================
# STAGE 2: DOMAIN PARTITION & BOUNDARY VALUE EXTRACTOR (EP + BVA)
# =============================================================================
def generate_domain_partition_cases(spec: EndpointSpec) -> List[GeneratedTestCase]:
    """
    For EVERY parameter in path_params and body_schema:
      - Generate valid equivalence class (happy path + boundaries)
      - Generate invalid boundaries (below min, above max, empty, whitespace, null, wrong type)
      - Generate missing required fields and empty body {}
    """
    cases = []
    valid_payload = build_valid_baseline_payload(spec.body_schema)
    cases.append(make_case("Domain Partition", "EP - Happy Path", valid_payload, expected_status=200))

    for param_name, rules in spec.body_schema.get("properties", {}).items():
        if rules["type"] == "string":
            if "minLength" in rules:
                cases.append(mutate_field(valid_payload, param_name, "A" * rules["minLength"], 200))
                cases.append(mutate_field(valid_payload, param_name, "", 400))
                cases.append(mutate_field(valid_payload, param_name, "   ", 400))
            if "maxLength" in rules:
                cases.append(mutate_field(valid_payload, param_name, "P" * rules["maxLength"], 200))
                cases.append(mutate_field(valid_payload, param_name, "Q" * (rules["maxLength"] + 1), 400))
            if "pattern" in rules:
                cases.extend(generate_regex_valid_and_invalid_samples(valid_payload, param_name, rules["pattern"]))
            cases.append(mutate_field(valid_payload, param_name, 12345, 400))  # wrong type

        elif rules["type"] in ("number", "integer"):
            if "exclusiveMinimum" in rules:
                lo = rules["exclusiveMinimum"]
                cases.append(mutate_field(valid_payload, param_name, lo + 1, 200))
                cases.append(mutate_field(valid_payload, param_name, lo, 400))
                cases.append(mutate_field(valid_payload, param_name, lo - 1, 400))
            cases.append(mutate_field(valid_payload, param_name, "abc", 400))
            cases.append(mutate_field(valid_payload, param_name, None, 400))

        if param_name in spec.body_schema.get("required", []):
            cases.append(remove_field(valid_payload, param_name, expected_status=400))

    for p in spec.path_params:
        for invalid_val in ["999999", "0", "-1", "abc", "1.5", "null", "undefined"]:
            cases.append(make_path_case(spec, invalid_val, expected_status=404))

    return cases


# =============================================================================
# STAGE 3: STATE TRANSITION GENERATOR (FR-10 / PERSISTENCE)
# =============================================================================
def generate_state_transition_cases(spec: EndpointSpec) -> List[GeneratedTestCase]:
    """
    If endpoint mutates a state machine (e.g., FR-10 Order lifecycle):
      - Generate valid transitions (pending->canceled, confirmed->canceled)
      - Generate forbidden transitions (shipping->canceled for user)
      - Generate terminal/final-state immutability checks (delivered, canceled)
    Else:
      - Generate persistence readback, idempotency, and sequential creation cases
    """
    cases = []
    if spec.state_machine:
        for src_state, allowed_targets in spec.state_machine["allowed"].items():
            cases.append(make_state_case(src_state, expected_status=200, verify_db="canceled"))
        for forbidden_state in spec.state_machine["forbidden"]:
            cases.append(make_state_case(forbidden_state, expected_status=400, verify_db=forbidden_state))
    else:
        cases.append(make_persistence_readback_case(spec))
        cases.append(make_idempotency_or_sequential_case(spec))
    return cases


# =============================================================================
# STAGE 4: SECURITY RULE MAPPER (SEC-01..SEC-07 + OWASP API TOP 10)
# =============================================================================
def generate_security_cases(spec: EndpointSpec) -> List[GeneratedTestCase]:
    """
    Map EShop security requirements SEC-01..SEC-07 automatically:
      - SEC-02: Missing JWT (401), Invalid JWT (403), Malformed Auth (401), alg:none JWT (403)
      - SEC-03: Non-admin JWT on admin endpoint (403)
      - SEC-04: Stored XSS (<script>, <img onerror>, javascript:)
      - SEC-05: SQL Injection (' OR '1'='1, DROP TABLE, UNION SELECT)
      - SEC-06: Mass assignment (inject role='admin', id=1)
      - IDOR  : Cross-user access with User B token
    """
    cases = []
    if spec.requires_auth:
        cases.extend([
            make_auth_case(spec, auth_mode="none", expected_status=401),
            make_auth_case(spec, auth_mode="invalid_jwt", expected_status=403),
            make_auth_case(spec, auth_mode="malformed_auth", expected_status=401),
            make_auth_case(spec, auth_mode="alg_none_jwt", expected_status=403),
        ])
    if spec.admin_only:
        cases.append(make_auth_case(spec, auth_mode="user", expected_status=403))
    if spec.path_params:
        cases.append(make_idor_case(spec, auth_mode="other_user", expected_status=404))
    cases.extend(make_mass_assignment_cases(spec))
    cases.extend(make_sqli_and_xss_cases(spec))
    return cases


# =============================================================================
# STAGE 5: SCHEMA VALIDATION + POSTMAN SYNTHESIS + HUMAN AUDIT GATE
# =============================================================================
def run_api_test_generator(spec_path: str, endpoint: str, student_id: str, out_dir: str):
    spec = parse_api_specification(spec_path, endpoint)

    # Step 1: Step-by-step AI generation (4 distinct passes, never a single generic prompt)
    all_cases = []
    all_cases.extend(generate_domain_partition_cases(spec))
    all_cases.extend(generate_state_transition_cases(spec))
    all_cases.extend(generate_security_cases(spec))
    all_cases.extend(generate_schema_validation_cases(spec))

    # Step 2: Deduplicate & ensure minimum coverage threshold (>= 35 TCs)
    all_cases = deduplicate_cases(all_cases)
    assert len(all_cases) >= 35, f"Insufficient coverage: {len(all_cases)} < 35"

    # Step 3: Export raw AI output + Human Audit checklist (VALID / INVALID / INCOMPLETE)
    export_json(f"{out_dir}/generated_test_cases.json", all_cases)
    export_human_audit_checklist(f"{out_dir}/audit_checklist.md", all_cases, spec)

    # Step 4: Synthesize Postman v2.1 Collection with mandatory X-Student-Id header & Ajv schema checks
    collection = compile_to_postman_v21(
        cases=all_cases,
        spec=spec,
        prerequest_header=("X-Student-Id", student_id),
        enable_json_schema_assertions=True,
    )
    export_json(f"{out_dir}/generated_collection.postman_collection.json", collection)

    # Step 5: Mandatory Human-in-the-Loop Gate (cannot skip)
    print("[HUMAN AUDIT REQUIRED] Review audit_checklist.md, fix INVALID/INCOMPLETE cases, "
          "and add >= 5 human-extended cases before executing Newman.")
