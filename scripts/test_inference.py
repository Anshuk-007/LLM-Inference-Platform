import time
import requests
url = "http://172.28.176.1:11434/api/generate"

data = {
    "model": "qwen2.5:7b",
    "prompt": "Explain machine learning in simple terms.",
    "stream": False
}

start = time.time()

response = requests.post(url, json=data)

end = time.time()

result = response.json()

print("Response:", result["response"])
print("Time taken:", round(end - start, 2), "seconds")
print("\nPerformance Metrics:")
print("Total duration:", result["total_duration"] / 1e9, "seconds")
print("Load duration:", result["load_duration"] / 1e9, "seconds")
print("Prompt tokens:", result["prompt_eval_count"])
print("Generated tokens:", result["eval_count"])
print("Generation duration:", result["eval_duration"] / 1e9, "seconds")
