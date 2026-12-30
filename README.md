# LLM Inference Performance Engineering Platform

An experimental platform for deploying, benchmarking, monitoring, and analyzing Large Language Model (LLM) inference performance.

The project investigates how inference performance changes under different workloads, concurrency levels, streaming configurations, and runtime settings. It focuses on latency, throughput, GPU utilization, memory consumption, and power draw.

## Project Objectives

- Benchmark sequential and concurrent LLM inference workloads.
- Measure Time to First Token (TTFT), latency, and generation throughput.
- Analyze streaming inference performance.
- Investigate request concurrency and parallel sequence capacity.
- Monitor GPU utilization, VRAM consumption, temperature, and power draw.
- Understand KV cache allocation and its relationship with parallel inference.
- Explore inference optimization techniques such as batching, quantization, and memory management.
- Compare inference engines and serving architectures.

## Current Architecture

```text
                               Windows Host
                      |
              Ollama Inference Server
                      |
                   llama.cpp
                      |
              NVIDIA RTX 5060 GPU
                      |
                 LLM Inference
                      |
                   HTTP API
                      |
              Ubuntu 26.04 (WSL2)
                      |
          +-----------+-----------+
          |                       |
    Benchmark Scripts       Monitoring Layer
          |                       |
    Performance Metrics    +------+------+
          |                |             |
      CSV Results      GPU Exporter  Inference Exporter
                           |             |
                       NVIDIA-SMI    Ollama API
                           |             |
                           +------+------+
                                  |
                              Prometheus
                                  |
                               Grafana
                                  |
                         Monitoring Dashboard
```

## Hardware and Environment

| Component | Configuration |
|---|---|
| Operating System | Windows + Ubuntu 26.04 (WSL2) |
| GPU | NVIDIA RTX 5060 Laptop GPU |
| GPU Memory | 8 GB |
| System RAM | 16 GB |
| Python | 3.12 |
| Inference Runtime | Ollama |
| Inference Backend | llama.cpp |
| Model | Qwen2.5 7B |
| Model Quantization | Q4_K_M |
| Benchmarking | Python, Requests |
| Version Control | Git and GitHub |

## Model Configuration

The primary model used in the experiments is Qwen2.5 7B.

| Parameter | Value |
|---|---|
| Model | Qwen2.5 7B |
| Parameters | Approximately 7.6 billion |
| Quantization | Q4_K_M |
| Model Size | Approximately 4.8 GB |
| Transformer Layers | 28 |
| Attention Heads | 28 |
| KV Heads | 4 |
| Default Context Configuration | 4096 tokens |

## Project Structure

```text
LLM-Inference-Platform/
│
├── benchmarks/
├── experiments/
│
├── monitoring/
│   ├── gpu_exporter.py
│   ├── inference_metrics.py
│   └── prometheus/
│       └── prometheus.yml
│
├── docs/
│   └── project_overview.md
│
├── results/
│   ├── benchmark_results.csv
│   ├── streaming_results.csv
│   ├── streaming_concurrent_results.csv
│   ├── gpu_metrics.csv
│   └── gpu_parallel2.csv
│
├── scripts/
│   ├── test_inference.py
│   ├── benchmark_sequential.py
│   ├── benchmark_concurrent.py
│   ├── benchmark_streaming.py
│   └── benchmark_streaming_concurrent.py
│
├── .gitignore
├── README.md
└── requirements.txt
```

## Implemented Experiments

### 1. Basic Inference Testing

Implemented a Python client communicating with the Ollama API.

Collected:
- Total request duration
- Model loading time
- Prompt processing time
- Generated token count
- Generation throughput

### 2. Sequential Benchmarking

Executed three sequential inference requests using the same prompt and generation configuration.

Configuration:
- 128 generated tokens per request
- Temperature: 0
- Model kept alive between requests

Results:

| Request | Latency | Generation Throughput |
|---|---:|---:|
| 1 (Cold) | 10.946 s | 53.48 tok/s |
| 2 (Warm) | 2.666 s | 49.00 tok/s |
| 3 (Warm) | 2.659 s | 49.00 tok/s |

The first request includes model loading overhead. Subsequent requests represent warm inference.

### 3. Concurrent Inference Benchmarking

Investigated the effect of increasing simultaneous client requests.

A preliminary experiment with one parallel sequence configured in Ollama produced:

