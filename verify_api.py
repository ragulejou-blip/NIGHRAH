import requests
import json
import time

url = "http://127.0.0.1:5000/step?mode=defective"

print("Searching for Defective state...")
for i in range(20):
    response = requests.get(url)
    data = response.json()
    pred = data.get('prediction')
    
    if pred.get('label') == 'Defective':
        print(f"\n[ITERATION {i+1}] DEFECT DETECTED!")
        print(json.dumps(pred, indent=2))
        print(f"Current Speed: {data.get('speed')}")
        break
    else:
        print(".", end="", flush=True)
    time.sleep(0.1)
else:
    print("\nNo defect detected in 20 attempts.")
