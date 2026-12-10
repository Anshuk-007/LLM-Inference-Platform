import requests
import time
import csv

URL = "http://172.28.176.1:11434/api/generate"

PROMPT = "Explain how a neural network learns, in simple terms."

results = []

for i in range(3):

    print(f"\nRunning request {i + 1}...")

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

    response = requests.post(URL, json=data)

    end = time.perf_counter()

    result = response.json()

    total_time = result["total_duration"] / 1e9
    load_time = result["load_duration"] / 1e9
    generation_time = result["eval_duration"] / 1e9

    prompt_tokens = result["prompt_eval_count"]
    generated_tokens = result["eval_count"]

    tokens_per_second = generated_tokens / generation_time

    results.append({
        "request": i + 1,
        "wall_time": round(end - start, 3),
        "total_time": round(total_time, 3),
        "load_time": round(load_time, 3),
        "prompt_tokens": prompt_tokens,
        "generated_tokens": generated_tokens,
        "generation_time": round(generation_time, 3),
        "tokens_per_second": round(tokens_per_second, 2)
    })

    print("Generated tokens:", generated_tokens)
    print("Generation speed:", round(tokens_per_second, 2), "tokens/sec")
    print("Total time:", round(total_time, 3), "seconds")


with open("results/benchmark_results.csv", "w", newline="") as file:

    writer = csv.DictWriter(file, fieldnames=results[0].keys())

    writer.writeheader()
    writer.writerows(results)

print("\nBenchmark completed!")
print("Results saved to results/benchmark_results.csv")
