"""Configuration, GitHub search queries, seed watchlist, and quality filters."""

from __future__ import annotations

from datetime import date, timedelta

DEFAULT_REPO_URL = "https://github.com/konradhanus/top-100-ai"
DEFAULT_SITE_URL = "https://konradhanus.github.io/top-100-ai/"
USER_AGENT = "top-100-ai-scanner/1.0 (+https://github.com/konradhanus/top-100-ai)"

GITHUB_API_BASE = "https://api.github.com"
HF_TRENDING_API_URL = (
    "https://huggingface.co/api/models?sort=trendingScore&direction=-1&limit={limit}"
)

TOP_COUNT = 100
TRENDING_COUNT = 50
EVERYDAY_COUNT = 40
MODELS_COUNT = 40
HF_MODELS_LIMIT = 25
HISTORY_MAX_DAYS = 30
RELATED_COUNT = 4
MIN_STARS_DEFAULT = 50


def build_search_queries(today: date) -> list[dict[str, str | int]]:
    """Build targeted GitHub Search API queries (each strictly <= 4 boolean ops)."""
    d30 = (today - timedelta(days=30)).isoformat()
    d90 = (today - timedelta(days=90)).isoformat()
    d365 = (today - timedelta(days=365)).isoformat()
    d14 = (today - timedelta(days=14)).isoformat()

    return [
        # 1. Core high-impact AI/LLM/GenAI/Agent topics
        {"q": "topic:llm stars:>2000 archived:false", "sort": "stars", "per_page": 100},
        {"q": "topic:ai stars:>3000 archived:false", "sort": "stars", "per_page": 100},
        {"q": "topic:generative-ai stars:>1500 archived:false", "sort": "stars", "per_page": 100},
        {"q": "topic:ai-agents stars:>1000 archived:false", "sort": "stars", "per_page": 100},
        {"q": "topic:machine-learning stars:>5000 archived:false", "sort": "stars", "per_page": 100},
        {"q": "topic:deep-learning stars:>5000 archived:false", "sort": "stars", "per_page": 100},
        {"q": "topic:rag stars:>1000 archived:false", "sort": "stars", "per_page": 100},
        {"q": "topic:mcp stars:>500 archived:false", "sort": "stars", "per_page": 100},
        {"q": "topic:stable-diffusion stars:>1500 archived:false", "sort": "stars", "per_page": 100},
        {"q": "topic:ollama stars:>500 archived:false", "sort": "stars", "per_page": 100},
        # 2. Practical apps, assistants, voice, audio, vision & multimodal
        {
            "q": "(topic:chatgpt OR topic:openai OR topic:chatbot) stars:>3000 archived:false",
            "sort": "stars",
            "per_page": 100,
        },
        {
            "q": (
                "(topic:text-to-speech OR topic:speech-to-text "
                "OR topic:computer-vision OR topic:multimodal) stars:>3000 archived:false"
            ),
            "sort": "stars",
            "per_page": 100,
        },
        # 3. Rising / Fastest-Growing AI repos (30d, 90d, 365d, recently active)
        {
            "q": (
                "(topic:ai OR topic:llm OR topic:ai-agents OR topic:mcp "
                f"OR topic:generative-ai) created:>={d30} stars:>50 archived:false"
            ),
            "sort": "stars",
            "per_page": 100,
        },
        {
            "q": (
                "(topic:ai OR topic:llm OR topic:ai-agents OR topic:mcp "
                f"OR topic:rag) created:>={d90} stars:>200 archived:false"
            ),
            "sort": "stars",
            "per_page": 100,
        },
        {
            "q": (
                "(topic:ai OR topic:llm OR topic:ai-agents OR topic:mcp "
                f"OR topic:generative-ai) created:>={d365} stars:>1000 archived:false"
            ),
            "sort": "stars",
            "per_page": 100,
        },
        {
            "q": (
                "(topic:llm OR topic:ai-agents OR topic:generative-ai OR topic:ai) "
                f"pushed:>={d14} stars:>2000 archived:false"
            ),
            "sort": "stars",
            "per_page": 100,
        },
    ]


