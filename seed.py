import requests

test_patient_data = {
    "patient_id": "P101",
    "name": "Sarah Jenkins",
    "analysis": {
        "blood_pressure": "118/76",
        "condition": "Recovering smoothly",
        "heart_rates":[85, 82, 79, 75, 72]
    }
}
response = requests.post("http://127.0.0.1:5000/api/health_record", json=test_patient_data)
if response.status_code == 200:
    print("✅ Success! Patient P101 has been added. You can now fetch P101 on the website.")
else:
    print("❌ Failed:", response.text)