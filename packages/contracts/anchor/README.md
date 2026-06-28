# Spacedeck Anchor Program (PDA Budget Delegation)

> **Status: CI-Verified — Anchor 0.31.1 + Solana CLI v3.1.14 (Agave)**

This Anchor program implements the on-chain **Capital Guard** — the PDA-based budget delegation system that gives human operators mathematical control over agent execution authority.

## What It Does

The program enforces a strict separation between:
- **Capital authority** (the human operator's treasury)
- **Execution authority** (the autonomous agent's runtime)

An operator calls `initialize_delegation` to set a budget ceiling (e.g., 100,000 USDC/day) and an agent public key. The agent can then execute unlimited swaps up to that ceiling — using its own Ed25519 hot-key. When the ceiling is reached, execution physically halts at the SVM level.

## Current State

The program implements two core instructions:

### `initialize_delegation`
- Sets the daily budget ceiling, agent public key, and max slippage
- Derives a `DelegationVault` PDA from `[b"delegation", treasury_pubkey, agent_pubkey]`
- Records the treasury authority, initial spend (0), and last reset time

### `execute_kinetic_strike`
- Verifies the agent is the authorized signer
- Performs 24-hour temporal reset (if 86400 seconds have passed, resets daily spend to 0)
- Checks `current_spend + amount_in <= daily_budget` — rejects if exceeded
- Mutates spend state on-chain

## Toolchain

| Component | Version |
|---|---|
| **Anchor CLI** | 0.31.1 |
| **anchor-lang** | 0.31.1 |
| **Solana CLI (Agave)** | v3.1.14 |
| **Rust** | stable |
| **CI Runner** | ubuntu-24.04 |

## Build & Test

```bash
# CI builds via .github/workflows/compile_anchor.yml
# Local build:
anchor build
anchor test
```

## Architecture Reference

See `docs/INTEGRATION_MANIFOLD.md §2` — The Capital Guard — for the full design specification.
