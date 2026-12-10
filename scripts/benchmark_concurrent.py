import requests
import time
from concurrent.futures import ThreadPoolExecutor

URL = "http://172.28.176.1:11434/api/generate"

PROMPT = "Explain how a neural network learns."

def send_request(request_id):

    data = {
        "model": "qwen2.5:7b",
        "prompt": PROMPT,
        "stream": False,
        "keep_alive": "10m",
        "options": {
            "temperature": 0,
            "num_predict": 128
        }
    }

    start = time.perf_counter()

    response = requests.post(URL, json=data, timeout=300)

    end = time.perf_counter()

    result = response.json()

    return {
        "request_id": request_id,
        "latency": end - start,
        "tokens": result["eval_count"],
        "generation_time": result["eval_duration"] / 1e9
    }


for users in [2]:

    print(f"\nTesting with {users} concurrent user(s)")

    start = time.perf_counter()

    with ThreadPoolExecutor(max_workers=users) as executor:

        results = list(executor.map(send_request, range(users)))

    end = time.perf_counter()

    total_time = end - start

    total_tokens = sum(r["tokens"] for r in results)

    avg_latency = sum(r["latency"] for r in results) / users

    throughput = total_tokens / total_time

    print("Average latency:", round(avg_latency, 3), "seconds")
    print("Total batch time:", round(total_time, 3), "seconds")
    print("Total generated tokens:", total_tokens)
    print("Aggregate throughput:", round(throughput, 2), "tokens/sec")
