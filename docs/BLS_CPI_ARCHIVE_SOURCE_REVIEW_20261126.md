# BLS CPI-U headline archives — feasibility and publication chronology

26 November2026. Source review only, not058model authorization. A small sample
of official releases/policies was read; no108release extraction, source-feature
generation, fit or score. No NQ2025+data opened; frozen057 unchanged. VVIX stays
pending its separate vintage/derived-use issues.

Repository inventory found CPI dates/flags in v8 and026advance calendar,
plus052planned BEA dates. These represent scheduled releases, not numerical
inflation. No tested actual CPI-level/12month inflation feature or named local
CPI-value cache was found. The distinct candidate information is the most
recent ALREADY-PUBLISHED headline inflation level, not today's forthcoming
08:30announcement, surprise or an improved release-calendar reconstruction.

## Exact economic identity and publication samples

Target identity: Consumer Price Index for All Urban Consumers, U.S. city
average, ALL ITEMS,12month percent change, NOT seasonally adjusted. Select the
explicit contemporaneous headline sentence about the preceding12months,
crosschecked against the same release's unadjusted12month All items table cell.
Do not substitute CPI-W, chained C-CPI-U, core ex-food-energy, regional indexes,
annual-average change, SA monthly change, or a current database series. Do not
recompute a rounded headline from today's index levels.

The official archive lists dated releases back through the research window;
it warns that archived numbers may differ from later releases. This gives a
dated publication artifact, not an automatic guarantee that every archived
HTML/PDF byte is the original uncorrected byte. [BLS CPI release archive](https://www.bls.gov/bls/news-release/cpi.htm).

Sample findings below record only identity/time/presence, not predictor values:

| Official artifact | Reference period | Printed public embargo end | Headline12monthNSA present | Qualification |
|---|---|---|---|---|
| [20 January2016 HTML](https://www.bls.gov/news.release/archives/cpi_01202016.htm) | December2015 | 08:30EST20January2016 | Yes, opening CPI-U narrative | Release-year differs from reference-year |
| [11 January2019 HTML](https://www.bls.gov/news.release/archives/cpi_01112019.htm) | December2018 | 08:30EST11January2019 | Yes | Archive has a dated release identifier |
| [10 February2022 PDF](https://www.bls.gov/news.release/archives/cpi_02102022.pdf) | January2022 | 08:30ET10February2022 | Yes | PDF reissued for erroneous tables; note explicitly states text/elsewhere correct as originally published |
| [13 February2024 HTML](https://www.bls.gov/news.release/archives/cpi_02132024.htm) | January2024 | 08:30ET13February2024 | Yes | Opening CPI-U paragraph and TableA distinguish NSA12month from SAmonthly |

The2022HTML endpoint timed out in this browser; its official PDF is readable.
No account or API key was needed for these primary pages. Printed EST/ET times
must be interpreted using the actual release date and America/New_York DST,
not a fixed UTC offset applied across all months.

## Reuse rights and revision distinction

BLS explicitly places its published hard-copy/electronic material in the
public domain, except previously copyrighted photographs/illustrations, and
requests source citation. Its emblem has separate trademark protection. The
headline numerical/text data considered here do not require Cboe-like private
derivative-use assumptions; cite BLS and do not copy protected imagery/logos.
[BLS copyright statement](https://www.bls.gov/opub/copyright-information.htm).

BLS states CPI-U/W do not undergo routine late-response revisions and are final
when issued, BUT rare collection/compilation errors are corrected. Corrections
are flagged, potentially via subsequent release/errata, and values can be
temporarily suppressed. C-CPI-U is different and revised; SAindexes are revised
annually over the previous five years. Thus “NSA is never corrected” would be
false. [BLS correction/revision policy](https://www.bls.gov/opub/hom/cpi/presentation.htm).

Concrete2024 archive exceptions demonstrate the distinction:

- [12June2024 release](https://www.bls.gov/news.release/archives/cpi_06122024.htm) was reissued that day to correct the CPI-W narrative, a different population and statistic from the chosen headlineCPI-U12month field.
- [11July2024 release](https://www.bls.gov/news.release/archives/cpi_07112024.htm) was reissued to remove unpublished inpatient-hospital subseries values, not described as a correction of the headlineCPI-U all-items narrative.

Their notes describe affected fields, not exact public correction timestamps.
Treat the conclusion “target field unaffected” as a documented scope assessment,
not proof that the retrieved bytes were already present at08:30. The2022PDF
note is stronger because it explicitly confirms its text's original correctness.
An extraction must inspect notes and notices, not accept an archive filename as
a timestamp certificate. A target-affecting correction must never be backdated
to the original embargo merely because the page retains that embargo line.
Without original-value proof or a separately dated usable correction event,
mark that release unusable/unknown. Do not silently choose an older good release
while hiding that a newer but uncertified release occurred. Decide correction
classification and any quarantine policy BEFORE model scores.

## Publication-aware source contract for a future candidate

Source record should bind reference_month, actual_release_at, USDL identifier,
headline_identity, original/reissued status, correction scope, sourceURL, bytesSHA,
retrieved_at, extraction location and evidence text. Distinguish original embargo,
reissue/correction time and retrieval time. Source bytes/derived fields must be
frozen with independent narrative/table verification before building features.
Release window2016–2024 means RELEASE dates: December2024 data released in
January2025 cannot enter a2024midnight. The archive's year headings are reference
years, so filtering them alone would be wrong. No reconstruction of unavailable
first prints from today's SA or revised current-level database.

At each query00NY choose the latest actual release event with public
release_at<=cutoff, then apply predeclared usable/correction status. The CPI
released at08:30 later that SAME date is future and must be inaccessible,
even if its reference month is earlier. For example, at00on10February2022 the
10February08:30publication is excluded; only the preceding release can qualify.
This example uses timestamps only, not the forthcoming numeric headline.
No consensus data, surprise, first difference, trend/threshold, core-CPI or
inflation-component variants are included. The official embargo is stronger
publication-time evidence than a currentCSV observation date, but it is not a
personal receipt log or a complete forensic archive of all website revisions.

One bounded hypothesis is “the last published headline inflation regime adds
context beyond prices/volatility and scheduled-release dates.” Three possible
columns: available, actual_release_age_days, published_headline_yoy_pct. The
numeric value stays signed percentage points, with no log/threshold or revised
reconstruction. Compare exact022baseline, blank, quality (true availability/age,
known value0 with identical None), and actual published level. Main values-minus-
quality on ALL1551 and both fixed caps; original forest/Scott unchanged.
Calendar026/BEA052 negatives do not test this numerical information; they also
do not support an expectation of gain. Monthly inflation is slow moving and
confounded with broad market regimes: effective independent macro observations
are far fewer than1551days, so apparent year-specific gains could be selection.
No one should treat a regime association as an identified policy effect.

Source selection/correction rules and hashes need a source freeze, then feature
lineage/hash freeze before any prospective experiment. No108record harvesting,
builder/model code, fit, score or production use is authorized by this review.
Current finding: accessible primary artifacts and public-domain data make the
source materially stronger for this research than the current VVIXCSV, while
exceptional corrections remain a real implementation barrier requiring audit.
