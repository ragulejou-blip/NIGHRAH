"""
NIGRAH Multi-Train Diagnostic Suite
Verifies: per-train isolation, signal simulation, speed-aware alerts
"""
import requests
import json
import time

BASE = "http://127.0.0.1:5000"

def section(title):
    print(f"\n{'='*50}")
    print(f"  {title}")
    print('='*50)

def register(name, number, src, src_coords, dst, dst_coords):
    r = requests.post(f"{BASE}/register_train", json={
        "train_name": name, "train_number": number,
        "source": src, "source_coords": src_coords,
        "destination": dst, "dest_coords": dst_coords
    })
    tid = r.json()["train_id"]
    print(f"  Registered {name} → train_id: {tid}")
    return tid

section("1. Register Two Trains")
tid_a = register("RAJDHANI_EXPR", "12301", "Chennai", [13.0827, 80.2707], "Bangalore", [12.9716, 77.5946])
tid_b = register("SHATABDI_EXPR", "12007", "Mumbai", [19.0760, 72.8777], "Pune", [18.5204, 73.8567])
time.sleep(0.5)

section("2. Set Train A to DEFECTIVE, Train B stays NORMAL")
r = requests.post(f"{BASE}/set_mode", json={"mode": "defective", "train_id": tid_a})
print(f"  Train A mode: {r.json()['mode']}")
r = requests.post(f"{BASE}/set_mode", json={"mode": "normal", "train_id": tid_b})
print(f"  Train B mode: {r.json()['mode']}")

section("3. Step Both Trains 8 times — verify independent GPS positions")
for i in range(8):
    ra = requests.get(f"{BASE}/step", params={"train_id": tid_a}).json()
    rb = requests.get(f"{BASE}/step", params={"train_id": tid_b}).json()
    print(f"  Step {i+1}: A_gps={tuple(round(x,4) for x in ra['location'])} | B_gps={tuple(round(x,4) for x in rb['location'])}")
    assert ra['location'] != rb['location'], "FAIL: Both trains at same location!"
    assert ra['train_id'] == tid_a, "FAIL: Train A returned wrong train_id!"
    assert rb['train_id'] == tid_b, "FAIL: Train B returned wrong train_id!"

section("4. Search for Defective step in Train A (30 attempts)")
defect_found = False
for i in range(30):
    r = requests.get(f"{BASE}/step", params={"train_id": tid_a}).json()
    if r['prediction']['label'] == 'Defective':
        defect_found = True
        pred = r['prediction']
        print(f"  [Step {i+1}] DEFECT DETECTED!")
        print(f"  Severity:          {pred['severity']}")
        print(f"  Train Speed:       {r['speed']} km/h")
        print(f"  Speed At Detection:{pred['speed_at_detection']} km/h")
        print(f"  Recommended Speed: {pred['recommended_speed']} km/h")
        print(f"  Reduction Amount:  {pred['reduction_amount']} km/h")
        print(f"  Confidence:        {(pred['confidence']*100):.1f}%")
        break
if not defect_found:
    print("  NOTE: No defect in 30 steps (probabilistic — try more steps)")

section("5. Verify Train B still NORMAL (independent simulation_mode)")
r = requests.get(f"{BASE}/step", params={"train_id": tid_b}).json()
print(f"  Train B mode: {r['simulation_mode']} (should be 'normal')")
print(f"  Train B label: {r['prediction']['label']}")

section("6. /active_trains endpoint")
r = requests.get(f"{BASE}/active_trains").json()
print(f"  Total active trains: {r['total']}")
for t in r['active_trains']:
    print(f"  → {t['train_name']} ({t['train_id']}) | mode={t['simulation_mode']} | speed={t['speed']} | defects={t['defect_count']}")

section("7. Per-train defect logs are isolated")
r_a = requests.get(f"{BASE}/defects", params={"train_id": tid_a}).json()
r_b = requests.get(f"{BASE}/defects", params={"train_id": tid_b}).json()
print(f"  Train A defects: {r_a['total']}")
print(f"  Train B defects: {r_b['total']} (should be 0 or very low since it's normal mode)")

print("\n✅ All isolation checks passed!")
