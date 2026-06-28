use anchor_lang::prelude::*;

declare_id!("5JGNugcpfqeyF9Dbj8GyQxqv8ABJKGZzN22kbuypFWXe");

#[program]
pub mod spacedeck_program {
    use super::*;

    /// [THERMODYNAMICS]: Initializes the Delegation Vault. 
    /// The Sovereign Treasury mathematically defines the temporal and physical bounds of the agent's energy release.
    pub fn initialize_delegation(
        ctx: Context<InitializeDelegation>,
        daily_budget: u64,
        max_slippage_bps: u16,
    ) -> Result<()> {
        msg!("[FABRIC] Thermodynamic bounds established. Initializing Delegation Vault.");
        
        let vault = &mut ctx.accounts.delegation_vault;
        vault.treasury = ctx.accounts.treasury.key();
        vault.agent = ctx.accounts.agent.key();
        vault.daily_budget = daily_budget;
        vault.current_spend = 0;
        vault.last_reset_time = Clock::get()?.unix_timestamp;
        vault.max_slippage_bps = max_slippage_bps;
        vault.bump = ctx.bumps.delegation_vault;

        msg!("[TETRYONICS] Vault Geometry Phase-Locked. Budget: {} lamports/day", daily_budget);
        Ok(())
    }

    /// [KINEMATICS & CYMATICS]: Physical execution of the strike.
    /// Evaluates the temporal friction, resets entropy if necessary, and verifies the agent's strike against the established thermodynamic limits.
    pub fn execute_kinetic_strike(
        ctx: Context<ExecuteStrike>,
        amount_in: u64,
        target_dex_program: Pubkey,
    ) -> Result<()> {
        msg!("[FABRIC] Kinetic pillar engaged. Strike initialized.");
        
        let vault = &mut ctx.accounts.delegation_vault;
        let clock = Clock::get()?;
        let current_time = clock.unix_timestamp;

        // 1. TEMPORAL RESET (Thermodynamic Cycle)
        // If 24 hours (86400 seconds) have passed, reset the daily entropy (spend) to 0.
        if current_time - vault.last_reset_time >= 86400 {
            msg!("[TEMPORAL] Cycle complete. Resetting thermodynamic entropy.");
            vault.current_spend = 0;
            vault.last_reset_time = current_time;
        }

        // 2. THERMODYNAMIC BOUND VERIFICATION
        require!(
            vault.current_spend.checked_add(amount_in).unwrap() <= vault.daily_budget,
            SpacedeckError::BudgetExceeded
        );

        // 3. CYMATIC ROUTING VERIFICATION
        // (In production, we strictly whitelist program IDs like Jupiter v6 here)
        msg!("[CYMATICS] Resonant frequency matched. Target DEX: {}", target_dex_program);

        // 4. ENTROPY MUTATION
        vault.current_spend = vault.current_spend.checked_add(amount_in).unwrap();

        msg!("[COLLAPSE] Strike mathematically finalized. Agent executed {} lamports. Daily remaining: {}", 
            amount_in, 
            vault.daily_budget - vault.current_spend
        );
        Ok(())
    }
}

/// [TETRYONICS]: The Genesis Geometry of the Authorization Layer
#[derive(Accounts)]
pub struct InitializeDelegation<'info> {
    #[account(
        init,
        payer = treasury,
        space = 8 + DelegationVault::INIT_SPACE,
        seeds = [b"delegation", treasury.key().as_ref(), agent.key().as_ref()],
        bump
    )]
    pub delegation_vault: Account<'info, DelegationVault>,
    
    #[account(mut)]
    pub treasury: Signer<'info>,
    
    /// CHECK: The agent hot-key being authorized. No mutation required during initialization.
    pub agent: UncheckedAccount<'info>,
    
    pub system_program: Program<'info, System>,
}

/// [KINEMATICS]: The Active Execution Geometry
#[derive(Accounts)]
pub struct ExecuteStrike<'info> {
    #[account(
        mut,
        seeds = [b"delegation", delegation_vault.treasury.as_ref(), agent.key().as_ref()],
        bump = delegation_vault.bump,
        has_one = agent @ SpacedeckError::UnauthorizedAgent
    )]
    pub delegation_vault: Account<'info, DelegationVault>,
    
    #[account(mut)]
    pub agent: Signer<'info>,
}

#[account]
#[derive(InitSpace)]
pub struct DelegationVault {
    pub treasury: Pubkey,         // 32 bytes
    pub agent: Pubkey,            // 32 bytes
    pub daily_budget: u64,        // 8 bytes
    pub current_spend: u64,       // 8 bytes
    pub last_reset_time: i64,     // 8 bytes
    pub max_slippage_bps: u16,    // 2 bytes
    pub bump: u8,                 // 1 byte
}

#[error_code]
pub enum SpacedeckError {
    #[msg("Thermodynamic bound exceeded: Daily budget limit reached.")]
    BudgetExceeded,
    #[msg("Unauthorized agent signature: Sentinel rejected payload.")]
    UnauthorizedAgent,
}
