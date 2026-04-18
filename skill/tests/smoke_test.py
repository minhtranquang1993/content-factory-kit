"""Quick smoke test for all content-factory scripts."""
import subprocess, sys, os, json, tempfile

SCRIPTS = os.path.join(os.path.dirname(__file__), "..", "scripts")
PYTHON = sys.executable
passed = 0
failed = 0

def run(label, cmd, expect_ok=True):
    global passed, failed
    r = subprocess.run(cmd, capture_output=True, text=True)
    ok = (r.returncode == 0) == expect_ok
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {label}")
    if not ok:
        print(f"  stdout: {r.stdout.strip()}")
        print(f"  stderr: {r.stderr.strip()}")
        failed += 1
    else:
        out = json.loads(r.stdout) if r.stdout.strip().startswith("{") else r.stdout.strip()
        print(f"  → {out}")
        passed += 1

# --- preflight_check.py ---
pf = os.path.join(SCRIPTS, "preflight_check.py")
run("Preflight: valid input",
    [PYTHON, pf, "--json", '{"keyword":"mo-can-thi","search_intent":"informational","country":"VN","language":"vi","brand":"DND"}'],
    expect_ok=True)

run("Preflight: missing fields",
    [PYTHON, pf, "--json", '{"keyword":"test"}'],
    expect_ok=False)

run("Preflight: invalid intent",
    [PYTHON, pf, "--json", '{"keyword":"x","search_intent":"bogus","country":"VN","language":"vi","brand":"B"}'],
    expect_ok=False)

run("Preflight: invalid language",
    [PYTHON, pf, "--json", '{"keyword":"x","search_intent":"informational","country":"VN","language":"vie","brand":"B"}'],
    expect_ok=False)

# --- review_gate_parser.py ---
rg = os.path.join(SCRIPTS, "review_gate_parser.py")

# Create temp files for review reports
with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False, encoding="utf-8") as f:
    f.write("# Review\n\nOverall score: 8.5/10\n\nVerdict: PASS\n")
    pass_report = f.name

with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False, encoding="utf-8") as f:
    f.write("# Review\n\nOverall score: 6.0/10\n\nNeeds improvement.\n")
    fail_report = f.name

with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False, encoding="utf-8") as f:
    f.write("# Review\n\nOverall score: 9.0/10\n\nVerdict: FAIL — plagiarism detected\n")
    override_report = f.name

run("Gate parser: score 8.5 PASS",
    [PYTHON, rg, "--file", pass_report], expect_ok=True)

run("Gate parser: score 6.0 (below threshold)",
    [PYTHON, rg, "--file", fail_report], expect_ok=False)

run("Gate parser: score 9.0 but explicit FAIL",
    [PYTHON, rg, "--file", override_report], expect_ok=False)

# Cleanup
for f in [pass_report, fail_report, override_report]:
    os.unlink(f)

# --- validate_pipeline_artifacts.py ---
va = os.path.join(SCRIPTS, "validate_pipeline_artifacts.py")

run("Validator: nonexistent slug",
    [PYTHON, va, "--slug", "nonexistent-keyword-xyz"],
    expect_ok=False)

run("Validator: no args",
    [PYTHON, va],
    expect_ok=False)

# Summary
print(f"\n{'='*40}")
print(f"Results: {passed} passed, {failed} failed")
sys.exit(0 if failed == 0 else 1)
