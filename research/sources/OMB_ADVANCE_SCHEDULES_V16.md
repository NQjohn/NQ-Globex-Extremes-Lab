# Candidate advance OMB calendars - v16

Retrieved 25 November2026. Author: Office of Management and Budget (US federal
government). Purpose: complete the missing2019/2021/2022 advance CPI/PPI/NFP
dates in a future causal-calendar experiment. No economic release values,
surprises, revisions or current NQ prices were retrieved.

- [2019 advance schedule](https://trumpwhitehouse.archives.gov/wp-content/uploads/2018/09/pfei_schedule_releasedates_2019.pdf), labor page3.
- [2021 advance schedule](https://trumpwhitehouse.archives.gov/wp-content/uploads/2020/09/pfei_schedule_release_dates_2021.pdf), labor page3.
- [2022 advance schedule](https://bidenwhitehouse.archives.gov/wp-content/uploads/2021/09/pfei_schedule_release_dates_2022.pdf), labor page4.
- [Archived OMB index](https://trumpwhitehouse.archives.gov/omb/information-regulatory-affairs/statistical-programs-standards/) links the2019/2021 editions.

Exact original PDF hashes and metadata: data/manifests/public_omb_v16.json.
Downloaded documents remain local under data/raw/public_omb_v16. No licensed
market data or proprietary script is involved. Government factual calendar
dates are transcribed into configs/macro_omb_additions_v16.json; PDFs are not
redistributed in Git. No commercial data provider license is implied.

All relevant labor pages were rendered with PyMuPDF1.7x and visually inspected,
including month alignment, headings, footnotes and the three indicator rows.
The2019 PDF uses nonbreaking spaces; initial automatic page-location matching
did not list its labor page. Manual page3 review recovered the table; whitespace
normalization in the downloader now handles it. Source bytes remain unchanged.

Metadata reports modifications in September2018/2020/2021 respectively, and
historical URL paths point to the same months. This supports identification of
an advance edition, but **does not independently certify its public timestamp**.
Before using these calendars as causal features, verify a dated public notice or
contemporaneous archived capture. The candidate config has no invented known-at
timestamp, remains disabled and has not been used in any forecast or score.

Hypothesis for a future frozen experiment: known advance release dates can help
condition the joint range distribution. Presence of a calendar is no evidence
of improved forecast performance. A year previously unknown must not be silently
treated as a no-event year. Retain original advance dates when realized schedules
differ, unless a dated change notice was available at that session's publication.

## Dated primary evidence recovered before026 scores

Census advance reports dated [25October2018](https://www.census.gov/manufacturing/m3/historical_data/pressreleases/adv/2018/sep18adv.pdf), [27October2020](https://www.census.gov/manufacturing/m3/historical_data/pressreleases/adv/2020/sep20adv.pdf), and [27October2021](https://www.census.gov/manufacturing/m3/historical_data/pressreleases/adv/2021/sep21adv.pdf) reference the following-year OMB schedules on page4; their release headers are on page1. The2019/2021 citations name the literal OMB URL; the2022 citation names the OMB2022 schedule hyperlink. This supports edition availability before1January. The exact historical byte content remains uncertified, so this residual vintage limit is retained.

A direct Census download returnedHTTP403. No bypass was attempted; the primary release header and calendar citation were read through the web PDF service. The attempted downloader script is retained for reproduction where public server access works. Evidence fields and URLs are in data/manifests/omb_publication_evidence_v16.json. The immutable candidate config remains disabled; new configs/macro_schedules_v16.json merges the supported editions with conservative1January availability for experiment026, leaving all old features/results unchanged.
