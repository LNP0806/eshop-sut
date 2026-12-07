# Human Audit Checklist — `POST /api/products`

- **Generated Cases:** 44 (Target ≥ 35)
- **Action Required:** Review every row below, assign `VALID` / `INVALID` / `INCOMPLETE`, fix errors, and add ≥ 5 Human-Extended cases.

## Mandatory Blind-Spot Checks (What AI Commonly Misses)
1. Cross-endpoint persistence & readback schema (e.g., `GET` exposing plaintext `password` or even-ID `price` string coercion).
2. Multi-step privilege escalation chain (`PUT role` -> re-login -> Admin endpoint).
3. Vague API spec vs strict SRS contradictions (e.g., FR-10 `shipping` cancelation rule).
4. Partial payload `NULL` overwrite in SQLite/Express.
5. SQLite missing Foreign Key enforcement (`PRAGMA foreign_keys = OFF`) and paired search SQLi.

| ID | Category | Technique | Expected Status | Audit Label (VALID/INVALID/INCOMPLETE) | Auditor Notes |
| :--- | :--- | :--- | :---: | :---: | :--- |
| GEN-TC01 | Domain Partition | EP - Happy Path | 200 | PENDING | |
| GEN-TC02 | Domain Partition | BVA - name minLength | 200 | PENDING | |
| GEN-TC03 | Domain Partition | EP - name empty | 400 | PENDING | |
| GEN-TC04 | Domain Partition | EP - name whitespace | 400 | PENDING | |
| GEN-TC05 | Domain Partition | BVA - name maxLength | 200 | PENDING | |
| GEN-TC06 | Domain Partition | BVA - name overflow | 400 | PENDING | |
| GEN-TC07 | Domain Partition | EP - name UTF-8 | 200 | PENDING | |
| GEN-TC08 | Domain Partition | Type - name non-string | 400 | PENDING | |
| GEN-TC09 | Domain Partition | Missing required name | 400 | PENDING | |
| GEN-TC10 | Domain Partition | BVA - price lower valid | 200 | PENDING | |
| GEN-TC11 | Domain Partition | BVA - price zero | 400 | PENDING | |
| GEN-TC12 | Domain Partition | BVA - price negative | 400 | PENDING | |
| GEN-TC13 | Domain Partition | EP - price large negative | 400 | PENDING | |
| GEN-TC14 | Domain Partition | Type - price string | 400 | PENDING | |
| GEN-TC15 | Domain Partition | Type - price null | 400 | PENDING | |
| GEN-TC16 | Domain Partition | Missing required price | 400 | PENDING | |
| GEN-TC17 | Domain Partition | EP - description UTF-8 | 200 | PENDING | |
| GEN-TC18 | Domain Partition | Type - description non-string | 400 | PENDING | |
| GEN-TC19 | Domain Partition | EP - imageUrl UTF-8 | 200 | PENDING | |
| GEN-TC20 | Domain Partition | Type - imageUrl non-string | 400 | PENDING | |
| GEN-TC21 | Domain Partition | BVA - category_id lower valid | 200 | PENDING | |
| GEN-TC22 | Domain Partition | BVA - category_id zero | 400 | PENDING | |
| GEN-TC23 | Domain Partition | BVA - category_id negative | 400 | PENDING | |
| GEN-TC24 | Domain Partition | EP - category_id large negative | 400 | PENDING | |
| GEN-TC25 | Domain Partition | Type - category_id string | 400 | PENDING | |
| GEN-TC26 | Domain Partition | Type - category_id null | 400 | PENDING | |
| GEN-TC27 | Domain Partition | FK - non-existent category_id | 400 | PENDING | |
| GEN-TC28 | Domain Partition | Missing required category_id | 400 | PENDING | |
| GEN-TC29 | Domain Partition | Empty JSON {} | 400 | PENDING | |
| GEN-TC30 | State Transition | Persistence - Create/Update Readback | 200 | PENDING | |
| GEN-TC31 | State Transition | Sequential Mutation | 200 | PENDING | |
| GEN-TC32 | Security | SEC-02 Missing JWT | 401 | PENDING | |
| GEN-TC33 | Security | SEC-02 Invalid JWT | 403 | PENDING | |
| GEN-TC34 | Security | SEC-02 Malformed Auth Header | 401 | PENDING | |
| GEN-TC35 | Security | SEC-02 Forged alg:none JWT | 403 | PENDING | |
| GEN-TC36 | Security | SEC-03 Role Escalation (Normal User) | 403 | PENDING | |
| GEN-TC37 | Security | SEC-06 Mass Assignment | 200 | PENDING | |
| GEN-TC38 | Security | SEC-05 SQLi in name | 200 | PENDING | |
| GEN-TC39 | Security | SEC-04 XSS script in name | 400 | PENDING | |
| GEN-TC40 | Security | SEC-04 XSS img in name | 400 | PENDING | |
| GEN-TC41 | Security | SEC-04 javascript: URI | 400 | PENDING | |
| GEN-TC42 | Schema Validation | JSON Schema - Success | 200 | PENDING | |
| GEN-TC43 | Schema Validation | JSON Schema - Auth Error | 401 | PENDING | |
| GEN-TC44 | Schema Validation | Malformed JSON Body | 400 | PENDING | |
