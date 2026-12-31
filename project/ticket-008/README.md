# Ticket 008: Document Polish registrar NS cutover and Plesk subdomain quirks

- **ID**: ticket-008
- **Owner**: antigravity (SESSION_EXECUTION_AUTHORIZATION from human request 2026-12-31)
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-31

## Goal and scope

Fill observed documentation gaps discovered during a live `prototypowanie.pl`
Plesk + `aftermarket.pl` + `premium.pl` operation using `cotutorial`, `twinerd`,
and `lockerless`:

1. Document `aftermarket.pl` and `premium.pl` control planes, URLs, API vs panel
   behavior, and Chrome CDP / Lockerless automation notes in `docs/METHODS.md`.
2. Add recipe `R15` for listing domains and switching nameservers safely at
   `aftermarket.pl` / `premium.pl` in `docs/RECIPES.md`.
3. Record observed registrar, DNSSEC-default, cookie-overlay, subdomain `/mail`,
   and CoTutorial/Playwright runtime pitfalls in `docs/PITFALLS.md`.
4. Link `R15` from the LLM decision tree in
   `docs/SERVICE/PLESK_OPERATIONS_LLM_GUIDE.md`.

No secrets, account identifiers, session tokens, or live host mutations are
included in this repository change.

## Acceptance criteria

- [x] AC-01: Scope authorized by the human owner request on 2026-12-31 (`uzyj wellmanifest/plesk i innych jesli nie wiesz jak uzywac tych serwisow i uzupelnij jesli zauwazysz luki`).
- [x] AC-02: `docs/METHODS.md` documents `aftermarket.pl` and `premium.pl` control planes and the Plesk 18.0.83 subdomain `GET /domains/{id}/mail` HTTP 500 observation.
- [x] AC-03: `docs/RECIPES.md` includes copy-ready recipe `R15` with DS preflight, obstruction check, no-replay attempt marker, and authoritative `.pl` verification.
- [x] AC-04: `docs/PITFALLS.md` documents observed `aftermarket.pl` / `premium.pl` and CoTutorial/Playwright pitfalls without secrets.
- [x] AC-05: `docs/SERVICE/PLESK_OPERATIONS_LLM_GUIDE.md` routes Polish registrar operations to `R15`.
- [x] AC-06: `./project/governance-check.sh` and `wellman check` run cleanly in this worktree (0 errors).

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 52/100 |
| Complexity | M |
| Estimated effort | 53 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