| Concurrent Requests | Average Latency | Aggregate Throughput |
|---|---:|---:|
| 1 | 2.50 s | 51.16 tok/s |
| 2 | 4.74 s | 53.98 tok/s |
| 5 | 10.07 s | 63.55 tok/s |

Aggregate throughput increased with concurrency in this run, while individual request latency also increased.

These measurements are preliminary and have not been statistically validated.

### 4. Parallel Sequence Configuration

Investigated Ollama's `OLLAMA_NUM_PARALLEL` configuration.

Compared one and two parallel sequence configurations.

| Configuration | One Sequence | Two Sequences |
|---|---:|---:|
| Maximum Sequences | 1 | 2 |
| Context Allocation | 4096 | 8192 |
| Context per Sequence | 4096 | 4096 |
| KV Cache | 224 MiB | 448 MiB |
| Model GPU Buffer | 4168.09 MiB | 4168.09 MiB |

A preliminary two-request comparison produced:

| Metric | One Sequence | Two Sequences |
|---|---:|---:|
| Average Latency | 3.747 s | 6.729 s |
| Batch Completion Time | 4.743 s | 6.732 s |
| Aggregate Throughput | 53.98 tok/s | 38.03 tok/s |

The measurements came from separate runs. They do not establish that increasing parallel sequence capacity inherently reduces throughput.

### 5. Streaming Inference Benchmarking

Implemented streaming inference using Ollama's streaming API.

Metrics collected:
- Time to First Token (TTFT)
- Total request latency
- Average inter-chunk latency
- Generated tokens
- Received response chunks
- Generation throughput
- Model loading time
- Prompt processing time

Warm single-request result:

| Metric | Result |
|---|---:|
| Generated Tokens | 128 |
| Total Latency | 2.663 s |
| TTFT | 286.6 ms |
| Average Inter-chunk Latency | 18.7 ms |
| Generation Throughput | 53.89 tok/s |

Cold single-request result:

| Metric | Result |
|---|---:|
| Generated Tokens | 128 |
| Total Latency | 7.981 s |
| TTFT | 5860.29 ms |
| Model Loading Time | 5.672 s |
| Generation Throughput | 60.38 tok/s |

The cold-start result includes model loading overhead.

### 6. Concurrent Streaming Benchmarking

Implemented two simultaneous streaming requests.

Results:

| Metric | Request 1 | Request 2 |
|---|---:|---:|
| TTFT | 361.55 ms | 359.64 ms |
| Total Latency | 2.824 s | 2.820 s |
| Generated Tokens | 128 | 128 |
| Average Inter-chunk Latency | 19.36 ms | 19.36 ms |
| Generation Throughput | 52.05 tok/s | 52.06 tok/s |

Aggregate results:

| Metric | Result |
|---|---:|
| Concurrent Requests | 2 |
| Total Generated Tokens | 256 |
| Batch Completion Time | 2.825 s |
| Aggregate Throughput | 90.62 tok/s |

Aggregate throughput represents combined output from both requests. It should not be confused with individual request generation throughput.

Note: Response chunks are not guaranteed to correspond one-to-one with generated tokens. Inter-chunk latency is therefore used as a proxy rather than an exact token-level ITL measurement.

## GPU Monitoring and Telemetry

Implemented a real-time GPU and LLM inference monitoring pipeline using Prometheus and Grafana.

### Monitoring Architecture

The monitoring system consists of three main components:

- **GPU Exporter:** Collects GPU telemetry using NVIDIA-SMI.
- **Inference Exporter:** Sends inference requests to the Ollama API and collects LLM performance metrics.
- **Prometheus:** Scrapes and stores metrics exposed by both exporters.

Grafana is used to visualize the collected metrics through a unified monitoring dashboard.

### GPU Metrics

The GPU exporter runs on port `8001` and collects:

| Metric | Description |
|---|---|
| `gpu_utilization_percent` | GPU utilization percentage |
| `gpu_memory_used_mb` | GPU memory consumption |
| `gpu_memory_total_mb` | Total GPU memory |
| `gpu_temperature_celsius` | GPU temperature |
| `gpu_power_watts` | GPU power consumption |

### LLM Inference Metrics

The inference exporter runs on port `8002` and continuously sends requests to the local Ollama inference server.

It collects:

