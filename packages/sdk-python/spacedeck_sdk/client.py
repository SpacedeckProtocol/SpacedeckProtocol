"""
Spacedeck SDK — Python Client (V6.0)
Auth: Ed25519 Agent Hot-Key + On-Chain PDA Budget Delegation.

Usage:
    from spacedeck_sdk import SpacedeckVessel

    vessel = SpacedeckVessel()
    receipt = await vessel.strike(
        action="SWAP",
        asset_in="USDC",
        asset_out="SOL",
        amount_in_base=10_000,
    )
    print(receipt.telemetry)
"""
import httpx
import logging
import uuid
from typing import Optional
from .schemas import (
    ExecutionParams,
    AuthorizationParams,
    InstitutionalIntent,
    ExecutionRequest,
    KineticResponse,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("spacedeck_sdk")

# Default mock signature for development/demo
MOCK_SIGNATURE = "ed25519:1111111111111111111111111111111111111111111111111111111111111111"


class SpacedeckVessel:
    """Execution harness for the Spacedeck Protocol.

    Sends typed intents to the Universal Socket, which routes them
    through the 4-gate pipeline (Auth → Oracle → Adapter → Settlement).
    Capital bounds are enforced on-chain via PDA Budget Delegation.
    """

    def __init__(
        self,
        socket_url: str = "http://127.0.0.1:8005",
        agent_id: str = "python-sdk",
        signer=None,
    ):
        self.socket_url = socket_url.rstrip("/")
        self.agent_id = agent_id
        self.signer = signer

    async def status(self) -> dict:
        """Check the Universal Socket's operational status."""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.socket_url}/status")
            response.raise_for_status()
            return response.json()

    async def strike(
        self,
        action: str = "SWAP",
        asset_in: str = "USDC",
        asset_out: str = "SOL",
        amount_in_base: float = 10.0,
        max_slippage_bps: int = 25,
        target_dex_route: str = "JUPITER_V1",
        intent_id: Optional[str] = None,
    ) -> KineticResponse:
        """Execute a deterministic strike through the 4-gate pipeline.

        1. Signs the intent with the agent's Ed25519 hot-key (or mock signer for dev)
        2. Submits the signed envelope to the Universal Socket
        3. Returns the settlement response with full telemetry
        """
        intent = InstitutionalIntent(
            intent_id=intent_id or str(uuid.uuid4()),
            agent_id=self.agent_id,
            execution_params=ExecutionParams(
                action=action,
                asset_in=asset_in,
                asset_out=asset_out,
                amount_in_base=amount_in_base,
                max_slippage_bps=max_slippage_bps,
                target_dex_route=target_dex_route,
            ),
        )

        # Sign via agent hot-key or use mock
        if self.signer:
            signature = await self.signer.sign(intent)
        else:
            signature = MOCK_SIGNATURE

        request = ExecutionRequest(
            payload=intent,
            signature=signature,
        )

        logger.info(f"[STRIKE] {intent.intent_id} | {asset_in} → {asset_out} | {amount_in_base}")

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{self.socket_url}/v1/strike",
                json=request.model_dump(),
            )
            response.raise_for_status()
            return KineticResponse(**response.json())
