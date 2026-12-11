# Requirement Verification Questions: Module 5

## Question 1: Token expiry boundary condition
When checking if a token is expired, should a token whose expiry timestamp equals the current time (now == expires_at) be considered expired or still valid?

**A.** Expired (now >= expires_at means expired) — **Recommended**  
**B.** Still valid (only now > expires_at means expired)  
**C.** Other (please describe)

**Why recommended:** The test `test_an_expired_link_is_refused` checks both `NOW - 1` (clearly expired) and `NOW` (boundary), expecting both to be expired. This suggests the boundary should be inclusive: at or after the expiry time means expired.

[Answer]: A

---

## Question 2: Invalid token parts - what makes a claim ID valid?
The token form is `claim_id.decision.expiry.signature`. The docstring says "claim IDs look like EXP-0035". Should check_token() validate that the claim_id matches this exact pattern (EXP- followed by digits)?

**A.** Yes, validate the pattern strictly (must be EXP- followed by one or more digits) — **Recommended**  
**B.** No, accept any claim_id as long as the other parts are valid  
**C.** Other (please describe)

**Why recommended:** The docstring explicitly states "claim IDs look like EXP-0035" as part of describing the valid form. All test examples use this pattern. Being strict prevents malformed tokens.

[Answer]: A

---

## Question 3: Signature comparison error handling
If hmac.compare_digest() is given signatures of different lengths, it returns False. Should check_token() validate that the signature is exactly 64 characters before calling compare_digest()?

**A.** Yes, check length first to ensure it's exactly 64 hex characters — **Recommended**  
**B.** No, let compare_digest() handle any length mismatch  
**C.** Other (please describe)

**Why recommended:** The docstring states the signature must be "64 hex characters". Checking the form explicitly makes invalid tokens fail fast and keeps the validation logic clear.

[Answer]: A

---

## Question 4: Empty or whitespace tokens
If check_token() receives an empty string or only whitespace, what should it return?

**A.** ("invalid", "", "") — **Recommended**  
**B.** Raise an exception  
**C.** Other (please describe)

**Why recommended:** The test `test_a_badly_formed_token_is_refused` includes empty string "" as a case that should return ("invalid", "", ""). The approvals.py code also calls `(token or "").strip()` before passing to check_token, suggesting empty/whitespace should be handled gracefully.

[Answer]: A

---

## Question 5: record_decision return value semantics
The record_decision() function returns True if "this click was first". If the claim doesn't exist in the database at all, what should it return?

**A.** False (not first because nothing changed) — **Recommended**  
**B.** True (there was no prior decision)  
**C.** Raise an exception  
**D.** Other (please describe)

**Why recommended:** The function's contract is based on the UPDATE's row count: 1 means first, 0 means already decided. If the claim doesn't exist, the UPDATE changes 0 rows, so it returns False. The test `test_a_claim_that_is_not_waiting_is_never_changed` confirms this: a claim with status 'refused' (not 'manager_review') returns False.

[Answer]: A

---

## Question 6: Hexadecimal signature case
Should the signature in make_token() and the signature comparison in check_token() use lowercase or uppercase hexadecimal characters?

**A.** Lowercase (0-9, a-f) — **Recommended**  
**B.** Uppercase (0-9, A-F)  
**C.** Accept both when checking  
**D.** Other (please describe)

**Why recommended:** The test `test_the_signature_is_hmac_sha256_in_hex` checks that all characters are in "0123456789abcdef" (lowercase) and expects the specific signature "c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c" which is lowercase.

[Answer]: A

---

## Assumptions

1. **HMAC algorithm:** Using HMAC-SHA256 from Python's `hmac` module with `hashlib.sha256` as specified in the rules.

2. **Payload encoding:** The payload for the signature (the first three parts joined by dots) will be encoded as UTF-8 bytes before passing to HMAC, which is standard Python string-to-bytes conversion.

3. **Token structure is rigid:** The token must have exactly four parts separated by three dots. Any other structure (fewer or more dots) is invalid.

4. **Decision values:** Only "approve" and "reject" are valid decision values, as these are the only ones used in approvals.py (see DECISIONS dict) and the tests.

5. **Expiry must be numeric:** The expiry part must be a string of 1-12 digits (as shown in TOKEN_PATTERN regex in approvals.py) that can be converted to an integer.

6. **Database transaction:** record_decision() assumes it's called within an active transaction (as stated in the rules) and relies on the caller to commit or rollback.

7. **Status values:** The only status that allows recording a decision is 'manager_review'. Any other status (including 'approved', 'rejected', 'refused', etc.) means the decision is already recorded.