| Metric | Description |
|---|---|
| `llm_requests_total` | Total successful inference requests |
| `llm_request_latency_seconds` | Total request latency distribution |
| `llm_ttft_seconds` | Time to first non-empty streaming response chunk |
| `llm_generated_tokens_total` | Total generated tokens |
| `llm_generation_throughput_tokens_per_second` | Model generation throughput |

The inference exporter uses Ollama's response metadata to calculate generation throughput.

The exporter currently generates synthetic monitoring traffic using a fixed prompt at five-second intervals. It does not yet capture metrics from arbitrary application or user-generated inference requests.

### Prometheus Configuration

Prometheus runs on port `9090` and scrapes both exporters at two-second intervals.

| Exporter | Target |
|---|---|
| GPU Exporter | localhost:8001 |
| Inference Exporter | localhost:8002 |

### Grafana Dashboard

Grafana runs on port `3000` and provides a unified dashboard containing:

- GPU utilization
- GPU memory usage
- GPU power consumption
- GPU temperature
- Total GPU memory
- Total LLM inference requests
- LLM generation throughput
- Average time to first token
- Average request latency

This provides visibility into GPU resource utilization and local LLM inference performance.

### Extended GPU Telemetry

An additional dataset is available at:

`results/gpu_parallel2.csv`

The dataset contains approximately 54,319 records collected across multiple monitoring sessions between December 8 and December 10, 2026.

Verified peak observations:

| Metric | Maximum Observed |
|---|---:|
| GPU Utilization | 97% |
| GPU Power Draw | 85.68 W |

Selected observations:

| GPU Utilization | Power Draw |
|---:|---:|
| 94% | 85.68 W |
| 97% | 83.32 W |
| 95% | 77.65 W |
| 95% | 61.02 W |
| 95% | 57.50 W |

These are peak observations across multiple sessions, not measurements from a single controlled benchmark.

## Performance Metrics

| Metric | Description |
|---|---|
| TTFT | Time taken to receive the first streaming response chunk |
| Total Latency | Total time taken to complete a request |
| ITL Proxy | Time between consecutive response chunks |
| Generation Throughput | Generated tokens per second for an individual request |
| Aggregate Throughput | Total generated tokens divided by batch completion time |
| GPU Utilization | Percentage of GPU activity |
| VRAM Usage | GPU memory consumption |
| Power Draw | GPU power consumption in watts |

## Running the Project

### 1. Clone the Repository

```bash
git clone https://github.com/Anshuk-007/LLM-Inference-Platform.git

cd LLM-Inference-Platform
```

### 2. Create a Virtual Environment

```bash
uv venv
source .venv/bin/activate
```

Alternatively:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Start Ollama

Ensure Ollama is running on the Windows host and that the WSL environment can access its API.

The current benchmark scripts use:

```text
http://172.28.176.1:11434
```

This address is specific to the current WSL network configuration and may need adjustment on another machine.

### 5. Run Benchmarks

Basic inference:

```bash
python scripts/test_inference.py
```

Sequential benchmarking:

```bash
python scripts/benchmark_sequential.py
```

Concurrent benchmarking:

```bash
python scripts/benchmark_concurrent.py
```

Streaming benchmarking:

```bash
python scripts/benchmark_streaming.py
```

Concurrent streaming:

```bash
python scripts/benchmark_streaming_concurrent.py
```

Results are stored in the `results/` directory.

## Current Limitations

- Experiments are conducted on a single consumer laptop GPU.
- Benchmark results are preliminary and require repeated controlled trials.
- GPU telemetry currently spans multiple monitoring sessions.
- Client concurrency and internal inference batching are different concepts.
- Streaming response chunks are not guaranteed to represent individual tokens.
- Performance can vary with GPU clocks, system load, model loading state, and runtime configuration.

## Future Work

- Correlate GPU metrics with individual inference requests.
- Investigate continuous batching and request scheduling.
- Analyze KV cache memory consumption under different workloads.
- Experiment with quantization and KV cache precision.
- Compare Ollama/llama.cpp with vLLM.
- Investigate PyTorch Profiler and CUDA performance analysis.
- Develop reproducible benchmarking and experiment automation.
- Evaluate inference performance under larger concurrent workloads.
- Explore automated performance analysis and bottleneck identification.

## Author

**Anshuk Chaturvedi**

GitHub: [Anshuk-007](https://github.com/Anshuk-007)

---

This project is an ongoing exploration of LLM inference systems, performance engineering, GPU resource utilization, and inference optimization.