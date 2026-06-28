# Contributing to Spacedeck Protocol

Thank you for your interest in contributing. Spacedeck is a **BSL 1.1** licensed protocol — contributions to the core engine are welcome under the terms of that license.

## The Fastest Way to Contribute: Add a DEX Adapter

The engine's `DexAdapter` trait is the primary extension point. Today, Jupiter V1 is the only adapter. Every new adapter gives agents access to more routes and better execution.

### Step 1 — Implement the trait

```rust
// services/engine/src/adapters.rs

use async_trait::async_trait;

#[async_trait]
pub trait DexAdapter: Send + Sync {
    fn name(&self) -> &str;
    async fn build_swap(&self, params: &SwapParams) -> Result<SwapResult>;
}

// Implement for your DEX:
pub struct RaydiumAdapter;

#[async_trait]
impl DexAdapter for RaydiumAdapter {
    fn name(&self) -> &str { "RAYDIUM_CLMM" }

    async fn build_swap(&self, params: &SwapParams) -> Result<SwapResult> {
        // 1. Resolve mints from params.asset_in / params.asset_out
        // 2. Call Raydium quote API
        // 3. Return SwapResult { tx_base64, route_label, out_amount, price_impact_pct }
    }
}
```

### Step 2 — Register it in the resolver

```rust
// services/engine/src/adapters.rs — resolve_adapter()
"RAYDIUM_CLMM" => Ok(Box::new(RaydiumAdapter::new())),
```

### Step 3 — Add a mint if needed

```rust
// services/engine/src/adapters.rs — resolve_mint()
"BONK" => Ok("DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263".to_string()),
```

### Step 4 — Integration test

Your adapter must pass the existing `verify_handshake.py` Probe 2 (Schema Integrity) with your new `target_dex_route` string. If it returns a structured `KineticResponse` with telemetry, it ships.

---

## Solver Integration (Supply Side)

If you run an MEV searcher or execution desk and want access to the order flow:

See [docs/SOLVER_MANIFOLD.md](./docs/SOLVER_MANIFOLD.md) and apply via the Genesis Whitelist process described there.

---

## Bug Reports

Open a GitHub Issue with:
1. The full telemetry output from `demo/spacedeck_demo.py`
2. The gate at which the pipeline failed
3. Your `.env` configuration (redact `JITO_AUTH_UUID`)

---

## Development Setup

```bash
# 1. Clone and configure
git clone https://github.com/spacedeck-protocol/spacedeck
cd spacedeck
cp .env.example .env
# Add your JITO_AUTH_UUID to .env

# 2. Start the engine
cd services/engine
cargo run

# 3. Start the API
cd services/api
python main.py

# 4. Run the demo
python demo/spacedeck_demo.py

# 5. Run the full handshake probe
python scripts/verify_handshake.py
```

---

## Code Style

- **Rust:** `cargo fmt` before every commit. No `unwrap()` in production paths — use `?` and return typed errors.
- **Python:** `black` formatting. Type hints on all function signatures.
- **TypeScript:** Strict mode. No `any` in SDK public interfaces.
