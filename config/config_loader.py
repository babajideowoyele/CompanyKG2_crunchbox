"""
Configuration loader for CompanyKG hyperparameters.

This module provides utilities to load hyperparameters from YAML config files
instead of hardcoding them in the source code.

Example:
    >>> from config.config_loader import load_config
    >>> config = load_config()
    >>> batch_size = config['edge_prediction']['training']['batch_size']
"""

import os
import yaml
from typing import Dict, Any


def load_config(config_path: str = None) -> Dict[str, Any]:
    """Load configuration from YAML file.

    Args:
        config_path: Path to the config file. If None, uses default config.

    Returns:
        Dictionary containing all configuration values.

    Raises:
        FileNotFoundError: If config file doesn't exist.
        yaml.YAMLError: If config file is malformed.
    """
    if config_path is None:
        # Use default config file
        config_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(config_dir, 'hyperparameters.yaml')

    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path, 'r') as f:
        try:
            config = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise yaml.YAMLError(f"Error parsing config file: {e}")

    return config


def get_ep_config(config: Dict[str, Any] = None) -> Dict[str, Any]:
    """Get Edge Prediction task configuration.

    Args:
        config: Full config dict. If None, loads default config.

    Returns:
        Dictionary with EP training parameters.
    """
    if config is None:
        config = load_config()

    ep_config = config.get('edge_prediction', {})

    # Flatten for easier access
    result = {
        'batch_size': ep_config.get('training', {}).get('batch_size', 64),
        'learning_rate': ep_config.get('training', {}).get('learning_rate', 0.001),
        'max_epochs': ep_config.get('training', {}).get('max_epochs', 100),
        'patience': ep_config.get('training', {}).get('early_stopping_patience', 5),
        'hidden_sizes': ep_config.get('network', {}).get('hidden_layer_sizes', [512, 256]),
        'dropout': ep_config.get('network', {}).get('dropout_rate', 0.5),
    }

    return result


def get_cr_top_k_values(config: Dict[str, Any] = None) -> list:
    """Get CR task top-K values.

    Args:
        config: Full config dict. If None, loads default config.

    Returns:
        List of K values for CR evaluation.
    """
    if config is None:
        config = load_config()

    return config.get('evaluation', {}).get('cr_top_k_values', [50, 100, 200, 500, 1000, 2000, 5000, 10000])


def get_available_feature_types(config: Dict[str, Any] = None) -> tuple:
    """Get available node feature types.

    Args:
        config: Full config dict. If None, loads default config.

    Returns:
        Tuple of available feature type strings.
    """
    if config is None:
        config = load_config()

    types = config.get('features', {}).get('available_types', ['msbert', 'pause', 'simcse', 'ada2'])
    return tuple(types)


if __name__ == "__main__":
    # Demo usage
    print("Loading configuration...")
    config = load_config()

    print("\nEdge Prediction Configuration:")
    ep_config = get_ep_config(config)
    for key, value in ep_config.items():
        print(f"  {key}: {value}")

    print("\nCR Top-K values:")
    print(f"  {get_cr_top_k_values(config)}")

    print("\nAvailable feature types:")
    print(f"  {get_available_feature_types(config)}")
