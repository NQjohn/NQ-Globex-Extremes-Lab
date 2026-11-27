# Independent limited review: selective detection

Reviewer: source_cross_asset agent, 2026-11-27. Read-only review of frozen `selective_detection/features.py`, `run.py`, tests and protocol while its calculation proceeds. No fit, threshold change, model selection or large private archive load was performed.

## Conclusion

No blocking causal defect found in this code review. This is not certification of supplier prices, historical receipt times, complete source coverage or eventual predictive performance.

- Features consume the observable prefix, a previously closed D20 and previously closed volume normalizers. Final targets, first occurrences and final quality are attached after candidate construction, not supplied to predictive features.
- Training pools require `end < cutoff`. Each eligible day/side has total training weight one across its candidates.
- Threshold banks store genuinely prequential raw scores and admit only already closed days (`end < cutoff`), with total threshold weight one per day. Thresholds and models are frozen monthly before the first session open. Historical raw-score drift across successive models is a limitation, not lookahead in this implementation.
- Current-session scores are appended to the bank only after processing that session. Batched scoring uses rowwise features and the fixed model; it does not normalize against future candidates.
- Emission uses the first chronological score strictly exceeding the frozen threshold, separately by side. There is at most one immutable current-close signal per side, two total. No final truth enters the stop decision.
- The fitted objective is capture of the complete final extreme within 10 points. Strict anticipation is a separate evaluation; this model does not train a strict-future target.
- The validation gate concerns precision, correct counts and a whole-week paired contrast. It does not establish 50% joint capture or independent validation.

## Limited reporting discrepancy

The protocol requests an explicit boundary category. The runner groups `first1m == emitted_at` (recorded `delay_minutes == 0`) into `near_formation`, rather than a separate `boundary` count. Strict anticipation remains correctly limited to `first1m > emitted_at`; decisions and captures are unaffected. A separate count from archived zero delays can disclose the boundary cases without modifying frozen code or scores. This discrepancy was reported to the parent before results were available to this reviewer.

## Checks executed

- `python -B -m research.parallel_20261127.selective_detection.test_selective`: 3 tests passed.
- Small-file byte hashes matched the frozen manifest for code, features, tests and protocol. No large cache rehash was undertaken during the parent's calculation.
- `git check-ignore -v` confirmed `.private/features.npz`, `.private/days.json` and `.private/raw_scores.npz` are ignored by the namespace `.gitignore`.

Frozen SHA256:

| File | SHA256 |
|---|---|
| run.py | 38911b8b8e03d325e5cd7a8e4c12724772e5b49e8542e2ea8441cae8bee202fb |
| features.py | 73bf0d6d374f9dc73368d8786875e3f661550574a61ab152ad00ba8a53496367 |
| test_selective.py | 6d6068b1724b4c158f1a33caf196a01d04bc6473540c79f543236bd74132256b |
| protocol | 4cf4c724230c167451b9e23fc19cc87b2413b79087664fb80b107b38fbad4629 |

No output performance recomputation, independent candidate-generator reconstruction or supplier audit is claimed here. No files belonging to selective_detection were edited.
