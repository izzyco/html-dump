# Concept buckets

32 cards across 16 buckets.

| bucket | title | cards |
|---|---|---|
| `inference_serving` | Serving the model | 2 |
| `kv_cache_memory` | KV cache and memory | 2 |
| `quantization` | Quantization and small models | 2 |
| `architectures` | Architecture families | 2 |
| `tokenization` | Tokenization and tooling | 2 |
| `training_scaling` | Training and scaling | 2 |
| `post_training_rlhf` | Post-training | 2 |
| `data_pipeline` | Data pipeline | 2 |
| `retrieval_rag` | Retrieval and RAG | 2 |
| `agents_tools` | Agents and tools | 2 |
| `evaluation` | Evaluation | 2 |
| `observability_mlops` | Observability and MLOps | 2 |
| `security_safety` | Security and safety | 2 |
| `economics_cost` | Economics and cost | 2 |
| `hardware_infra` | Hardware and infrastructure | 2 |
| `open_questions` | Open questions | 2 |

## Card titles by bucket

### Serving the model

- **llm-d seven-component serving architecture** — llm-d is a blueprint that splits LLM serving into seven pluggable parts—traffic cop, model runners, memory man
- **Inference optimization stack for TTS (Bark)** — You flip a few switches—faster attention, smaller numbers, offloading—to make a text-to-speech model run quick

### KV cache and memory

- **Production gap in KV cache compression: throughput and latency regressions** — Shrinking the model's memory notes can paradoxically make answers slower and longer — you have to test the who
- **Hybrid attention for agent-scale long context** — The model gets a memory trick that lets it read a million tokens without the memory bill exploding, which is w

### Quantization and small models

- **FP8/INT8/INT4 quantization accuracy-performance tradeoffs** — Squeezing models to 8-bit or even 4-bit barely hurts their answers, and the best squeeze depends on your hardw
- **Quantization method selection guide by goal** — A cheat sheet that tells you which model-shrinking tool to grab depending on whether you want easy setup, fine

### Architecture families

- **Mamba-3 and hybrid linear-attention models** — Pure linear models are fast but forgetful at lookup tasks; mixing a few attention layers in gives you both spe
- **Hybrid-head language model architecture** — The model mixes two ways of reading text—one for detail, one for long-range memory—to be faster and smarter.

### Tokenization and tooling

- **Tokenizer throughput as a scaling bottleneck** — The step that chops text into tokens can become the slowest part of your AI pipeline, so they rebuilt it to be
- **Transformers.js v4: running transformers in the browser via NPM** — You can now run AI models directly in someone's web browser instead of paying for a server to do it.

### Training and scaling

- **Ulysses sequence parallelism for million-token training** — Chop one gigantic document into pieces, give each GPU a piece, and have them talk just enough to train on the 
- **Avoiding FSDP memory blow-up from MoE expert materialization** — The training kept loading every expert into memory at once and running out of room, so they spread the work ou

### Post-training

- **Train-inference logprob mismatch in RL rollouts** — If the calculator the AI uses during practice gives slightly different answers than during training, the whole
- **RL training Qwen 4 for cyber defense with TRL** — They taught the Qwen 4 model to defend against cyber attacks by rewarding it when it does the right thing.

### Data pipeline

- **Vector DB vs feature store latency/freshness/cost tradeoffs** — Fast similarity search costs memory; cheap compressed indexes cost accuracy—pick based on which tradeoff you c
- **Tokenizer encode/decode scaling measured** — They timed how fast the text-chopping tool works on short and long texts, and published the numbers.

### Retrieval and RAG

- **Training multi-vector (ColBERT-style) embedding models** — Instead of summarizing a document into one vector, you keep a vector per word and match them more precisely.
- **Binary and scalar embedding quantization for retrieval** — Shrink the long number lists that represent documents into tiny versions so search over millions of documents 

### Agents and tools

- **High-throughput 12B computer-use agent (Holotron)** — It's an AI that can click around a computer screen on its own, and it's built to run many copies at once.
- **High-throughput computer-use agent via hybrid SSM** — A 12B model that controls a computer, built with a faster memory-efficient architecture so it can act quickly.

### Evaluation

- **Edge-budgeted SLM evaluation protocol** — It's a standardized obstacle course for small AI models that mimics a phone's limits, so you can see which one
- **SAEBench: standardized SAE evaluation suite** — It's a standardized report card for the tools that decode what AI models are thinking, showing that old scorin

### Observability and MLOps

- **torch.profiler basics for PyTorch profiling** — It's a stopwatch that tells you exactly which line of your model's code is eating the time.
- **Profiling attention layers in PyTorch** — A guide to using a stopwatch tool that shows exactly where your transformer model wastes time inside its atten

### Security and safety

- **Three deployment-time amplifiers of prompt injection** — The danger grows when the AI mixes everything into one stream, remembers poisoned notes forever, and can act o
- **Customizable multimodal content safety classification** — A safety checker that can look at pictures and text in many languages and be configured with your own rules fo

### Economics and cost

- **Weighted multi-factor smart routing with classifier cost** — Your gateway picks the best-priced reliable model for each request, and the tiny 'which model?' decision itsel
- **Benchmark-driven LLM deployment configuration selection on SageMaker** — Test many server setups and pick the cheapest one that's still fast enough, instead of guessing.

### Hardware and infrastructure

- **Gaudi2 vs A100 accelerator benchmarking** — A challenger chip to Nvidia's GPUs runs popular AI models about twice as fast in these tests.
- **WebGPU kernel library for local AI inference** — A toolbox of ready-made GPU building blocks so AI can run fast inside your web browser.

### Open questions

- **Mamba adoption gap despite efficiency** — Mamba was faster on paper and performed well, but the industry mostly stuck with Transformers anyway—efficienc
- **Large-scale paper reproduction program** — Scientists tried to redo thousands of published AI experiments from scratch to see which ones actually work as
