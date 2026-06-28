# Spacedeck Protocol ⚡

### Autonomous Execution Infrastructure for AI Agents on Solana - Open Protocol SDKs & Schemas

[![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](./LICENSE)
[![Auth: PDA Delegation](https://img.shields.io/badge/Auth-PDA_Delegation-teal?style=flat-square)](./packages/contracts/anchor)
[![Discoverable by Agents](https://img.shields.io/badge/Agentic-Discoverable-slate?style=flat-square)](./llms.txt)

The open-source schemas, smart contracts, and SDKs for the Spacedeck ecosystem.

---

## What is Spacedeck?

Spacedeck is a protocol that settles autonomous agent intents on Solana. An AI agent sends a typed JSON intent. The engine validates it and settles atomically — with the agent's capital bounded by an on-chain PDA Budget Delegation.

Every intent produces deterministic telemetry. If rejected, the intent is safely dropped with zero capital risk.

---

## Quick Start

```typescript
import { SpacedeckVessel } from '@spacedeck/sdk';

const vessel = new SpacedeckVessel('https://api.spacedeck.xyz', myAgentSigner);

const receipt = await vessel.strike({
  intent_id: 'swap-001',
  agent_id: 'my-agent',
  execution_params: {
    action: 'SWAP',
    asset_in: 'USDC',
    asset_out: 'SOL',
    amount_in_base: 10_000,
    max_slippage_bps: 25,
    target_dex_route: 'JUPITER_V1'
  }
});

console.log(receipt.telemetry);
// [GATE_1] Ed25519 Auth: VERIFIED
// [GATE_2] Oracle: SOL @ $168.42 — SAFE
// [GATE_3] JUPITER_V1: 10000 USDC → 59420000 out | Route: BisonFi(100%) | Impact: 0%
// [GATE_4] Jito tip: 3AVi9Tg...jT → 10000 lamports
```

The agent signs with its Ed25519 hot-key. Capital bounds are enforced on-chain by the PDA Budget Delegation — the agent physically cannot exceed its daily budget ceiling.

---

## Repository Architecture

| Directory | Component | Status |
|:---|:---|:---|
| `packages/sdk/` | **TypeScript SDK** — `SpacedeckVessel` with Ed25519 signing | ✅ Schema-aligned with engine |
| `packages/sdk-python/` | **Python SDK** — `SpacedeckVessel` client | ✅ Schema-aligned (V6.0) |
| `packages/contracts/` | **Anchor Program** — PDA Budget Delegation | ✅ CI-verified (Anchor 0.31.1) |
| `packages/eliza-plugin/` | **Eliza Plugin** — ai16z agent framework integration | 🔲 Not yet verified |
| `packages/schema/` | **JSON Schemas** — Intent and strike schemas | ✅ V6.0 aligned |

---

## For Agent Operators (Demand Side)

You want to execute DeFi intents from your autonomous agent with PDA-bounded capital.

**Integration surface:** Use the TypeScript or Python SDK.

```typescript
// 1. Install
npm install @spacedeck/sdk

// 2. Initialize with your agent's signer
import { SpacedeckVessel } from '@spacedeck/sdk';

const vessel = new SpacedeckVessel('https://api.spacedeck.xyz', myAgentSigner);

// 3. Execute — the SDK signs with the agent hot-key, then submits
const receipt = await vessel.strike({
  intent_id: crypto.randomUUID(),
  agent_id: 'your-agent',
  execution_params: {
    action: 'SWAP',
    asset_in: 'USDC',
    asset_out: 'SOL',
    amount_in_base: 50_000,
  }
});
```

**What you get back:**
```json
{
  "status": "ATOMIC_STRIKE_SETTLED",
  "tx_hash": "5K8v...",
  "oracle_price": 168.42,
  "telemetry": ["[GATE_1] ...", "[GATE_2] ...", "[GATE_3] ...", "[GATE_4] ..."],
  "siphon_fee_usd": 5.0,
  "fallback_used": false
}
```

---

## License

The Spacedeck Protocol schemas, SDKs, and contracts are released under the [MIT License](./LICENSE) for maximum integration flexibility.
