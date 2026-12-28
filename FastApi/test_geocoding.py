import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.services.geocoding_service import geocode_address, haversine_km

print("=== GEOCODING TESTS ===")
tests = [
    ("Bangalore", True),
    ("Koramangala, Bangalore", True),
    ("Andheri West, Mumbai", True),
    ("Hazratganj, Lucknow", True),
    ("Bank Road, Gorakhpur", True),
    ("Some Unknown Place XYZ", False),
]

all_ok = True
for addr, should_match in tests:
    result = geocode_address(addr)
    ok = (result is not None) == should_match
    status = "OK" if ok else "FAIL"
    if not ok:
        all_ok = False
    print(f"  [{status}] '{addr}' -> {result}")

print("\n=== HAVERSINE TESTS ===")
# Bangalore <-> Mumbai ~ 843 km
d1 = haversine_km(12.9716, 77.5946, 19.0760, 72.8777)
print(f"  Bangalore <-> Mumbai:    {d1:.1f} km  (expected ~843)")

# Bangalore <-> Gorakhpur ~ 1680 km
d2 = haversine_km(12.9716, 77.5946, 26.7606, 83.3732)
print(f"  Bangalore <-> Gorakhpur: {d2:.1f} km  (expected ~1680)")

# Mumbai is nearer to Bangalore than Gorakhpur
nearer = "Mumbai" if d1 < d2 else "Gorakhpur"
print(f"\n  Nearer to Bangalore: {nearer}  (expected Mumbai)")
assert nearer == "Mumbai", "Haversine nearest check FAILED"

print("\n  All tests:", "PASSED" if all_ok else "FAILED")
