#!/usr/bin/env python3
"""
vLLM Model Launcher
Launch vLLM with a model configuration from the configs library.
Usage: python launch_vllm.py <model_key>
Example: python launch_vllm.py ministral-3-8b-instruct
"""

import os
import sys
import yaml
import argparse
from pathlib import Path
from typing import Dict, Any


def load_config(config_path: Path) -> Dict[str, Any]:
    """Load a YAML configuration file."""
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def get_available_models(configs_dir: Path) -> Dict[str, Path]:
    """Get all available model configurations."""
    models = {}
    for config_file in configs_dir.glob("*.yaml"):
        if config_file.stem != "example":
            models[config_file.stem] = config_file
    return models


def build_vllm_command(config: Dict[str, Any], api_key: str) -> list:
    """Build the vLLM command from configuration."""
    cmd = [
        "python3", "-m", "vllm.entrypoints.openai.api_server",
        "--host", "0.0.0.0",
        "--port", "8000",
        "--model", config["model_id"],
        "--download-dir", "/models",
        "--served-model-name", config.get("served_model_name", config["model_id"]),
        "--api-key", api_key,
    ]
    
    # Add vLLM specific arguments
    vllm_args = config.get("vllm_args", {})
    
    for key, value in vllm_args.items():
        arg_name = key.replace("_", "-")
        
        # Handle boolean flags
        if isinstance(value, bool):
            if value:
                cmd.append(f"--{arg_name}")
        # Handle other arguments
        else:
            cmd.extend([f"--{arg_name}", str(value)])
    
    return cmd


def print_model_info(config: Dict[str, Any]):
    """Print model information."""
    print(f"\n{'='*60}")
    print(f"Model: {config['name']}")
    print(f"Description: {config['description']}")
    print(f"Model ID: {config['model_id']}")
    
    hardware = config.get("hardware", {})
    if hardware:
        print(f"\nHardware Requirements:")
        print(f"  Min VRAM: {hardware.get('min_vram_gb', 'N/A')} GB")
        print(f"  Recommended GPU: {hardware.get('recommended_gpu', 'N/A')}")
        print(f"  Precision: {hardware.get('precision', 'N/A')}")
    
    capabilities = config.get("capabilities", [])
    if capabilities:
        print(f"\nCapabilities: {', '.join(capabilities)}")
    
    print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Launch vLLM with a model configuration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python launch_vllm.py ministral-3-8b-instruct
  python launch_vllm.py ministral-3-3b-instruct
  python launch_vllm.py --list
        """
    )
    parser.add_argument(
        "model_key",
        nargs="?",
        help="Model configuration key (e.g., ministral-3-8b-instruct)"
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all available model configurations"
    )
    parser.add_argument(
        "--info",
        action="store_true",
        help="Show detailed information about the model without launching"
    )
    parser.add_argument(
        "--api-key",
        default=os.getenv("VLLM_API_KEY", "token-abc123"),
        help="API key for vLLM server (default: from VLLM_API_KEY env or token-abc123)"
    )
    
    args = parser.parse_args()
    
    # Find configs directory - check both local and container paths
    configs_dir = Path(__file__).parent / "configs"
    if not configs_dir.exists():
        # Container path
        configs_dir = Path("/configs")
    if not configs_dir.exists():
        print(f"Error: Configs directory not found")
        sys.exit(1)
    
    # Get available models
    available_models = get_available_models(configs_dir)
    
    if args.list:
        print("\nAvailable model configurations:")
        print("=" * 60)
        for model_key in sorted(available_models.keys()):
            config = load_config(available_models[model_key])
            print(f"\n{model_key}")
            print(f"  {config['description']}")
            print(f"  Model: {config['model_id']}")
        print("\n" + "=" * 60)
        return
    
    if not args.model_key:
        parser.print_help()
        print("\nAvailable models:", ", ".join(sorted(available_models.keys())))
        sys.exit(1)
    
    # Load the specified configuration
    if args.model_key not in available_models:
        print(f"Error: Model configuration '{args.model_key}' not found.")
        print(f"Available models: {', '.join(sorted(available_models.keys()))}")
        sys.exit(1)
    
    config = load_config(available_models[args.model_key])
    print_model_info(config)
    
    if args.info:
        return
    
    # Build and execute the command
    cmd = build_vllm_command(config, args.api_key)
    
    print("Launching vLLM with command:")
    print(" ".join(cmd))
    print("\n")
    
    # Execute the command
    os.execvp(cmd[0], cmd)


if __name__ == "__main__":
    main()
