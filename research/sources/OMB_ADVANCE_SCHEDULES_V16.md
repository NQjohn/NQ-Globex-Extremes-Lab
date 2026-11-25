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
