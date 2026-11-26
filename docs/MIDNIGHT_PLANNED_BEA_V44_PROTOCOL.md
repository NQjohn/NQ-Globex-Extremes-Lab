# EXP-20261126-052 — initial annual planned BEA dates

Prepared before feature generation and scores,26November2026. One information
hypothesis: initial annual planned GDPandPersonalIncomeAndOutlays dates and
their proximity may add conditional context beyond original022.026already
tested announced BLS/FOMCcalendar inputs; it did not test these BEAfamilies.
This is not a rerun with a different model, source-year selection, numerical
surprise or GDP-versus-PIO hyperparameter grid. No coverage improvement presumed.

Source scope is the existing OMBannual PDFdocuments2019/2021/2022. Detailed
facts/visualQA/provenance belong to docs/PLANNED_BEA_V44_PROTOCOL.md. Dates mean
INITIALANNUALPLANNEDDATES, not actual release dates or event flags. A later
rescheduling does not rewrite the original plan. No intraday release time,
observed macro value, revision, surprise or realized market reaction is used.
Do not claim hindsight-corrected actual-event history. Source months can contain
multiple planned events and other months none; keep every full ISOdate, never
infer a one-event-per-month pattern from a monthly table.

Historical PDFbyte vintage is only partially supported:
exact_historical_pdf_bytes_certified=false, explicitly. The source-year Jan1
known_at gate prevents use before the declared availability date; it does not
certify that the exact downloaded byte sequence was distributed then. This
research limitation remains even if performance improves. No new knowledge
claim is inferred from a current official-host URL alone. Source agent/root
verify the fixed facts and gate before generation; model never fetches PDFs.

Seven source columns only:

    planned_bea_known
    planned_bea_GDP_today
    planned_bea_GDP_days_until
    planned_bea_GDP_days_since
    planned_bea_PIO_today
    planned_bea_PIO_days_until
    planned_bea_PIO_days_since

Use sourceyear equal to session year and known_at<=publication cutoff BEFORE
reading dates. For a known sourceyear, today tests membership in its initial
planned date list; nonmissing days_until/days_since are nearest same-year distances capped31.
No crossing year boundaries, future-year schedule borrowing or manufactured
dates for missing years. When no date exists on a side in that sourceyear,
that direction staysNone even while known=1; never invent a31day boundary event.
The today fields remain finite binary values in known years. Unknown sourceyear has
known0and ALLsixotherfieldsNone, not zero event flags. Existing model training
imputation may process these missing inputs with its learned medians/indicators;
the source cache itself never fills an unknown calendar. The known flag and
missingness can encode source-year/regime and within-year boundary information; controls explicitly
separate that from calendar-date content.

Append these columns to immutable v8snapshots with all legacy fields, labels,
contracts, anchors, ATRand eligibility unchanged. Preserve original global
feature_source_latest and record planned_bea_source_known_at separately, with
its own cutoff fence. Do not infer actual events from current targets. Raw PDFs
and any licensed/proprietary materials retain their redistribution restrictions;
public manifests contain permitted provenance/aggregate facts rather than secrets.

Four methods timesW1/W2=eight evaluations. Feature setplanned_context is exactly
original022deviations plus the seven planned_bea columns:

1. bea_baseline drops all seven columns: exact022control.
2. bea_blank retains dimensions but masks all seven toNone.
3. bea_availability retains the true source-known flag; every KNOWNnonmissing
   value among the six other columns becomes0, while missing values remainNone.
4. bea_calendar retains actual initial-planned-date features.

Thus availability and calendar have identical feature dimensions AND missingness
indicators. Calendar-minus-availability is the primary content contrast.
Availability-minus-blank includes the known flag and repeated missingness encoding,
not an isolated coefficient on one flag. Blank-minus-baseline diagnoses added
constant dimensions/forest-randomness effects. A direct calendar-versus-baseline
comparison combines these effects and cannot alone establish useful date content.

Same originalScott placement and leaf forest128trees,depth6,leaf20,maxfeatures.8,
seed271828, monthly last504closed scorable sessions,min60and original fallback.
No new loss, samples, kernel, state calibration, temporal architecture or alpha
reweighting. Only historical closed labels fit the model. Dictionaries are copied
when masking; original features/targets remain unmodified. Current HOD/LOD/
future extremes/state/target certification do not enter the publication query.

Source-year availability is partial and cannot be used to remove difficult years
or restrict the primary denominator. All1551eligible2019–2024sessions remain,
including unknown-sourceyears. Missing forecasts and23uncertifiable targets fail.
Do not choose GDPversusPIOor one year after seeing validation. Calendar inputs
are merely hypotheses; a planned date may cease to describe expected activity
after a later announcement, and the initial-plan design deliberately does not
repair that with hindsight. Its weaknesses are not proof of a broader absence
of predictive macro information.

One contiguous immutable zone per extreme,tick.25,W1total50points,
W2total50*anchor/27000unchanged. Final NQ2025+closed; no completed midnight-
start candle, raw rollover TR, production or execution. Calendar/ATR/receipt/
other external-vintage limits inherited. Validation repeatedly reused; scores
and unadjusted temporal intervals exploratory, not independent confirmation.

Two freezes: fixed source facts/builder/model/parameters before feature generation;
then actual cache/manifest/code hashes before any052scores. Do not invent hashes
or silently revise initial planned dates after generation. Any source correction
requires explicit invalidation/rebuild and renewed lineage checks. Unknown years
remain unknown, no calendar-series extension under this experiment after scores.

Before scores: sourceagent/root independent annual-date and feature definitions,
same-month multiple-date retention, future known_at poison and same-year/cap31
boundaries. Eight model tests passed: exact022control; matched dimensions/missingness;
fresh masked-value poison; direct current-target poison; cutoff/backward/final
fences, monthly cache, unknown context still predicts and caps/ticks. Tests are
also exercised on known January-before-first/December-after-last directional
missingness, preserving None and successful forecasts. They are
synthetic, not macro facts or predictive performance claims. Parent records full
total before PhaseAfreeze. After generation/scores: alllegacy fields preserved,
initial-date/sourcevintage/hash verification, exact022control, independent input
masks/forest/support/bandwidth/grid/CDF/rendu audit, allmetrics/year/state/future/
missing/fence checks and paired temporal comparisons. Report source availability
on1551validation sessions and preserve negative outcomes without method retuning.
