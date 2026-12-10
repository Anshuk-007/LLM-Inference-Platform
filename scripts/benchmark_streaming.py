import csv
import os
from datetime import datetime
import requests
import time
import json
import statistics

URL = "http://172.28.176.1:11434/api/generate"

data = {
    "model": "qwen2.5:7b",
    "prompt": "Explain how a neural network learns.",
    "stream": True,
    "keep_alive": "10m",
    "options": {
        "temperature": 0,
        "num_predict": 128
    }
}

start_time = time.perf_counter()

first_chunk_time = None
chunk_times = []
generated_text = ""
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
            generated_text += result["response"]

        if result.get("done"):
            final_result = result

end_time = time.perf_counter()

# Calculate metrics

total_latency = end_time - start_time

ttft = (
    first_chunk_time - start_time
    if first_chunk_time is not None
    else None
)

itl_values = [
    (chunk_times[i] - chunk_times[i - 1]) * 1000
    for i in range(1, len(chunk_times))
]

average_itl = (
    statistics.mean(itl_values)
    if itl_values
    else None
)

generated_tokens = final_result.get("eval_count", 0)

generation_time = final_result.get("eval_duration", 0) / 1e9

generation_throughput = (
    generated_tokens / generation_time
    if generation_time > 0
    else 0
)

print("\n--- Streaming Benchmark Results ---")

print("Generated tokens:", generated_tokens)
print("Received text chunks:", len(chunk_times))
print("Total request latency:", round(total_latency, 3), "seconds")
print("TTFT:", round(ttft * 1000, 2), "ms" if ttft else "N/A")
print("Average inter-chunk latency:",
      round(average_itl, 2), "ms" if average_itl else "N/A")
print("Generation throughput:",
      round(generation_throughput, 2), "tokens/sec")
print("Model loading time:",
      round(final_result.get("load_duration", 0) / 1e9, 3), "seconds")

print("Prompt processing time:",
      round(final_result.get("prompt_eval_duration", 0) / 1e9, 3), "seconds")

print("Prompt tokens:",
      final_result.get("prompt_eval_count", 0))
# Save benchmark results

os.makedirs("results", exist_ok=True)

csv_file = "results/streaming_results.csv"

row = {
    "timestamp": datetime.now().isoformat(),
    "total_latency": total_latency,
    "ttft_ms": ttft * 1000 if ttft else None,
    "average_inter_chunk_latency_ms": average_itl,
    "generated_tokens": generated_tokens,
    "received_chunks": len(chunk_times),
    "generation_throughput": generation_throughput,
    "model_loading_time": final_result.get("load_duration", 0) / 1e9,
    "prompt_processing_time": final_result.get("prompt_eval_duration", 0) / 1e9,
    "prompt_tokens": final_result.get("prompt_eval_count", 0)
}

file_exists = os.path.isfile(csv_file)

with open(csv_file, "a", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=row.keys())

    if not file_exists:
        writer.writeheader()

    writer.writerow(row)

print("\nResults saved to", csv_file)
