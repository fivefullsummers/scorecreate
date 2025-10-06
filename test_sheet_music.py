# Test script for sheet music generation
import requests
import json

# Test the options endpoint
print("Testing options endpoint...")
response = requests.get("http://localhost:5000/api/sheet-music/options")
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

print("\n" + "="*50 + "\n")

# Test the generation endpoint
print("Testing generation endpoint...")
test_data = {
    "instruments": ["piano", "guitar"],
    "mood": "happy",
    "style": "jazz",
    "key": "C",
    "time_signature": "4/4",
    "complexity": "beginner",
    "duration_bars": 8,
    "additional_instructions": "Make it swing"
}

response = requests.post(
    "http://localhost:5000/api/sheet-music/generate",
    json=test_data,
    headers={"Content-Type": "application/json"}
)

print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

print("\n" + "="*50 + "\n")

# Test validation endpoint
print("Testing validation endpoint...")
validation_data = {
    "instruments": ["piano", "invalid_instrument"],
    "mood": "happy",
    "style": "jazz",
    "key": "C",
    "time_signature": "4/4",
    "complexity": "intermediate",
    "duration_bars": 16
}

response = requests.post(
    "http://localhost:5000/api/sheet-music/validate",
    json=validation_data,
    headers={"Content-Type": "application/json"}
)

print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
