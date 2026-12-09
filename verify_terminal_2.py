import requests
import time

BASE = "http://127.0.0.1:5000"

def section(title):
    print(f"\n{'='*50}")
    print(f"  {title}")
    print('='*50)

# Register a test train
r = requests.post(f"{BASE}/register_train", json={"train_name": "TERM_2_TEST"})
tid = r.json()["train_id"]
print(f"Test Train ID: {tid}")

section("1. Test SIG_DEFECT 15s Delay")
requests.post(f"{BASE}/set_mode", json={"mode": "defective", "train_id": tid})
print("Mode set to defective. Starting 20s polling...")

detected = False
for i in range(20):
    step = requests.get(f"{BASE}/step", params={"train_id": tid}).json()
    label = step['prediction']['label']
    msg = step['prediction']['message']
    count = step['stats']['total_defects']
    print(f"T+{i}s: Label={label} | DefectCount={count:02} | Msg={msg}")
    
    if label == "Defective" and i < 14:
        print("❌ FAIL: Defect detected TOO EARLY!")
    if label == "Defective":
        detected = True
    time.sleep(1)

if not detected:
    print("❌ FAIL: Defect NEVER detected!")

section("2. Test Reset to Normal")
print("Switching back to SIG_NORMAL...")
requests.post(f"{BASE}/set_mode", json={"mode": "normal", "train_id": tid})
step = requests.get(f"{BASE}/step", params={"train_id": tid}).json()
print(f"Step Result: Label={step['prediction']['label']} | DefectCount={step['stats']['total_defects']:02}")

if step['prediction']['label'] == "Normal" and step['stats']['total_defects'] == 0:
    print("✅ SUCCESS: Reset to 00 and Normal state verified.")
else:
    print("❌ FAIL: Reset logic failed.")

print("\n✅ Terminal 2.0 Verification complete!")