# Iconic AI tools, apps, frameworks, and open-weight models so high-impact projects
# without standard GitHub topics are always discovered with live API stats.
SEED_REPOS: tuple[str, ...] = (
    # Agents & Automation
    "n8n-io/n8n",
    "langgenius/dify",
    "langchain-ai/langchain",
    "langchain-ai/langgraph",
    "Significant-Gravitas/AutoGPT",
    "FoundationAgents/MetaGPT",
    "crewAIInc/crewAI",
    "microsoft/autogen",
    "browser-use/browser-use",
    "FlowiseAI/Flowise",
    "langflow-ai/langflow",
    "agno-agi/agno",
    "pydantic/pydantic-ai",
    "modelcontextprotocol/servers",
    "openai/openai-agents-python",
    "google/adk-python",
    "mastra-ai/mastra",
    "activepieces/activepieces",
    "composiohq/composio",
    "open-interpreter/open-interpreter",
    "e2b-dev/e2b",
    "livekit/agents",
    "pipecat-ai/pipecat",
    "CopilotKit/CopilotKit",
    "browserbase/stagehand",
    # Chatbots, UI & Everyday Assistants
    "open-webui/open-webui",
    "lobehub/lobe-chat",
    "ChatGPTNextWeb/NextChat",
    "LibreChat-AI/LibreChat",
    "CherryHQ/cherry-studio",
    "ItzCrazyKns/Perplexica",
    "SillyTavern/SillyTavern",
    "mckaywrigley/chatbot-ui",
    "gradio-app/gradio",
    "streamlit/streamlit",
    "Chainlit/chainlit",
    "khoj-ai/khoj",
    "nanbingxyz/5ire",
    "mediar-ai/screenpipe",
    "leon-ai/leon",
    # Coding & Developer Tools
    "OpenHands/OpenHands",
    "Aider-AI/aider",
    "cline/cline",
    "RooCodeInc/Roo-Code",
    "continuedev/continue",
    "anthropics/claude-code",
    "openai/codex",
    "google-gemini/gemini-cli",
    "stackblitz/bolt.new",
    "TabbyML/tabby",
    "vercel/ai",
    "BerriAI/litellm",
    "langfuse/langfuse",
    "promptfoo/promptfoo",
    "instructor-ai/instructor",
    "stanfordnlp/dspy",
    "dottxt-ai/outlines",
    "openai/openai-python",
    "anthropics/anthropic-sdk-python",
    "anomalyco/opencode",
    "sst/opencode",
    "Plandex-AI/plandex",
    "Codium-ai/pr-agent",
    "vanna-ai/vanna",
    # Open Models & Local LLM Runners
    "ollama/ollama",
    "ggml-org/llama.cpp",
    "vllm-project/vllm",
    "deepseek-ai/DeepSeek-R1",
    "deepseek-ai/DeepSeek-V3",
    "sgl-project/sglang",
    "janhq/jan",
    "nomic-ai/gpt4all",
    "oobabooga/textgen",
    "Mozilla-Ocho/llamafile",
    "LostRuins/koboldcpp",
    "mlc-ai/mlc-llm",
    "QwenLM/Qwen2.5",
    "QwenLM/Qwen3",
    "meta-llama/llama3",
    "mistralai/mistral-inference",
    "google-deepmind/gemma",
    "ml-explore/mlx-lm",
    "NVIDIA/TensorRT-LLM",
    "huggingface/text-generation-inference",
    "mudler/LocalAI",
    "lmstudio-ai/lms",
    "exo-explore/exo",
    # Image, Video & Audio AI
    "AUTOMATIC1111/stable-diffusion-webui",
    "Comfy-Org/ComfyUI",
    "openai/whisper",
    "ggml-org/whisper.cpp",
    "SYSTRAN/faster-whisper",
    "lllyasviel/Fooocus",
    "invoke-ai/InvokeAI",
    "black-forest-labs/flux",
    "huggingface/diffusers",
    "Wan-Video/Wan2.1",
    "suno-ai/bark",
    "coqui-ai/TTS",
    "RVC-Boss/GPT-SoVITS",
    "fishaudio/fish-speech",
    "hexgrad/kokoro",
    "2noise/ChatTTS",
    "facebookresearch/audiocraft",
    "Sanster/IOPaint",
    "danielgatis/rembg",
    "upscayl/upscayl",
    "Stability-AI/generative-models",
    "lllyasviel/ControlNet",
    "bmaltais/kohya_ss",
    # RAG, Knowledge & Productivity
    "Mintplex-Labs/anything-llm",
    "infiniflow/ragflow",
    "run-llama/llama_index",
    "chroma-core/chroma",
    "qdrant/qdrant",
    "milvus-io/milvus",
    "weaviate/weaviate",
    "pgvector/pgvector",
    "mem0ai/mem0",
    "getzep/graphiti",
    "docling-project/docling",
    "datalab-to/marker",
    "microsoft/markitdown",
    "firecrawl/firecrawl",
    "unclecode/crawl4ai",
    "QuivrHQ/quivr",
    "onyx-dot-app/onyx",
    "Cinnamon/kotaemon",
    "microsoft/graphrag",
    "HKUDS/LightRAG",
    "haystack-ai/haystack",
    "deepset-ai/haystack",
    "netease-youdao/QAnything",
    "mindsdb/mindsdb",
    # Frameworks, Fine-Tuning & MLOps
    "tensorflow/tensorflow",
    "pytorch/pytorch",
    "huggingface/transformers",
    "keras-team/keras",
    "scikit-learn/scikit-learn",
    "unslothai/unsloth",
    "hiyouga/LlamaFactory",
    "axolotl-ai-cloud/axolotl",
    "Lightning-AI/pytorch-lightning",
    "ray-project/ray",
    "mlflow/mlflow",
    "deepspeedai/DeepSpeed",
    "huggingface/peft",
    "huggingface/trl",
    "huggingface/accelerate",
    "ml-explore/mlx",
    "tinygrad/tinygrad",
    "jax-ml/jax",
    "onnx/onnx",
    "microsoft/onnxruntime",
    "triton-lang/triton",
    "dmlc/xgboost",
    "microsoft/LightGBM",
    # Multimodal, Vision & Robotics
    "opencv/opencv",
    "ultralytics/ultralytics",
    "facebookresearch/segment-anything",
    "facebookresearch/sam2",
    "huggingface/lerobot",
    "Genesis-Embodied-AI/Genesis",
    "QwenLM/Qwen2.5-VL",
    "OpenBMB/MiniCPM-V",
    "haotian-liu/LLaVA",
    "PaddlePaddle/PaddleOCR",
    "JaidedAI/EasyOCR",
    "VikParuchuri/surya",
    "google-ai-edge/mediapipe",
    "insightface/insightface",
    "IDEA-Research/Grounded-Segment-Anything",
    "open-mmlab/mmdetection",
    "isl-org/Open3D",
)

