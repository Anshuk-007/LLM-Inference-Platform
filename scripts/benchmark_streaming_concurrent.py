import requests
import time
import json
import csv
import statistics
from concurrent.futures import ThreadPoolExecutor

URL = "http://172.28.176.1:11434/api/generate"

MODEL = "qwen2.5:7b"
PROMPT = "Explain how a neural network learns."
NUM_REQUESTS = 2


def send_request(request_id):

    data = {
        "model": MODEL,
        "prompt": PROMPT,
        "stream": True,
        "keep_alive": "10m",
        "options": {
            "temperature": 0,
            "num_predict": 128
        }
    }

    start = time.perf_counter()

    first_chunk_time = None
    chunk_times = []
    final_result = {}

    with requests.post(URL, json=data, stream=True, timeout=300) as response:

        response.raise_for_status()

        for line in response.iter_lines():

            if not line:
                continue

            result = json.loads(line)

            if result.get("response"):

                current_time = time.perf_counter()

                if first_chunk_time is None:
                    first_chunk_time = current_time

                chunk_times.append(current_time)

            if result.get("done"):
                final_result = result

    end = time.perf_counter()

    itl = [
        (chunk_times[i] - chunk_times[i - 1]) * 1000
        for i in range(1, len(chunk_times))
    ]

    ttft = (
        (first_chunk_time - start) * 1000
        if first_chunk_time else None
    )

    total_latency = end - start

    tokens = final_result.get("eval_count", 0)

    generation_time = final_result.get("eval_duration", 0) / 1e9

    throughput = (
        tokens / generation_time
        if generation_time > 0 else 0
    )

    return {
        "request_id": request_id,
        "ttft_ms": ttft,
        "total_latency": total_latency,
        "chunks": len(chunk_times),
        "tokens": tokens,
        "average_itl_ms": statistics.mean(itl) if itl else 0,
        "min_itl_ms": min(itl) if itl else 0,
        "max_itl_ms": max(itl) if itl else 0,
        "generation_throughput": throughput
    }


# Run concurrent requests

benchmark_start = time.perf_counter()

with ThreadPoolExecutor(max_workers=NUM_REQUESTS) as executor:
    results = list(
        executor.map(send_request, range(1, NUM_REQUESTS + 1))
    )

benchmark_end = time.perf_counter()

batch_time = benchmark_end - benchmark_start

total_tokens = sum(r["tokens"] for r in results)

aggregate_throughput = total_tokens / batch_time

# Display results

print("\n--- Concurrent Streaming Benchmark ---")

for result in results:

    print(f"\nRequest {result['request_id']}")
    print("TTFT:", round(result["ttft_ms"], 2), "ms")
    print("Total latency:", round(result["total_latency"], 3), "seconds")
    print("Generated tokens:", result["tokens"])
    print("Received chunks:", result["chunks"])
    print("Average ITL (inter-chunk):", round(result["average_itl_ms"], 2), "ms")
    print("Minimum ITL:", round(result["min_itl_ms"], 2), "ms")
    print("Maximum ITL:", round(result["max_itl_ms"], 2), "ms")
    print("Generation throughput:", round(result["generation_throughput"], 2), "tokens/sec")


print("\n--- Aggregate Results ---")
print("Concurrent requests:", NUM_REQUESTS)
print("Total generated tokens:", total_tokens)
print("Batch completion time:", round(batch_time, 3), "seconds")
print("Aggregate throughput:", round(aggregate_throughput, 2), "tokens/sec")


# Save results

with open("results/streaming_concurrent_results.csv", "w", newline="") as file:

    writer = csv.DictWriter(file, fieldnames=results[0].keys())

    writer.writeheader()
    writer.writerows(results)

print("\nResults saved to results/streaming_concurrent_results.csv")
