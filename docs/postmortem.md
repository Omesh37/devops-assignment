# Postmortem: video generation failed after a frontend deployment

**Type:** blameless. The incident, people and figures are fictional (from the assignment brief).
**Status:** draft. **Severity:** SEV-1 (core paid feature unavailable, customer credits lost).

## 1. Summary
A new frontend version was deployed manually on a Friday morning. The production frontend was calling `http://localhost:8000/api`, an address that points to each user's own computer. Sign-ups continued, but every Generate Video click failed while credits were still deducted. The first complaint arrived by WhatsApp. The old version was restored manually at 14:10.

## 2. Impact
- 312 generations failed.
- Credits for those generations had not been refunded at 14:10.
- Outage window: up to 4 h 05 min (10:05 deployment to 14:10 restore).
- Unknown: number of users affected, credits lost, and effect on revenue and trust.

## 3. Timeline (IST)
| Time | Event | Since deployment |
|---|---|---|
| 10:05 | New frontend deployed manually | 0 |
| 10:20 | Generate Video clicks failing; credits deducted | 15 min |
| 12:40 | First customer complaint by WhatsApp | 2 h 35 min |
| 13:30 | Developer finds the `localhost` API address | 3 h 25 min |
| 14:10 | Old version restored manually | 4 h 05 min |

## 4. Root cause
The production build contained a development API address, and nothing in the release process could reject it.

Contributing factors:
- Deployment was manual, with no required checks.
- No test ran the Generate Video journey after deployment.
- Credits were deducted without confirmation that a video was produced.
- Rollback was manual, with no documented trigger.

The brief does not say how the address entered the build. A development value used as a default, or a wrong environment file, are possibilities to check, not findings.

**Open question:** if the frontend only called `localhost`, the generation request could not have reached the production backend. Credits must therefore have been deducted through another path, such as a separate call. This path must be identified, because it lets credits change without a job.

## 5. Detection gap
Failures were visible from 10:20, but the team learned of them at 12:40, 2 h 20 min later, from a customer. Requests sent to `localhost` never reach the server, so server error rates could stay normal. Monitoring therefore has to check what the user's browser receives and whether successful generations are still happening.

## 6. What went well, and what did not
- **Went well:** the previous version could be restored, and a developer identified the cause.
- **Did not:** detection depended on a customer, 40 minutes passed between the cause being found and service being restored, and refunds were not part of recovery.

## 7. Identifying and refunding affected users
1. Freeze the evidence: export credit transactions, job records and deployment times.
2. Select every credit deduction from 10:05 to 14:10 that has no successful video.
3. Include later cases from browsers still running the cached bad version.
4. Compare the result with the reported 312 failures and explain any difference.
5. Refund through new ledger entries, never by editing balances by hand. Use the original transaction ID as a unique key so a refund cannot be applied twice.
6. Have a second person review the list before and totals after.
7. Tell affected users what happened and what was refunded.

The demo project keeps balances and job states but **no credit ledger**, so this plan cannot yet be run against it.

## 8. Prevention
| Control | How it helps | State in demo project |
|---|---|---|
| CI check rejecting `localhost` in `web/` | Stops this bad value before release | Added; passes on the correct config. Not yet tested with a bad value, and it does not block manual deployment |
| `FrontendMisconfigured` alert | Detects a wrong served API address, designed to fire in about 2 min | Added; record the drill result here |
| Deduct only on success | Failed jobs cost the user nothing | Implemented; failed load-test jobs were not charged |
| Post-deployment browser test | Catches any broken generation journey | Not built |
| Alert when generations stop while users are active | Catches causes the config check misses | Not built |
| Automated deployment with rollback | Shortens recovery | Not built |

The config check only recognises one expected line in `config.js`. It cannot detect other frontend faults.

## 9. Corrective actions
Owners are fictional roles. P0 is before the next release, P1 within two weeks, P2 within a month.

| # | Action | Owner | Priority | Done when |
|---|---|---|---|---|
| 1 | Identify and refund affected users | Backend lead | P0 | Reviewed refund total matches the ledger |
| 2 | Block releases containing development addresses | DevOps | P0 | A test release with `localhost` is rejected |
| 3 | Route all credit changes through the job lifecycle | Backend lead | P0 | No other path can deduct credits |
| 4 | Deploy only through a pipeline with required checks | DevOps | P1 | Manual production deployment is disabled |
| 5 | Run a synthetic Generate Video journey after deployment and on a schedule | QA | P1 | A broken build alerts within 5 min |
| 6 | Add one-command rollback with a clear trigger | DevOps | P1 | Rollback drill takes under 5 min |
| 7 | Add an append-only credit ledger | Backend lead | P1 | Every balance change can be traced |
| 8 | Define on-call, alert delivery and a rule for Friday releases | Engineering manager | P2 | Documented and tested |

## 10. Lessons
Monitor the user's journey, not only the server. Treat credit changes as financial records. A release should be rejected by a machine before it can be noticed by a customer.