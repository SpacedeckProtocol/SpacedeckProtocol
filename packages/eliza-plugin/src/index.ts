import { Action, Plugin, IAgentRuntime, Memory, State } from '@elizaos/core';
import { SpacedeckVessel, MockSigner, InstitutionalIntent } from '@spacedeck/sdk';

/**
 * Spacedeck Eliza Plugin — V6.0 PDA-Aligned
 * 
 * Executes deterministic SWAP intents through the Spacedeck 4-gate pipeline.
 * Auth: Ed25519 Agent Hot-Key + On-Chain PDA Budget Delegation.
 */
export const executeIntentAction: Action = {
    name: 'EXECUTE_SPACEDECK_STRIKE',
    similes: ['SETTLE_TRADE', 'DEPLOY_CAPITAL', 'SOLANA_SWAP'],
    description: 'Execute a swap through the Spacedeck 4-gate pipeline (Auth → Oracle → Jupiter → Jito).',
    validate: async (runtime: IAgentRuntime, message: Memory) => {
        const socketUrl = process.env.SPACEDECK_SOCKET_URL || 'http://127.0.0.1:8005';
        return !!socketUrl;
    },
    handler: async (runtime: IAgentRuntime, message: Memory, state: State, options: any, callback: any) => {
        const socketUrl = process.env.SPACEDECK_SOCKET_URL || 'http://127.0.0.1:8005';
        const vessel = new SpacedeckVessel(socketUrl, new MockSigner());
        
        try {
            const intent: InstitutionalIntent = {
                intent_id: `eliza-${Date.now()}`,
                agent_id: 'eliza-agent',
                execution_params: {
                    action: 'SWAP',
                    asset_in: 'USDC',
                    asset_out: 'SOL',
                    amount_in_base: 10.0,
                    max_slippage_bps: 25,
                    target_dex_route: 'JUPITER_V1',
                },
            };

            const receipt = await vessel.strike(intent);
            
            if (callback) {
                const oracleInfo = receipt.oracle_price 
                    ? ` Oracle: SOL @ $${receipt.oracle_price.toFixed(2)}.` 
                    : '';
                callback({
                    text: `[SPACEDECK] ${receipt.status}.${oracleInfo} TX: ${receipt.tx_hash || 'pending'}`,
                    action: 'EXECUTE_SPACEDECK_STRIKE'
                });
            }
            return receipt.status !== 'AUTH_REJECTED';
        } catch (error: any) {
            console.error('[SPACEDECK] Strike failed:', error.message);
            return false;
        }
    },
    examples: []
};

export const spacedeckPlugin: Plugin = {
    name: 'spacedeck',
    description: 'DeFi execution for Eliza agents via the Spacedeck 4-gate pipeline with PDA Budget Delegation.',
    actions: [executeIntentAction],
    evaluators: [],
    providers: [],
};

export default spacedeckPlugin;
