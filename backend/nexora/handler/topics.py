"""Topic list for practice without a resume or job description. Add topics and subtopics here; nothing else changes."""

from __future__ import annotations

import random


def _topic(label: str, *subtopics: str) -> dict:
    return {"label": label, "subtopics": list(subtopics)}


TOPICS = {
    # ---- foundations
    "llm_fundamentals": _topic(
        "LLM fundamentals",
        "tokenization (BPE, SentencePiece) and its pitfalls", "context windows and their limits",
        "sampling parameters (temperature, top-p, top-k)", "logits, softmax and decoding strategies (greedy, beam)",
        "emergent abilities and scaling laws", "encoder vs decoder vs encoder-decoder models", "model selection and trade-offs (size, cost, latency, quality)"),
    "fine_tuning": _topic(
        "Fine-tuning & PEFT",
        "when to fine-tune vs prompt vs RAG", "LoRA and QLoRA", "instruction tuning and dataset quality",
        "catastrophic forgetting", "full fine-tuning vs parameter-efficient methods", "continued pre-training on domain data",
        "distillation and small specialist models"),
    "alignment": _topic(
        "Alignment & RLHF",
        "RLHF pipeline and reward models", "DPO and preference optimization", "constitutional AI and RLAIF",
        "reward hacking and sycophancy", "preference data collection quality", "refusals and over-refusal trade-offs"),
    "reasoning_models": _topic(
        "Reasoning models",
        "chain-of-thought and why it helps", "reasoning models vs standard models", "self-consistency and majority voting",
        "tree/graph-of-thought and search", "test-time compute scaling", "when reasoning hurts latency and cost"),

    "transformer_architecture": _topic(
        "Transformer architecture",
        "self-attention and multi-head attention", "positional encodings (RoPE, ALiBi)", "KV cache and why it matters",
        "mixture-of-experts models", "attention variants (grouped-query, sliding window, flash attention)",
        "why attention cost grows with context length"),
    "training_data": _topic(
        "Pre-training & data",
        "pre-training data curation and deduplication", "data quality filtering and decontamination",
        "scaling data vs model size", "tokenizer training and vocabulary choices",
        "building instruction and evaluation datasets", "data licensing and consent"),

    # ---- prompting & context
    "prompting": _topic(
        "Prompt engineering",
        "zero-shot, few-shot and example selection", "system prompts and instruction hierarchy",
        "prompt versioning and regression testing", "prompt compression and token budgeting",
        "prompt templates and parameterization", "handling long or conflicting instructions"),
    "structured_output": _topic(
        "Structured output",
        "JSON mode and schema-constrained decoding", "function/tool calling reliability", "validating and repairing LLM output",
        "parsing failures and retries", "designing tool schemas for LLMs"),
    "context_memory": _topic(
        "Context & memory",
        "long-context vs RAG trade-offs", "lost-in-the-middle problem", "conversation memory strategies",
        "summarization and context compression", "short-term vs long-term agent memory", "context caching"),

    # ---- retrieval
    "embeddings_vectordb": _topic(
        "Embeddings & vector DBs",
        "choosing an embedding model", "similarity metrics (cosine, dot, L2)", "ANN indexes (HNSW, IVF, PQ)",
        "vector DB selection and trade-offs", "embedding drift and re-indexing", "fine-tuning embeddings",
        "dimensionality and quantization of embeddings"),
    "rag": _topic(
        "RAG & retrieval",
        "chunking strategies", "hybrid search (BM25 + vectors)", "reranking and cross-encoders",
        "retrieval quality failures", "index freshness and incremental updates", "metadata filtering and access control",
        "citations and source attribution"),
    "advanced_rag": _topic(
        "Advanced RAG",
        "query rewriting and decomposition", "multi-hop and agentic RAG", "GraphRAG and knowledge graphs",
        "multimodal and table-heavy document RAG", "RAG over structured data (text-to-SQL)", "evaluating RAG end to end"),

    # ---- agents
    "agents_tools": _topic(
        "Agent fundamentals",
        "agent architectures (ReAct, plan-and-execute, reflection)", "workflow vs autonomous agent trade-offs",
        "agent memory and state", "agent evaluation and tracing", "computer-use and browser agents",
        "failure modes of agents in production"),
    "agent_tools_functions": _topic(
        "Agent tools & functions",
        "designing tool and function schemas for LLMs", "tool selection and routing errors", "parallel vs sequential tool calls",
        "handling tool errors, timeouts and retries", "validating tool outputs before the agent uses them",
        "tool overload: too many tools in context", "function calling reliability across models"),
    "agent_loops": _topic(
        "Agent loops & termination",
        "detecting and breaking infinite agent loops", "max-iteration, token and time budgets", "stopping conditions and goal verification",
        "repeated tool-call and stuck-state detection", "replanning and recovery after failed steps",
        "cost and latency blowup in long-running loops"),
    "agent_safety": _topic(
        "Agent mitigation & safety",
        "least-privilege permissions for agent tools", "human approval for high-risk actions", "sandboxing and side-effect rollback",
        "idempotency and safe retries for agent actions", "indirect prompt injection through tool outputs",
        "kill switches, audit logs and action guardrails"),
    "multi_agent": _topic(
        "Multi-agent systems",
        "multi-agent patterns (supervisor, swarm, debate)", "workflow vs autonomous agent trade-offs",
        "LangChain / LangGraph / LlamaIndex trade-offs", "state management and checkpointing",
        "agent-to-agent communication"),
    "agent_planning": _topic(
        "Agent planning & orchestration",
        "task decomposition and planning quality", "durable execution for long-running agent workflows",
        "routing between specialist agents and tools", "human-in-the-loop checkpoints",
        "handling partial failure in multi-step workflows", "evaluating plans before executing them"),
    "mcp_protocols": _topic(
        "MCP & protocols",
        "Model Context Protocol architecture", "MCP vs plain function calling", "securing MCP servers and tool access",
        "A2A and agent interoperability", "designing tool catalogs at scale"),

    # ---- reliability & safety
    "hallucination": _topic(
        "Hallucination",
        "root causes of hallucination", "detecting hallucinations", "grounding and citations",
        "self-consistency and verification chains", "abstention and uncertainty handling",
        "hallucination in RAG vs closed-book", "measuring hallucination rate"),
    "mitigation_safety": _topic(
        "Guardrails & mitigation",
        "input and output guardrails", "content moderation and toxicity filters", "jailbreaks and red-teaming",
        "bias and fairness mitigation", "output validation and fallbacks", "balancing safety and helpfulness"),
    "security_privacy": _topic(
        "Security & privacy",
        "direct and indirect prompt injection", "PII and data leakage", "data poisoning and backdoors",
        "model extraction and inversion", "securing agents and tool permissions", "secrets and tenant isolation",
        "OWASP Top 10 for LLM applications"),
    "responsible_ai": _topic(
        "Responsible AI",
        "EU AI Act and regulatory compliance", "model cards and documentation", "explainability of LLM outputs",
        "copyright, licensing and IP risk", "AI governance and risk assessment", "human oversight and accountability"),

    # ---- evaluation & operations
    "evaluation": _topic(
        "Evaluation",
        "building golden datasets", "LLM-as-judge pitfalls and bias", "RAG metrics (faithfulness, relevance, recall)",
        "offline vs online evaluation", "regression testing prompts and models", "human evaluation and annotation quality",
        "evaluating agents and multi-step tasks"),
    "benchmarks_metrics": _topic(
        "Benchmarks & metrics",
        "perplexity, BLEU, ROUGE and their limits", "MMLU, HumanEval and other public benchmarks",
        "benchmark contamination and saturation", "arena-style and preference-based ranking",
        "task-specific metrics design", "statistical significance in evals"),
    "observability": _topic(
        "Observability",
        "tracing LLM and agent calls", "token, cost and latency monitoring", "drift detection",
        "user feedback loops", "debugging a bad production answer", "alerting and SLOs for LLM apps",
        "logging prompts safely (PII)"),
    "llmops": _topic(
        "LLMOps & deployment",
        "CI/CD for prompts and models", "A/B tests, canaries and shadow deployments", "model and prompt registries",
        "handling provider model upgrades and deprecations", "feature flags and rollback", "environment parity and reproducibility"),

    # ---- performance & scale
    "production_scaling": _topic(
        "Production & scaling",
        "caching (prompt, semantic, response)", "latency and streaming", "rate limits, retries and fallbacks",
        "model routing and cascades", "cost optimization", "multi-tenant and multi-region design"),
    "inference_optimization": _topic(
        "Inference optimization",
        "quantization (INT8, INT4, GPTQ, AWQ)", "batching and continuous batching", "speculative decoding",
        "prefix and KV cache reuse", "GPU memory and throughput vs latency trade-offs", "time to first token vs tokens per second"),
    "llm_apis": _topic(
        "LLM APIs & SDKs",
        "streaming responses and partial output handling", "batch APIs and when to use them", "token counting and cost estimation",
        "handling rate limits, timeouts and provider outages", "multi-provider abstraction and portability",
        "structured outputs and tool calls across providers"),
    "edge_small_models": _topic(
        "Small & on-device models",
        "small language models vs large models", "on-device and edge deployment constraints", "quantizing models for laptops and phones",
        "privacy benefits of local inference", "routing between small and large models"),
    "open_source_models": _topic(
        "Open-source models",
        "open vs closed models decision", "Llama, Mistral, Qwen and other families", "running models locally and on-prem",
        "licensing of open weights", "serving stacks (vLLM, TGI, Ollama)", "evaluating open models for your use case"),

    # ---- modalities
    "multimodal": _topic(
        "Multimodal AI",
        "vision-language models", "speech recognition and text-to-speech", "document parsing and OCR pipelines",
        "video and audio understanding", "multimodal embeddings", "evaluating multimodal systems"),
    "voice_realtime": _topic(
        "Voice & real-time AI",
        "speech-to-text, LLM and text-to-speech pipeline latency", "turn-taking, barge-in and interruption handling",
        "streaming transcription and endpointing", "speech-to-speech models vs cascaded pipelines",
        "accents, noise and transcription errors", "evaluating voice assistants"),
    "image_generation": _topic(
        "Image & video gen",
        "diffusion models and how they work", "GANs vs VAEs vs diffusion", "ControlNet, LoRA and conditioning",
        "text-to-video challenges", "safety and watermarking of generated media"),
    "code_generation": _topic(
        "Code generation",
        "code LLM evaluation (HumanEval, SWE-bench)", "coding assistants architecture", "sandboxing generated code",
        "repo-level context and retrieval", "reliability and review of AI-written code"),

    # ---- engineering & product
    "knowledge_graphs": _topic(
        "Knowledge graphs & semantic search",
        "knowledge graphs vs vector search", "entity extraction and relation linking", "ontologies and schema design for LLM apps",
        "combining graph queries with LLM answers", "keeping a knowledge graph up to date"),
    "enterprise_adoption": _topic(
        "Enterprise adoption",
        "build vs buy for LLM features", "estimating ROI and total cost of an LLM feature", "choosing use cases that suit LLMs",
        "change management and user trust", "data readiness and governance before launch", "measuring business impact"),
    "synthetic_data": _topic(
        "Synthetic data",
        "generating training and evaluation data with LLMs", "diversity and quality control of synthetic data",
        "bias amplification and model collapse", "synthetic data for privacy-sensitive domains",
        "validating synthetic data against real data"),
    "genai_system_design": _topic(
        "GenAI system design",
        "design an enterprise document Q&A system", "design a customer support copilot", "design a multi-tenant chatbot platform",
        "design an AI agent for workflow automation", "design a code assistant", "design a real-time voice assistant"),
}


def pick_subtopics(topic_keys: list[str] | None, count: int) -> list[dict]:
    """Returns `count` (topic, subtopic) picks spread round-robin across the chosen topics, so
    coverage is guaranteed by code rather than left to the LLM."""
    keys = [key for key in (topic_keys or []) if key in TOPICS] or list(TOPICS)
    pools = {key: random.sample(TOPICS[key]["subtopics"], len(TOPICS[key]["subtopics"])) for key in keys}
    random.shuffle(keys)
    picks = []
    while len(picks) < count:
        key = keys[len(picks) % len(keys)]
        if not pools[key]:
            pools[key] = random.sample(TOPICS[key]["subtopics"], len(TOPICS[key]["subtopics"]))
        picks.append({"topic": key, "subtopic": pools[key].pop()})
    return picks


def list_topics() -> list[dict]:
    """Every topic with its subtopics, for the setup form."""
    return [{"key": key, "label": topic["label"], "subtopics": topic["subtopics"]} for key, topic in TOPICS.items()]
