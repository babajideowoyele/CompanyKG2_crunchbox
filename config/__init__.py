"""Configuration management for CompanyKG."""

from .config_loader import (
    load_config,
    get_ep_config,
    get_cr_top_k_values,
    get_available_feature_types,
)

__all__ = [
    'load_config',
    'get_ep_config',
    'get_cr_top_k_values',
    'get_available_feature_types',
]
