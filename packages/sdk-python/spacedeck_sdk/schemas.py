"""
Spacedeck SDK — Canonical Schemas (V6.0)
Aligned 1:1 with services/engine/src/lib.rs and services/api/main.py.

Auth: Ed25519 Agent Hot-Key + On-Chain PDA Budget Delegation.
Field names, types, and defaults match the Rust engine exactly.
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class ExecutionParams(BaseModel):
    """Execution parameters for a single atomic intent."""
    action: str = Field(..., description="SWAP | LP_DEPOSIT | LP_WITHDRAW")
    asset_in: str = Field(..., description="Input asset symbol (e.g. USDC)")
    asset_out: str = Field(..., description="Output asset symbol (e.g. SOL)")
    amount_in_base: float = Field(..., description="Amount in base units")
    max_slippage_bps: int = Field(default=25, description="Max slippage in basis points")
    target_dex_route: str = Field(default="JUPITER_V1", description="DEX adapter to use")


class AuthorizationParams(BaseModel):
    """Authorization metadata for the intent."""
    mode: str = Field(default="PDA_DELEGATION", description="PDA_DELEGATION")
    timeout_ms: int = Field(default=1000)


class InstitutionalIntent(BaseModel):
    """The canonical institutional intent — the irreducible settlement primitive."""
    intent_id: str
    agent_id: str
    execution_params: ExecutionParams
    authorization: AuthorizationParams = Field(default_factory=AuthorizationParams)


class ExecutionRequest(BaseModel):
    """Signed execution request envelope sent to the engine."""
    payload: InstitutionalIntent
    signature: str = Field(..., description="Agent Ed25519 signature: 'ed25519:<base58_sig>'")


class KineticResponse(BaseModel):
    """Deterministic response from the Kinetic Heart."""
    status: str
    tx_hash: Optional[str] = None
    telemetry: List[str] = []
    siphon_fee_usd: float = 0.0
    oracle_price: Optional[float] = None
    fallback_used: bool = False
