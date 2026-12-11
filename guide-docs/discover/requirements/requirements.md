# Requirements: Module 5 - Signed Links and "First Click Wins"

## Goal
Enable managers to approve or reject expense claims through secure, time-limited links that cannot be forged and that record only the first decision, even if the manager clicks multiple times or clicks both Approve and Reject.

## Functional Requirements

### FR1: Token creation and structure
**Requirement:** The `make_token()` function creates a token with the structure `claim_id.decision.expiry.signature`, where the signature is HMAC-SHA256 (as 64 lowercase hexadecimal characters) of the first three parts joined by dots, computed with the secret key.

**Test:** The test `test_a_good_link_works` verifies that make_token creates a properly structured token, and `test_the_signature_is_hmac_sha256_in_hex` confirms the signature algorithm and format with a known expected value.

### FR2: Signature generation
**Requirement:** The `sign()` function takes a payload string and a key, encodes the payload as UTF-8, computes HMAC-SHA256, and returns the signature as 64 lowercase hexadecimal characters.

**Test:** The test `test_the_signature_is_hmac_sha256_in_hex` verifies the exact signature output for a known input, confirms different inputs produce different signatures, and validates that all characters are lowercase hex.

### FR3: Valid token acceptance
**Requirement:** The `check_token()` function validates the token structure (claim_id matching pattern EXP-digits, decision being "approve" or "reject", expiry being 1-12 digits, signature being 64 hex characters), verifies the signature matches using `hmac.compare_digest()`, and checks that the current time is before the expiry. It returns `("ok", claim_id, decision)` for a valid, non-expired token.

**Test:** The test `test_a_good_link_works` confirms a properly signed, non-expired token returns "ok" with the correct claim_id and decision.

### FR4: Invalid token rejection
**Requirement:** The `check_token()` function returns `("invalid", "", "")` for any token with the wrong structure, a modified claim_id/decision/expiry, an incorrect signature, a signature made with a different key, or malformed input (empty string, wrong number of parts, non-hex signature).

**Test:** Tests `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, and `test_a_badly_formed_token_is_refused` verify that any alteration or malformation results in "invalid".

### FR5: Expired token rejection
**Requirement:** The `check_token()` function returns `("expired", claim_id, decision)` when the current time is at or after the expiry timestamp (now >= expires_at).

**Test:** The test `test_an_expired_link_is_refused` verifies that tokens with expiry at NOW or before NOW are marked "expired".

### FR6: First-click-wins decision recording
**Requirement:** The `record_decision()` function uses a single guarded UPDATE statement with WHERE clause `claim_id = ? AND status = 'manager_review'` to set the status to the new_status and decided_by to 'manager'. It returns True if the UPDATE changed one row (first click), or False if it changed zero rows (already decided or not waiting).

**Test:** Tests `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, and `test_a_claim_that_is_not_waiting_is_never_changed` verify the guarded UPDATE behavior and return values.

## Guardrails

### G1: Timing-safe signature comparison
**What must never happen:** An attacker must never be able to learn how much of a forged signature is correct by measuring how long the comparison takes.

**How code enforces it:** The `check_token()` function uses `hmac.compare_digest()` instead of `==` to compare signatures. The `compare_digest()` function takes constant time regardless of where the mismatch occurs, preventing timing attacks.

**Test:** Code review of `check_token()` confirms `hmac.compare_digest()` is used. The locked test expectations require this implementation.

### G2: No race condition in decision recording
**What must never happen:** Two clicks at the same instant must never both record a decision, potentially causing inconsistent state or overwriting the first decision.

**How code enforces it:** The `record_decision()` function performs one atomic UPDATE with the WHERE clause checking `status = 'manager_review'`. The database ensures only one UPDATE can change a row from 'manager_review' to something else. No separate read is performed, so there is no time window between checking and writing.

**Test:** Test `test_a_second_click_changes_nothing` verifies that a second call to record_decision returns False and leaves the status unchanged. The code structure (single UPDATE, no commit) allows the caller to run the function inside a transaction.

### G3: No transaction commit in record_decision
**What must never happen:** The `record_decision()` function must never commit the transaction, as this would prevent the caller from rolling back if other operations in the same transaction fail.

**How code enforces it:** The function performs only the UPDATE statement and returns. It does not call `conn.commit()`. The caller (approvals.py) manages the transaction boundaries.

**Test:** Code review and integration testing with `uv run approvals.py decide` confirms that approvals.py controls the transaction and can commit or rollback as needed.

### G4: Key confidentiality
**What must never happen:** The secret key from `data/approval.key` must never be printed, logged, displayed in a web page, or committed to version control.

**How code enforces it:** The four functions in `links.py` receive the key as a parameter and use it only for cryptographic operations. They never print or log it. The file `data/approval.key` is already in `.gitignore`.

**Test:** Code review of links.py confirms no print or log statements involving the key. The Finish checklist includes a grep command to verify no keys are staged for commit.
