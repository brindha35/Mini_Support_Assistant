
import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

model = os.getenv("OLLAMA_MODEL")
ollama_url = os.getenv("OLLAMA_BASE_URL")


def run_eval(version):

    prompt_path = f"prompts/classifier_{version}.txt"

    
    with open(prompt_path, "r") as file:
        system_prompt = file.read()

    correct = 0
    total = 0

    
    with open("golden.jsonl", "r") as file:

        for line in file:

            if not line.strip():
                continue

            ticket = json.loads(line)

            
            response = requests.post(
                f"{ollama_url}/api/chat",
                json={
                    "model": model,
                    "messages": [
                        {
                            "role": "system",
                            "content": system_prompt
                        },
                        {
                            "role": "user",
                            "content": ticket["ticket"]
                        }
                    ],
                    "stream": False,
                    "options": {
                        "temperature": 0
                    }
                }
            )

            response.raise_for_status()

            result = response.json()

            prediction = result["message"]["content"].strip()
            expected = ticket["category"]

            
            if prediction.lower() == expected.lower():
                correct += 1
            else:
                print("\nWrong Prediction:")
                print("Ticket:", ticket["ticket"])
                print("Expected:", expected)
                print("Predicted:", prediction)

            total += 1

    
    accuracy = (correct / total) * 100 if total > 0 else 0

    print(
        f"{version}: {correct}/{total} "
        f"({accuracy:.1f}%)"
    )



run_eval("v1")
run_eval("v2")
