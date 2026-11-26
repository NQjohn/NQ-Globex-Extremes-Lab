# V55 correlated renderer independent synthetic review

26 November 2026. Scope: renderer, unchanged original022 renderer and MonthlyDistribution interface, selection gate, statistical/audit protocols, runner transport and synthetic tests. No historical cache, market rows, real fit, prediction or score was read or produced. This review is implementation evidence, not authorization to run before the final freeze.

Outcome: no unresolved implementation finding in the reviewed renderer snapshot. One causal timestamp finding was communicated before freeze and fixed by the builder: ordinary comparisons admitted NaT historical ends or donor lineage. `aware_stamp` now rejects missing/naive historical ends before source access and cache return, and rejects missing/naive donor training/fit timestamps before constructing the original pair. New regressions cover both paths.

The renderer queries the original MonthlyDistribution once per publication and snapshots its ordered paired donors, weights, state probabilities and lineage. Both original Scott forecasts consume that same snapshot. The rho-zero/control paths return complete intact original dictionaries, preserving original tie behavior. Weighted Pearson uses only strict state3 donors with positive original weights, normalizes only for rho estimation, uses weighted centered moments, clips to [-.95,.95], and uses zero for insufficient or constant support. Original tiny negative non-state3 atoms are retained without clipping; state3 remains strictly above 1e-9 on both axes.

Inspection against SmoothRectangle confirms the same all-donor effective support and Scott bands, stable weighted quantiles, 24 quantile grid, candidate union, quarter-tick projection, width rounding and original interval_mass operations for states0/1/2. State3 retains original weights and effective bandwidth floors. Both caps share state3 means, scales, weights and rho. No feature or support-selection change is introduced.

The complete original pair exists before correlated selection. Either unresolved cap or recoverable numerical failure returns the original pair for BOTH caps. Schema failures raise. Repeated numerical evaluation is checked against the first gate decision. Correlated winners use the fixed all-contender bounds rather than point-score rank alone. The audit protocol separately requires complete-grid independent recurrence, conditional-normal quadrature for winners and all relevant contenders, and global invalidation on unresolved audit evidence. Engineering floating-point padding and estimated quadrature errors remain explicitly distinct from rigorous rounding certificates.

The pair cache binds historical input and selected current publication fields; current outcomes are excluded and poisoned-outcome tests pass. Guards run before cached returns. Returned predictions and audits are defensive copies; cap request order does not alter the pair. The sidecar serializes complete diagnostics, binds canonical JSON SHA, flushes/fsyncs before a forecast escapes, writes once per publication and exclusively creates its output. A nonfinite diagnostic aborts publication.

The transport preflight rejects implementation-only configuration before feature access, requires exact frozen config/source bytes and declared SHA bindings, fixes experiment/evaluation/reserve/train/cap/input paths and rejects existing results, journals or numerical sidecars. The final config must still supply the reviewed complete source-hash set and undergo root's commit/push/remote-SHA verification. Current synthetic approval does not certify that future final preflight or historical parity has passed. In particular, exact original022 historical journal parity and ALL1551 denominator/full-grid audits remain required.

Verification command: `rtk python -m pytest -q tests/test_correlated_renderer_v55.py tests/test_correlated_renderer_transport_v55.py tests/test_correlated_selection_v55.py tests/test_correlated_kernel_v55r1.py --basetemp D:/Projets/nq_globex_extreme_lab/tmp/pytest_v55_independent_canonical`. Result: **165 passed in 12.02s**, no warnings reported. All fixtures were synthetic; the three transport tests cover pair-sidecar persistence, nonfinite diagnostic failure, and the implementation gate.

Reviewed working-byte SHA256:

| File | SHA256 |
| --- | --- |
| src/models/correlated_renderer_v55.py | cb2d3e0bbeb530b472df1b1db313fc1b571731a2875603d7e341aeef95f9b317 |
| scripts/run_correlated_renderer_v55.py | 5e353efb4b5d620881990432f45e3e6bf829deac43285cef73b7ce12178e309c |
| tests/test_correlated_renderer_v55.py | fda3ec4e251b76179340b21c83081b178c0e724e323e9f92e53bd5407ffc6f6c |
| tests/test_correlated_renderer_transport_v55.py | 25debd00496e0637506591cae18881fbe51e9b05735275578ec8babe97de5330 |
| docs/CORRELATED_RENDERER_V55_STATISTICAL_PROTOCOL.md | 174cc6435b40971abf57db32b4c7ff985613acb223118b87553aef480adde0df |
| docs/CORRELATED_RENDERER_V55_AUDIT_PROTOCOL.md | 41e676e5e88939ab90ebf6aa24d3c467a31a4f45b08359225c37bef0400d4e23 |

Inherited source/calendar/ATR/vintage limitations, reused exploratory validation, immutable W1/W2 caps and closed NQ2025+ reserve remain unchanged. No performance or production claim follows from this review.
