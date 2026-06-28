"""
Spacedeck SDK — Python Package (V6.0.0)

Execution SDK for the Spacedeck Protocol.
Submits typed intents through the 4-gate pipeline:
    Gate 1: Ed25519 Agent Signature + PDA Budget Check
    Gate 2: Pyth Hermes Oracle Circuit Breaker
    Gate 3: Jupiter V1 Swap Compilation
    Gate 4: Jito Bundle Settlement + RPC Fallback

Usage:
    from spacedeck_sdk import SpacedeckVessel

    vessel = SpacedeckVessel()
    receipt = await vessel.strike(action="SWAP", asset_in="USDC", asset_out="SOL")
"""

from .schemas import (
    ExecutionParams,
    AuthorizationParams,
    InstitutionalIntent,
    ExecutionRequest,
    KineticResponse,
)
from .client import SpacedeckVessel

__all__ = [
    # Core client
    "SpacedeckVessel",
    # Schemas
    "ExecutionParams",
    "AuthorizationParams",
    "InstitutionalIntent",
    "ExecutionRequest",
    "KineticResponse",
]

__version__ = "6.0.0"
