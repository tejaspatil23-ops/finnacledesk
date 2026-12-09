"""Quick test to verify the implementations work."""
import sys
from pathlib import Path

# Test split_into_rules
print("=" * 60)
print("Testing split_into_rules()")
print("=" * 60)

from build_index import split_into_rules, clean_markdown, HANDBOOK_PATH

if HANDBOOK_PATH.exists():
    content = HANDBOOK_PATH.read_text(encoding="utf-8")
    cleaned = clean_markdown(content)
    rules = split_into_rules(cleaned)
    
    print(f"✓ Found {len(rules)} rules")
    
    if len(rules) == 12:
        print("✓ Expected 12 rules")
    else:
        print(f"✗ Expected 12 rules, got {len(rules)}")
        sys.exit(1)
    
    # Check first rule
    first_rule = rules[0]
    print(f"✓ First rule: {first_rule['rule_id']} - {first_rule['title']}")
    print(f"  Text length: {len(first_rule['text'])} chars")
    print(f"  Full content starts with: {first_rule['full_content'][:50]}...")
    
    # Check that FIN-001 doesn't contain FIN-003
    fin_001 = next(r for r in rules if r["rule_id"] == "FIN-001")
    if "FIN-003" in fin_001["text"]:
        print("✗ FIN-001 text should not contain FIN-003")
        sys.exit(1)
    else:
        print("✓ Rule boundaries are correct (FIN-001 doesn't contain FIN-003)")
else:
    print("! Handbook not found, skipping split test")

print()
print("=" * 60)
print("Testing search() and found_rule_ids()")
print("=" * 60)

from handbook_search import search, found_rule_ids

# Check if index exists
from pathlib import Path
if not (Path("chroma_data")).exists():
    print("! Index not built yet - run 'uv run build_index.py' first")
    print("! Skipping search tests")
else:
    try:
        # Test search
        passages = search("What is my meal limit?")
        print(f"✓ Search returned {len(passages)} passages")
        
        if passages:
            print(f"  Best match: {passages[0]['rule_id']} - {passages[0]['title']}")
            print(f"  Score: {passages[0]['score']:.3f}")
            
            # Verify all required fields
            required_fields = {"rule_id", "title", "text", "source", "score"}
            if required_fields <= set(passages[0].keys()):
                print(f"✓ Passage has all required fields: {required_fields}")
            else:
                print(f"✗ Missing fields: {required_fields - set(passages[0].keys())}")
                sys.exit(1)
        
        # Test found_rule_ids
        test_passages = [
            {"rule_id": "FIN-001", "title": "Meals"},
            {"rule_id": "FIN-003", "title": "Claims"}
        ]
        test_reply = "Per FIN-099 and FIN-001, meals are covered (FIN-001)."
        
        found = found_rule_ids(test_reply, test_passages)
        print(f"✓ found_rule_ids extracted: {found}")
        
        if found == ["FIN-001"]:
            print("✓ Correctly filtered out hallucinated FIN-099")
        else:
            print(f"✗ Expected ['FIN-001'], got {found}")
            sys.exit(1)
            
    except FileNotFoundError as e:
        print(f"! {e}")
        print("! Run 'uv run build_index.py' first")
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

print()
print("=" * 60)
print("✓ All basic tests passed!")
print("=" * 60)
print()
print("Next steps:")
print("1. Run: uv run build_index.py")
print("2. Run: uv run pytest tests/test_module2.py -v")
print("3. Run: uv run ask.py \"What is my meal limit?\" --as E012")
print("4. Run: uv run check.py")
