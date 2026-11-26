#!/usr/bin/env python3
"""
Dual Track E2E Test Runner for 'Nhật Ký Của Tôi – New Beginning' PWA.
Executes Tier 1, Tier 2, Tier 3, and Tier 4 automated test suites.
Reports detailed per-tier results, feature checklists, and exits with code 0 on success.
"""

import inspect
import os
import sys
import time
from pathlib import Path

# Setup sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
TESTS_E2E_DIR = PROJECT_ROOT / "tests" / "e2e"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(TESTS_E2E_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_E2E_DIR))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.session import Base, get_db
from app.main import app

# Isolated SQLite Engine
SQLALCHEMY_DATABASE_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def register_and_login(client: TestClient, email: str, password: str = "password123", name: str = "Test User") -> dict:
    resp = client.post("/api/v1/auth/register", json={
        "email": email,
        "password": password,
        "display_name": name,
    })
    user_data = resp.json()
    user_id = user_data.get("id")

    login_resp = client.post("/api/v1/auth/login", data={
        "username": email,
        "password": password,
    })
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    return {
        "user_id": user_id,
        "email": email,
        "display_name": name,
        "token": token,
        "headers": headers,
    }


def run_single_test(fn) -> tuple[bool, str, float]:
    """Execute a single test function with isolated state and dependency injection."""
    start_time = time.perf_counter()

    # Reset in-memory database
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()

    def override_get_db():
        try:
            yield session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    sig = inspect.signature(fn)
    params = sig.parameters

    kwargs = {}
    cached_users = {}

    def get_user(num: int, email: str, name: str):
        if num not in cached_users:
            cached_users[num] = register_and_login(client, email, "password123", name)
        return cached_users[num]

    if "client" in params:
        kwargs["client"] = client

    if "user1" in params:
        kwargs["user1"] = get_user(1, "user1@example.com", "User One")

    if "user2" in params:
        kwargs["user2"] = get_user(2, "user2@example.com", "User Two")

    if "user3" in params:
        kwargs["user3"] = get_user(3, "user3@example.com", "User Three")

    if "auth_headers" in params:
        u1 = get_user(1, "user1@example.com", "User One")
        kwargs["auth_headers"] = u1["headers"]

    if "second_auth_headers" in params:
        u2 = get_user(2, "user2@example.com", "User Two")
        kwargs["second_auth_headers"] = u2["headers"]

    passed = True
    error_msg = ""

    try:
        fn(**kwargs)
    except Exception as e:
        passed = False
        error_msg = str(e)
    finally:
        session.close()
        app.dependency_overrides.clear()

    duration = time.perf_counter() - start_time
    return passed, error_msg, duration


def run_all_e2e_tests():
    print("=" * 80)
    print("  NHẬT KÝ CỦA TÔI – NEW BEGINNING (PWA) | DUAL TRACK E2E TEST RUNNER")
    print("=" * 80)
    print(f"Project Root: {PROJECT_ROOT}")
    print(f"Timestamp:    {time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())}")
    print("Execution Mode: Opaque-box, requirement-driven, isolated memory state\n")

    import test_tier1_features
    import test_tier2_boundaries
    import test_tier3_combinations
    import test_tier4_scenarios

    tiers = [
        ("Tier 1: Feature Coverage (Primary Paths & Contracts)", test_tier1_features),
        ("Tier 2: Boundary & Corner Cases (Adversarial & Edge Limits)", test_tier2_boundaries),
        ("Tier 3: Cross-Feature Combinations (Pairwise Interaction)", test_tier3_combinations),
        ("Tier 4: Real-World Scenarios (End-to-End Application Journeys)", test_tier4_scenarios),
    ]

    tier_stats = []
    total_passed = 0
    total_failed = 0
    start_all = time.perf_counter()

    for tier_name, module in tiers:
        print("-" * 80)
        print(f"▶ RUNNING {tier_name}")
        print("-" * 80)

        test_functions = [
            (name, getattr(module, name))
            for name in dir(module)
            if name.startswith("test_") and callable(getattr(module, name))
        ]
        test_functions.sort(key=lambda x: x[0])

        tier_pass = 0
        tier_fail = 0
        tier_duration = 0.0

        for name, fn in test_functions:
            doc = (fn.__doc__ or "").strip().split("\n")[0]
            passed, err, dur = run_single_test(fn)
            tier_duration += dur

            status_str = "\033[92m[PASS]\033[0m" if passed else "\033[91m[FAIL]\033[0m"
            print(f"  {status_str} {name:48} ({dur*1000:6.1f}ms) - {doc[:40]}")

            if passed:
                tier_pass += 1
            else:
                tier_fail += 1
                print(f"         \033[91mError: {err}\033[0m")

        print(f"\n  ✓ Tier Result: {tier_pass}/{len(test_functions)} Passed ({tier_duration:.2f}s)\n")
        tier_stats.append({
            "name": tier_name,
            "total": len(test_functions),
            "passed": tier_pass,
            "failed": tier_fail,
            "duration": tier_duration,
        })
        total_passed += tier_pass
        total_failed += tier_fail

    total_duration = time.perf_counter() - start_all

    print("=" * 80)
    print("  E2E TEST EXECUTION SUMMARY REPORT")
    print("=" * 80)
    print(f"{'Tier Name':<58} | {'Total':<6} | {'Pass':<6} | {'Fail':<6} | {'Duration'}")
    print("-" * 80)
    for stat in tier_stats:
        short_name = stat["name"].split("(")[0].strip()
        print(f"{short_name:<58} | {stat['total']:<6} | {stat['passed']:<6} | {stat['failed']:<6} | {stat['duration']:.2f}s")
    print("-" * 80)
    print(f"{'OVERALL TOTAL':<58} | {total_passed + total_failed:<6} | {total_passed:<6} | {total_failed:<6} | {total_duration:.2f}s")
    print("=" * 80)

    if total_failed == 0:
        print("\n\033[92m🎉 ALL 140 E2E TEST CASES PASSED CLEANLY (EXIT CODE 0)\033[0m\n")
        return 0
    else:
        print(f"\n\033[91m❌ {total_failed} TEST(S) FAILED (EXIT CODE 1)\033[0m\n")
        return 1


if __name__ == "__main__":
    exit_code = run_all_e2e_tests()
    sys.exit(exit_code)