# Standalone major projects that happen to be GitHub forks of upstream projects.
ALLOWED_FORKS: frozenset[str] = frozenset(
    {
        "roocodeinc/roo-code",
        "lllyasviel/stable-diffusion-webui-forge",
        "kilocode/kilocode",
        "cline/cline",
        "cherryhq/cherry-studio",
        "open-webui/open-webui",
        "vllm-project/vllm",
        "ggml-org/llama.cpp",
        "ggerganov/llama.cpp",
        "anomalyco/opencode",
    }
)

# Explicit blocklist of non-AI general repositories, awesome lists, prompt lists,
# roadmaps, courses, and paper collections that frequently carry AI topics.
EXCLUDED_REPOS: frozenset[str] = frozenset(
    {
        "freecodecamp/freecodecamp",
        "public-apis/public-apis",
        "ebookfoundation/free-programming-books",
        "sindresorhus/awesome",
        "vinta/awesome-python",
        "kamranahmedse/developer-roadmap",
        "codecrafters-io/build-your-own-x",
        "donnemartin/system-design-primer",
        "jwasham/coding-interview-university",
        "trekhleb/javascript-algorithms",
        "ohmyzsh/ohmyzsh",
        "996icu/996.icu",
        "torvalds/linux",
        "microsoft/vscode",
        "facebook/react",
        "vuejs/vue",
        "vuejs/core",
        "vercel/next.js",
        "nodejs/node",
        "twbs/bootstrap",
        "flutter/flutter",
        "kubernetes/kubernetes",
        "golang/go",
        "rust-lang/rust",
        "denoland/deno",
        "oven-sh/bun",
        "electron/electron",
        "tauri-apps/tauri",
        "godotengine/godot",
        "home-assistant/core",
        "immich-app/immich",
        "f/awesome-chatgpt-prompts",
        "f/prompts.chat",
        "dair-ai/prompt-engineering-guide",
        "microsoft/generative-ai-for-beginners",
        "microsoft/ai-for-beginners",
        "microsoft/ml-for-beginners",
        "mlabonne/llm-course",
        "rasbt/llms-from-scratch",
        "josephmisiti/awesome-machine-learning",
        "hannibal046/awesome-llm",
        "e2b-dev/awesome-ai-agents",
        "punkpeye/awesome-mcp-servers",
        "wong2/awesome-mcp-servers",
        "appcypher/awesome-mcp-servers",
        "mahseema/awesome-ai-tools",
        "shroominic/codeinterpreter-api",
        "x1xh/system-prompts-and-models-of-ai-tools",
        "elder-plinius/l1b3rt4s",
        "asgeirtj/system_prompts_leaks",
        "practical-tutorials/project-based-learning",
        "ossu/computer-science",
        "trimstray/the-book-of-secret-knowledge",
        "papers-we-love/papers-we-love",
        "floodsung/deep-learning-papers-reading-roadmap",
        "terryum/awesome-deep-learning-papers",
        "mbadry1/deep-learning-papers",
        "labmlai/annotated_deep_learning_paper_implementations",
        "openai/openai-cookbook",
        "anthropics/anthropic-cookbook",
        "anthropics/courses",
        "nirDiamant/genAI_agents",
        "nirdiamant/genai_agents",
        "nirdiamant/rag_techniques",
        "shubhamsaboo/awesome-llm-apps",
        "kyrolabs/awesome-langchain",
        "steven2358/awesome-generative-ai",
        "filipecalegario/awesome-generative-ai",
        "aimerou/awesome-ai-papers",
        "huggingface/course",
        "fastai/fastbook",
        "ageron/handson-ml2",
        "ageron/handson-ml3",
        "d2l-ai/d2l-en",
        "d2l-ai/d2l-zh",
        "datawhalechina/llm-universe",
        "datawhalechina/happy-llm",
        "datawhalechina/self-llm",
        "chatchat-space/langchain-chatchat",
        "lencx/chatgpt",
        "plexpt/awesome-chatgpt-prompts-zh",
        "xx025/carrot",
        "chatgpt-china-gpt/chatgpt_sites",
        "popjane/free_chatgpt_api",
        "chatanywhere/gpt_api_free",
        "snailclimb/javaguide",
        "shadcn-ui/ui",
        "supabase/supabase",
        "netdata/netdata",
        "thedaviddias/front-end-checklist",
        "datawhalechina/hello-agents",
        "shareai-lab/learn-claude-code",
        "shanraisshan/claude-code-best-practice",
        "bojieli/ai-agent-book",
        "ebony-vinyl/dsh-our-free-model",
        "duartesantos8/opengym",
        "paperless-ngx/paperless-ngx",
    }
)
