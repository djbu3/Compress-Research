# Study log · 13 December 2026

The directory writer_loss is independent of the earlier archive. Everything here is private. UTC times can be checked against [the local invocation log](logs/commands.tsv) and the three Spark logs. The prior 28-mechanism sweep and capped trajectories were reused as motivation. This round focuses on acquisition.

| UTC | Decision and outcome |
|---|---|
| 11:21–11:26 | Read prior study, isolated session data, reconstructed support histories and wrote design. Started independent semantic reads. |
| 11:26–11:34 | Ran initial verifier. Constant labels required stopping, quarantining all intermediate fits and introducing control fixtures. Constructed graph dialogues and ran the first 216 synthetic event reports. |
| 11:34–11:40 | Completed the corrected turn checks and 3,339 graph checks. Fit the development estimator on the first 788 permitted turns. Tested controls, random-seed sensitivity and singleton ranking diagnostics. The first atomic prompt failed calibration. |
| 11:40–11:46 | Froze sampling from seed residuals, generated 54 adaptive sessions and ran 848 additional checks. The prespecified decision criteria were unchanged. Added exploratory length, mass, explicit proposition and price interventions. |
| 11:46–11:50 | Finished 7,315 atom checks under the revised rubric. Independent ratings indicated severe overacceptance. Fitted and scored all policies. Started a separate cache replay. |
| 11:50–11:55 | Scored newly required pair combinations, compared live calls, recomputed primary endpoints and acquired separate blind judgments. An intervention replayed rankings after filtering additions. |
| 11:55 onward | Verified raw speaker coding, diagnostic controls, blind packet checks, full cache replay and supporting material. |

## Negative results and failures

The first rubric assigned the same class to all 1,738 examined messages. See [abort log](logs/realverify.log), [discarded verifier](failed/label_v1.py) and [first atomic rubric](failed/rubric_wave1.py). A transfer file initially contained only 432 of 833 rows during a running job. A key error caught it before analysis. Subsequent completeness checks cover every turn and claim. The atomic checker retained only 19 comparison proposals as already covered, which is implausible alongside the reader sample.

The independent replay began before the final audit cards were written. It reproduced construction, ranking, grading, Monte Carlo controls and offline opportunity calculations, then stopped at the missing card file. The replay runner now copies the released packets at the audit step. Resumption completed the remaining routines, both test suites and file checks. An unset directory variable affected its final status print. The corrected comparison ran separately. The combined replay took about 521 seconds including failed exits and resumption, with peak RSS about 594 MiB. [Comparison record](logs/compare.log). The full replay was executed in stages. Regeneration of GPU model outputs was deliberately excluded.

The 30-minute internal target applied to GPU worker time. The four completed writer/checker processes reported 207.25, 474.85, 162.37 and 322.61 seconds including initialization. Reranking reported 89.20. The failed checker reported 179.95 seconds of initialization and 88.64 seconds of logged work through its last complete batch. These total roughly 25.4 minutes of documented worker time. Setup, shutdown, transfer, additional incomplete work, CPU analysis and review are separate. This is not a utilization measurement. No cloud inference or purchased compute was used.
