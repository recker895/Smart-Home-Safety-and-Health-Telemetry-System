import sys
import os

# Add paths to make imports resolve
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend", "app")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "ml")))

print("=======================================")
print("  Running CSI System Test Suite...")
print("=======================================\n")

passed = 0
failed = 0

def run_test(name, func):
    global passed, failed
    try:
        print(f"Running {name}...", end=" ")
        func()
        print("PASSED [OK]")
        passed += 1
    except Exception as e:
        print(f"FAILED [ERROR]\nReason: {str(e)}")
        failed += 1

# 1. Pipeline Tests
import test_pipeline
run_test("test_extract_amplitude_and_phase", test_pipeline.test_extract_amplitude_and_phase)
run_test("test_hampel_filter", test_pipeline.test_hampel_filter)

# 2. ML Model Tests
import test_ml
run_test("test_presence_classifier", test_ml.test_presence_classifier)
run_test("test_fall_detector", test_ml.test_fall_detector)

# 3. Backend Tests (needs requests module, run if FastAPI test client is usable)
try:
    import test_backend
    run_test("test_api_status_requires_auth", test_backend.test_api_status_requires_auth)
    run_test("test_login_endpoint", test_backend.test_login_endpoint)
except Exception as e:
    print(f"\nSkipping backend HTTP client tests: {str(e)}")

print("\n=======================================")
print(f"Tests finished. Passed: {passed}, Failed: {failed}")
print("=======================================")

if failed > 0:
    sys.exit(1)
sys.exit(0)
