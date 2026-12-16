# Postfiatd VaultSet Safety Assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line citations verified in a local checkout of that commit.

## Source inventory
- `src/xrpld/app/tx/detail/VaultSet.cpp` L34-L42 checkExtraFeatures: DomainID requires featurePermissionedDomains.
- VaultSet.cpp L44-L80 preflight: zero VaultID, empty/oversize Data, negative AssetsMaximum, no field updated — all `temMALFORMED`.
- VaultSet.cpp L82-L135 preclaim: vault missing `tecNO_ENTRY`; non-owner `tecNO_PERMISSION`; share issuance missing `tefINTERNAL`; domain set only on private vaults `tecNO_PERMISSION`, nonzero domain must exist `tecOBJECT_NOT_FOUND`, issuance must be RequireAuth `tefINTERNAL`.
- VaultSet.cpp L137-L202 doApply: update Data/AssetsMaximum/DomainID; AssetsMaximum nonzero below AssetsTotal `tecLIMIT_EXCEEDED` L167-L171; zero AssetsMaximum means unlimited.

## Findings
- F1 (low): AssetsMaximum cannot be lowered below current AssetsTotal (tecLIMIT_EXCEEDED) — owner cannot strand existing depositors by cap alone.
- F2 (info): zero AssetsMaximum is unlimited, not zero-cap — modelled limit-zero-unlimited.
- F3 (low): domain can only be set on originally-private vaults; public vaults cannot become permissioned later.
- F4 (info): no-op updates are malformed, preventing fee-burning empty transactions.

## Claim-to-evidence index
- Preflight shape: [source-derived] VaultSet.cpp#L44-L80; cases zero-vault-id, data-empty, data-ok, assets-max-negative, nothing-updated, update-ok.
- Preclaim gates: [source-derived] VaultSet.cpp#L82-L135; cases vault-missing, not-owner, issuance-missing, domain-on-public, domain-missing, domain-clear-zero-ok, issuance-not-private, preclaim-ok.
- Limit semantics: [source-derived] VaultSet.cpp#L167-L171; cases limit-below-total, limit-equal-total, limit-zero-unlimited, limit-above-total.
- Account deletion interaction: [source-derived] gone vault tecNO_ENTRY; case account-deletion-vault-gone. [unsupported] live deleted-vault state.
- Resource exhaustion: [modelled] fee-bounded set count; cases resource-exhaustion-1000-sets, resource-exhaustion-fee-bound. [unsupported] live load test.
- Manifest integrity: [modelled] cases manifest-report.md, manifest-README.md, manifest-tamper-detected with full SHA-256 digests.

## Reproduction
`bash run_all.sh` verifies `evidence/SHA256SUMS` before regeneration, runs `harness/vaultset.py`, prints `harness=PASS`, regenerates and re-verifies the manifest. CI runs the same plus a tamper-abort job.
