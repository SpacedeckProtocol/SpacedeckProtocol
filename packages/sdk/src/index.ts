import axios, { AxiosInstance } from 'axios';
import crypto from 'crypto';

/** 
 * ═══════════════════════════════════════════════════════════════
 * SPACEDECK VESSEL (V6 — PDA-ALIGNED EXECUTION HARNESS)
 * 
 * The canonical SDK for routing intents through the Spacedeck
 * 4-gate pipeline (Auth → Oracle → Jupiter → Jito).
 * 
 * Auth: Ed25519 Agent Hot-Key + On-Chain PDA Budget Delegation.
 * The PDA vault enforces capital bounds at the SVM level.
 * ═══════════════════════════════════════════════════════════════
 */

// ─── CANONICAL SCHEMAS (Aligned with Rust Engine lib.rs) ─────

export interface ExecutionParams {
  action: string;           // "SWAP" | "LP_DEPOSIT" | "LP_WITHDRAW"
  asset_in: string;         // e.g. "USDC"
  asset_out: string;        // e.g. "SOL"
  amount_in_base: number;   // Base units
  max_slippage_bps?: number; // Default: 25
  target_dex_route?: string; // Default: "JUPITER_V1"
}

export interface AuthorizationParams {
  mode?: string;            // "PDA_DELEGATION"
  timeout_ms?: number;      // Default: 1000
}

export interface InstitutionalIntent {
  intent_id: string;
  agent_id: string;
  execution_params: ExecutionParams;
  authorization?: AuthorizationParams;
}

export interface ExecutionRequest {
  payload: InstitutionalIntent;
  signature: string;        // "ed25519:<base58_sig>"
}

export interface KineticResponse {
  status: string;
  tx_hash: string | null;
  telemetry: string[];
  siphon_fee_usd: number;
  oracle_price: number | null;
  fallback_used: boolean;
}

export interface SocketStatus {
  status: string;
  node: string;
  pipeline_mode: string;
  pda_delegation: string;
  jito_bundle_engine: string;
}

// ─── SIGNING INTERFACE ─────────────────────────────────────────

/**
 * Interface for agent signing.
 * In production, the agent signs with its Ed25519 hot-key.
 * The PDA Budget Delegation on-chain enforces capital bounds.
 */
export interface AgentSigner {
  sign(payload: InstitutionalIntent): Promise<string>;
}

/**
 * Mock signer for development and testing.
 * Returns a deterministic mock Ed25519 signature.
 */
export class MockSigner implements AgentSigner {
  async sign(_payload: InstitutionalIntent): Promise<string> {
    return "ed25519:1111111111111111111111111111111111111111111111111111111111111111111111111111111111111111";
  }
}

// ─── THE VESSEL ────────────────────────────────────────────────

export class SpacedeckVessel {
  private client: AxiosInstance;
  private signer: AgentSigner;

  constructor(
    socketUrl: string = 'http://127.0.0.1:8005',
    signer: AgentSigner = new MockSigner()
  ) {
    this.client = axios.create({
      baseURL: socketUrl,
      headers: { 'Content-Type': 'application/json' },
      timeout: 15000,
    });
    this.signer = signer;
  }

  /**
   * Check the Universal Socket's operational status.
   */
  async status(): Promise<SocketStatus> {
    const { data } = await this.client.get('/status');
    return data;
  }

  /**
   * Execute a deterministic strike through the 4-gate pipeline.
   * 
   * 1. Signs the intent with the agent's Ed25519 hot-key
   * 2. Submits the signed envelope to the Universal Socket
   * 3. The Socket routes through Auth → Oracle → Adapter → Settlement
   * 
   * Capital bounds are enforced on-chain by the PDA Budget Delegation.
   * 
   * @param intent - The institutional intent to execute
   * @returns The settlement response with telemetry
   */
  async strike(intent: InstitutionalIntent): Promise<KineticResponse> {
    // Step 1: Sign with agent hot-key
    const signature = await this.signer.sign(intent);

    // Step 2: Compile the signed envelope
    const request: ExecutionRequest = {
      payload: intent,
      signature,
    };

    // Step 3: Submit to the Universal Socket
    const { data } = await this.client.post('/v1/strike', request);
    return data;
  }
}
