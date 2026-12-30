import json
import time
import requests

from prometheus_client import Counter, Histogram, Gauge, start_http_server

OLLAMA_URL = "http://172.28.176.1:11434/api/generate"
MODEL = "qwen2.5:7b"

REQUESTS = Counter(
    "llm_requests_total",
    "Total successful LLM inference requests"
)

LATENCY = Histogram(
    "llm_request_latency_seconds",
    "Total inference request latency"
)

TTFT = Histogram(
    "llm_ttft_seconds",
    "Time to first generated response chunk"
)

GENERATED_TOKENS = Counter(
    "llm_generated_tokens_total",
    "Total actual generated tokens reported by Ollama"
)

THROUGHPUT = Gauge(
    "llm_generation_throughput_tokens_per_second",
    "Actual model generation throughput"
)


def run_inference():
    payload = {
        "model": MODEL,
        "prompt": "Explain how transformer models work in simple terms.",
        "stream": True
    }

    start_time = time.perf_counter()
    first_token_time = None
    final_data = None

    try:
        with requests.post(
            OLLAMA_URL,
            json=payload,
            stream=True,
            timeout=300
        ) as response:

            response.raise_for_status()

            for line in response.iter_lines():
                if not line:
                    continue

                data = json.loads(line)

                if first_token_time is None and data.get("response"):
                    first_token_time = time.perf_counter()

                if data.get("done"):
                    final_data = data
                    break

        if final_data is None:
            raise RuntimeError("Ollama did not return a final response.")

        end_time = time.perf_counter()

        token_count = final_data.get("eval_count", 0)
        eval_duration = final_data.get("eval_duration", 0)

        total_latency = end_time - start_time

        REQUESTS.inc()
        LATENCY.observe(total_latency)
        GENERATED_TOKENS.inc(token_count)

        if first_token_time is not None:
            TTFT.observe(first_token_time - start_time)

        if eval_duration > 0:
            throughput = token_count / (eval_duration / 1_000_000_000)
            THROUGHPUT.set(throughput)
        else:
            throughput = 0

        print(f"Generated tokens: {token_count}", flush=True)
        print(f"Total latency: {total_latency:.2f}s", flush=True)
        print(f"Generation throughput: {throughput:.2f} tokens/s", flush=True)

    except Exception as error:
        print(f"Inference error: {error}", flush=True)


if __name__ == "__main__":
    start_http_server(8002)
    print("Inference metrics exporter running on port 8002", flush=True)

    while True:
        run_inference()
        time.sleep(5)
