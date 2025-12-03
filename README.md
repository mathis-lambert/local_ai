# vLLM Model Stack

Docker-first setup to run a vLLM OpenAI-compatible server alongside an Open WebUI frontend. Uses YAML configuration files for easy model switching.

## 🚀 Quick Start

```bash
# 1. Copy env template
cp .env.example .env

# 2. Edit .env with your configuration
nano .env

# 3. Launch with default model (Ministral 3 8B)
./start.sh ministral-3-8b-instruct

# Or use docker compose directly
MODEL_KEY=ministral-3-8b-instruct docker compose up
```

## 📚 Available Models

### ✅ Works on RTX 4070 / 12GB VRAM

| Model Key | Description | VRAM | Context |
|-----------|-------------|------|---------|
| `ministral-3-3b-instruct` | 3B with vision | ~10 GB | 16K |
| `ministral-8b-instruct-2410` | 8B text-only (no vision) | ~10 GB | 32K |

### ⚠️ Requires 16GB+ VRAM (RTX 4090, A100, etc.)

| Model Key | Description | VRAM | Context |
|-----------|-------------|------|---------|
| `ministral-3-8b-instruct` | 8B with vision | ~16 GB | 8K |
| `ministral-3-8b-reasoning` | 8B reasoning (BF16) | ~20 GB | 8K |
| `ministral-3-14b-instruct` | 14B with vision | ~24 GB | 8K |
| `qwen3-8b-instruct` | Qwen 3 VL 8B | ~16 GB | 32K |

### List/Info Commands

```bash
# List all available models
./start.sh list

# Get detailed info about a model
./start.sh info ministral-3-8b-instruct
```

## ⚙️ Configuration

### Environment Variables (`.env`)

```bash
MODEL_KEY=ministral-3-8b-instruct  # Model to load
VLLM_API_KEY=your-api-key          # API authentication
VLLM_PORT=8000                     # vLLM API port
WEBUI_PORT=3000                    # Open WebUI port
WEBUI_SECRET_KEY=your-secret       # WebUI session key
```

### Model Configuration Files

Configs are stored in `configs/` as YAML:

```yaml
name: ministral-3-8b-instruct
description: Ministral 3 8B Instruct
model_id: mistralai/Ministral-3-8B-Instruct-2512
served_model_name: ministral-3-8b-instruct

vllm_args:
  tokenizer_mode: mistral
  max_model_len: 262144
  trust_remote_code: false

hardware:
  min_vram_gb: 12
  recommended_gpu: H100, A100
  precision: FP8

capabilities:
  - vision
  - function_calling
  - multilingual
```

## 🔧 Adding a New Model

1. Create a new YAML in `configs/`:
   ```bash
   cp configs/ministral-3-8b-instruct.yaml configs/my-model.yaml
   ```

2. Edit with your model parameters

3. Launch:
   ```bash
   MODEL_KEY=my-model docker compose up
   ```

## 🌐 Accessing Services

| Service | URL |
|---------|-----|
| vLLM API | http://localhost:8000/v1 |
| API Docs | http://localhost:8000/docs |
| Open WebUI | http://localhost:3000 |

### Test the API

```bash
curl http://localhost:8000/v1/models \
  -H "Authorization: Bearer $VLLM_API_KEY"
```

## 📦 Project Structure

```
.
├── configs/              # Model configurations
├── models/               # Downloaded model cache
├── data/webui/           # WebUI persistent data
├── docker-compose.yml    # Docker services
├── launch_vllm.py        # Python launcher script
├── start.sh              # CLI helper script
└── .env                  # Your configuration
```

## 🔍 Troubleshooting

- **Out of VRAM**: Use a smaller model or reduce `max_model_len`
- **Model download slow**: Models are cached in `./models/` after first download
- **GPU not detected**: Ensure nvidia-docker is installed and working

## 📄 License

Apache 2.0 - See individual model licenses for usage terms.
