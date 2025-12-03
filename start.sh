#!/bin/bash
# Quick start script for vLLM with model configurations

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}  vLLM Model Configuration Tool${NC}"
echo -e "${BLUE}================================${NC}\n"

# Check if .env exists
if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        echo -e "${YELLOW}No .env file found. Creating from .env.example...${NC}"
        cp .env.example .env
        echo -e "${GREEN}Created .env file. Please edit it with your configuration.${NC}\n"
    else
        echo -e "${RED}No .env or .env.example file found!${NC}"
        exit 1
    fi
fi

# Function to list models
list_models() {
    echo -e "${GREEN}Available models:${NC}\n"
    python3 launch_vllm.py --list
}

# Function to show model info
show_info() {
    python3 launch_vllm.py "$1" --info
}

# Function to start with docker compose
start_docker() {
    MODEL_KEY="$1"
    echo -e "${GREEN}Starting vLLM with model: ${MODEL_KEY}${NC}\n"
    MODEL_KEY="$MODEL_KEY" docker compose up
}

# Parse arguments
case "${1:-}" in
    "")
        echo "Usage: ./start.sh <model-key> | list | info <model-key>"
        echo ""
        list_models
        ;;
    "list")
        list_models
        ;;
    "info")
        if [ -z "$2" ]; then
            echo "Usage: ./start.sh info <model-key>"
            exit 1
        fi
        show_info "$2"
        ;;
    *)
        start_docker "$1"
        ;;
esac
