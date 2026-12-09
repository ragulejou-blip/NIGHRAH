import requests
import time

BASE = "http://127.0.0.1:5000"

def section(title):
    print(f"\n{'='*50}")
    print(f"  {title}")
    print('='*50)

# Register a test train
r = requests.post(f"{BASE}/register_train", json={"train_name": "SIGNAL_TEST"})
tid = r.json()["train_id"]
print(f"Test Train ID: {tid}")

section("1. Test Mutual Exclusivity (Normal Mode)")
r = requests.post(f"{BASE}/set_mode", json={"mode": "normal", "train_id": tid})
print(f"Set Mode Normal: {r.json()['message']}")
step = requests.get(f"{BASE}/step", params={"train_id": tid}).json()
print(f"Step Result (Expect Normal): {step['prediction']['label']} | Mode={step['simulation_mode']}")

section("2. Test SIG_DEFECT Trigger - Expect EXACTLY ONE defect")
r = requests.post(f"{BASE}/set_mode", json={"mode": "defective", "train_id": tid})
print(f"Set Mode Defective: {r.json()['message']}")

# Step 1: Should be defective
step1 = requests.get(f"{BASE}/step", params={"train_id": tid}).json()
print(f"Step 1: {step1['prediction']['label']} (Expect Defective)")

# Step 2: Should be normal (Blocked by active_defect_id)
step2 = requests.get(f"{BASE}/step", params={"train_id": tid}).json()
print(f"Step 2: {step2['prediction']['label']} (Expect Normal - Blocked)")

# Step 3: Should be normal (Blocked by active_defect_id)
step3 = requests.get(f"{BASE}/step", params={"train_id": tid}).json()
print(f"Step 3: {step3['prediction']['label']} (Expect Normal - Blocked)")

section("3. Test Acknowledgment - Trigger SECOND defect")
print("Acknowledging defect...")
requests.post(f"{BASE}/acknowledge_defect", params={"train_id": tid})

# Next step should trigger defect again since we are still in defective mode
step4 = requests.get(f"{BASE}/step", params={"train_id": tid}).json()
print(f"Step 4 (Post-Ack): {step4['prediction']['label']} (Expect Defective)")

# Next step should be blocked again
step5 = requests.get(f"{BASE}/step", params={"train_id": tid}).json()
print(f"Step 5: {step5['prediction']['label']} (Expect Normal - Blocked)")

section("4. Test Reset to Normal")
requests.post(f"{BASE}/set_mode", json={"mode": "normal", "train_id": tid})
step6 = requests.get(f"{BASE}/step", params={"train_id": tid}).json()
print(f"Step 6 (Back to Normal): {step6['prediction']['label']} | Mode={step6['simulation_mode']}")

print("\n✅ Verification complete!")
