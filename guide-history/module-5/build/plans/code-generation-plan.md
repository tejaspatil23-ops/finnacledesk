# Code Generation Plan: Module 5

## Implementation steps

### Step 1: Implement sign()
- [x] Import `hmac` and `hashlib` at the top of `links.py`
- [x] Encode the payload string as UTF-8 bytes
- [x] Create HMAC using `hmac.new()` with the key, payload bytes, and `hashlib.sha256`
- [x] Return the digest as lowercase hexadecimal using `.hexdigest()`

### Step 2: Implement make_token()
- [x] Construct the payload by joining claim_id, decision, and expires_at with dots
- [x] Call `sign()` to generate the signature from the payload and key
- [x] Return the full token: payload + "." + signature

### Step 3: Implement check_token()
- [x] Split the token on "." and verify it has exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, and signature from the parts
- [x] Validate claim_id matches pattern: starts with "EXP-" followed by digits
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits and convert to integer
- [x] Validate signature is exactly 64 hexadecimal characters (all in '0-9a-f')
- [x] If any validation fails, return ("invalid", "", "")
- [x] Reconstruct the payload from the first three parts
- [x] Compute the expected signature using `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest()` (not ==)
- [x] If signatures don't match, return ("invalid", "", "")
- [x] Check if now >= expiry (expired condition)
- [x] If expired, return ("expired", claim_id, decision)
- [x] Otherwise return ("ok", claim_id, decision)

### Step 4: Implement record_decision()
- [x] Execute a single UPDATE statement on the claims table
- [x] SET status to new_status and decided_by to 'manager'
- [x] WHERE claim_id matches AND status equals 'manager_review'
- [x] Get the row count from the cursor using `.rowcount`
- [x] Return True if rowcount is 1 (first click), False if 0 (already decided or not waiting)
- [x] Do NOT call commit() - the caller owns the transaction

### Step 5: Run tests and verify
- [ ] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [ ] Run `uv run pytest` and verify no regressions in earlier modules
- [ ] Run `uv run check.py` and verify all checks pass
