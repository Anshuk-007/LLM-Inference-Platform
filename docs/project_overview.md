LLM Inference Performance Engineering Platform
1. Project Objective
The objective of this project is to build an experimental platform for deploying, benchmarking, monitoring, and analyzing Large Language Model (LLM) inference performance.

The project focuses on understanding how inference systems behave under different workloads and how factors such as concurrency, GPU resources, batching, and KV cache affect performance.
2. Hardware
- GPU: NVIDIA RTX 5060 Laptop GPU
- VRAM: 8 GB
- System RAM: 16 GB
- Operating System: Windows with WSL2 Ubuntu
3. Technology Stack
| Component | Technology |

|---|---|

| Development environment | Ubuntu 26.04 on WSL2 |

| Programming language | Python 3.12 |

| Deep learning framework | PyTorch 2.11 |

| Model serving | Ollama |

| Inference backend | llama.cpp |

| Model | Qwen2.5 7B (Q4_K_M) |

| Benchmarking | Python, Requests |

| GPU monitoring | NVIDIA-SMI |

| Data storage | CSV |
4. Current Architecture
The current inference architecture:

Ubuntu Python Benchmark Client

&#x20;         ↓ HTTP API

Windows Ollama Server

&#x20;         ↓

llama.cpp Inference Backend

&#x20;         ↓

NVIDIA RTX 5060 GPU

5. Implemented Components
- WSL2 Ubuntu development environment.
- Python virtual environment.
- PyTorch CUDA verification.
- Ollama model deployment.
- Python-based inference client.
- Sequential benchmarking.
- Concurrent benchmarking with 1, 2, and 5 simultaneous requests.
- Windows-side GPU monitoring using NVIDIA-SMI.
6. Future Development
- Improve experimental data collection.
- Investigate request scheduling and batching.
- Understand and investigate KV cache behavior.
- Analyze GPU memory consumption.
- Study quantization and its performance implications.
- Explore vLLM as an alternative inference engine.
- Implement a monitoring dashboard using Prometheus and Grafana.
7. Project Scope
This is an experimental inference performance engineering project. Its purpose is to understand, measure, and analyze LLM serving systems rather than simply deploy a chatbot.
8. Baseline Inference Runner Configuration
Runtime Configuration
The Qwen2.5 7B model was loaded using Ollama 0.40.21 with the llama.cpp inference backend.

Verified runner configuration from startup logs:

| Parameter | Observed Value |

|---|---:|

| Model | Qwen2.5 7B |

| Quantization | Q4_K_M |

| Maximum parallel sequences (n_seq_max) | 1 |

| Processing slots (n_slots) | 1 |

| Context length (n_ctx_seq) | 4096 tokens |

| Batch size (n_batch) | 512 |

| Micro-batch size (n_ubatch) | 512 |

| GPU layers offloaded | 29/29 |
GPU Memory Allocation
| Component | GPU Memory |

|---|---:|

| Model weights buffer | 4168.09 MiB |

| KV cache | 224.00 MiB |

| Compute buffer | 143.01 MiB |

The KV cache uses FP16 precision:
- Key cache: 112 MiB
- Value cache: 112 MiB
- Total: 224 MiB
This matches the theoretical KV cache estimate for one sequence with a 4096-token context.
Key Finding
The runner initially initialized with one processing slot and a maximum sequence capacity of one (n_seq_max=1).

This establishes the baseline for investigating inference concurrency and scheduling.

Client-side concurrent requests do not necessarily mean the model processes multiple sequences simultaneously. The inference server manages request scheduling internally.
Next Investigation
Increase the configured parallel sequence capacity to two and inspect:
- Whether n_seq_max and n_slots change.
- How KV cache allocation changes.
- Whether GPU memory consumption increases.
- Whether request latency and aggregate throughput change.
Only change the parallel sequence configuration for this experiment, keeping the model and other settings constant.
9. Parallel Sequence Experiment: 1 vs. 2
Configuration
Changed the Windows Ollama server environment variable:

OLLAMA_NUM_PARALLEL=2

Ollama 0.40.21 successfully initialized the Qwen2.5 7B runner with two parallel sequences.
Observed Results
| Parameter | Baseline (1 sequence) | Parallel (2 sequences) |

|---|---:|---:|

| n_seq_max | 1 | 2 |

| n_slots | 1 | 2 |

| n_ctx | 4096 | 8192 |

| n_ctx_seq | 4096 | 4096 |

| KV cache | 224 MiB | 448 MiB |

| K cache (FP16) | 112 MiB | 224 MiB |

| V cache (FP16) | 112 MiB | 224 MiB |

| Model GPU buffer | 4168.09 MiB | 4168.09 MiB |

| Compute buffer | 143.01 MiB | 143.01 MiB |
Key Findings
1. The runner now supports two parallel sequences.

2. Two processing slots were initialized.

3. Total context allocation doubled from 4096 to 8192 tokens.

4. KV cache allocation doubled from 224 MiB to 448 MiB.

5. Model weight allocation remained unchanged.
Interpretation
Increasing parallel sequence capacity increases KV cache memory requirements while leaving model weight allocation unchanged.

This experiment verifies the runtime configuration change. It does not yet establish whether throughput improves.
10. Concurrency Experiment and GPU Monitoring
10.1 Experiment Objective
The objective was to investigate how increasing Ollama's parallel sequence capacity affects inference performance and GPU resource utilization.

Two configurations were examined:
- Configuration A: 1 parallel sequence.
- Configuration B: 2 parallel sequences.
The model, Qwen 2.5 7B (Q4_K_M), remained unchanged.
10.2 Server Configuration Comparison
| Parameter | 1 Sequence | 2 Sequences |

|---|---:|---:|

| n_seq_max | 1 | 2 |

| n_slots | 1 | 2 |

| n_ctx | 4096 | 8192 |

| n_ctx_seq | 4096 | 4096 |

| KV cache | 224 MiB | 448 MiB |

| K cache | 112 MiB | 224 MiB |

| V cache | 112 MiB | 224 MiB |

| Model GPU buffer | 4168.09 MiB | 4168.09 MiB |

| Compute buffer | 143.01 MiB | 143.01 MiB |

The two-sequence configuration doubled the KV cache allocation while keeping the context allocation per sequence unchanged.
10.3 Concurrent Benchmark Results
Two simultaneous HTTP requests were tested under both configurations.

| Metric | 1 Sequence | 2 Sequences |

|---|---:|---:|

| Concurrent requests | 2 | 2 |

| Average request latency | 3.747 s | 6.729 s |

| Batch completion time | 4.743 s | 6.732 s |

| Total generated tokens | 256 | 256 |

| Aggregate throughput | 53.98 tok/s | 38.03 tok/s |

In this particular comparison, the two-sequence configuration recorded lower aggregate throughput and higher latency.

However, these measurements came from separate runs. Differences in GPU clock behaviour, system load and other runtime conditions may have affected the results.

Therefore, this experiment does not establish that increasing parallel sequence capacity inherently reduces throughput.
10.4 GPU Monitoring
GPU telemetry was collected using NVIDIA GPU monitoring utilities on the Windows host.

The recorded CSV file contained 199 samples.

Overall measurements:

| Metric | Average | Maximum |

|---|---:|---:|

| GPU utilization | 2.13% | 95% |

| VRAM usage | 7052.93 MiB | 7426 MiB |

| GPU temperature | 44.12°C | 54°C |

| Power draw | 7.45 W | 85.68 W |

Active GPU samples were isolated using a utilization threshold of 10%.

There were 9 active samples.

| Metric | Active Sample Average | Maximum |

|---|---:|---:|

| GPU utilization | 34.22% | 95% |

| VRAM usage | 7243.11 MiB | 7425 MiB |

| GPU temperature | 46.89°C | 54°C |

| Power draw | 28.47 W | 85.68 W |
10.5 Extended GPU Telemetry Analysis
An additional GPU telemetry dataset was collected using NVIDIA-SMI on the Windows host and stored in results/gpu_parallel2.csv.

The dataset contains approximately 54,319 lines, spanning multiple monitoring sessions between December 8 and December 10, 2026.

Peak observations across the collected sessions:
Metric	Maximum observed
GPU utilization	97%
GPU power draw	85.68 W
Selected high-power observations:
GPU utilization	Power draw
94%	85.68 W
97%	83.32 W
95%	77.65 W
95%	61.02 W
95%	57.50 W
Interpretation and limitations
- GPU utilization reached 97% in the collected dataset.
- The maximum recorded power draw was 85.68 W.
- The maximum utilization and maximum power draw occurred in separate observations.
- The dataset spans multiple monitoring sessions and must not be interpreted as one controlled benchmark run.
- These peak values describe the collected telemetry; they do not establish a direct performance relationship between GPU power and inference throughput.
This extended dataset provides additional telemetry for investigating GPU utilization and power consumption under different workloads.
10.6 Observations
1. GPU utilization reached 95% during the recorded monitoring period.

2. Maximum VRAM consumption reached approximately 7.25 GiB, indicating substantial memory usage.

3. GPU temperature remained below 54°C in the collected samples.

4. GPU utilization was intermittent, with only 9 of 199 samples reaching at least 10% utilization.

5. Increasing parallel sequence capacity doubled the allocated KV cache from 224 MiB to 448 MiB.

6. Higher server parallelism did not produce higher throughput in the particular benchmark run.

These observations describe the collected measurements and should not be interpreted as universal performance characteristics.
10.7 Current Limitations
The current benchmark implementation measures:
- HTTP request latency.
- Total batch completion time.
- Generated token count.
- Aggregate generation throughput.
- GPU utilization.
- VRAM consumption.
- GPU temperature.
- GPU power draw.
The following measurements and capabilities are not yet implemented:
- Time to First Token (TTFT).
- Inter-Token Latency (ITL).
- Request queueing and waiting time.
- Detailed scheduling and batching analysis.
- Automated experiment comparison and reporting.
- Prometheus and Grafana monitoring.
- Comparison against additional inference engines.
10.8 Current Project Status
The initial experimental environment is operational.

The project currently supports local LLM inference, sequential and concurrent benchmarking, server configuration inspection, CSV-based result storage and GPU telemetry collection.

The next development milestone is request-level performance instrumentation, particularly TTFT, ITL and request waiting time. These measurements will help distinguish actual model generation performance from request scheduling and queueing delays.