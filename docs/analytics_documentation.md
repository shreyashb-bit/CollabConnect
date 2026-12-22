## Data availability

- Creator analytics (Pulse, Influencer Analytics, Admin Overview, Head-to-head, AI Studio, Ask AI)
  use `influencers_clean.csv` (975 creators, Instagram dataset).
- The MySQL table `influencers` holds 974 rows: one row (`madelyncline`) was skipped by
  `LOAD DATA ... IGNORE` because of a duplicate/constraint. The dashboard reads the CSV, so it shows 975.
- Campaign Analytics and Financial Analytics read marketplace data (brands, campaigns,
  collaborations, payments) exported from the `collabconnect` database by
  `analytics/export_data.py`. Until real records exist, these tabs show "waiting for data".
  No dummy numbers are shown.
- Only completed payments count as revenue; pending, failed and refunded payments are excluded.
- Campaign budget uses `budget_max` (the schema stores a range, `budget_min` to `budget_max`).
- Matching score = 100 x (w_reach x reach percentile + w_ER x ER percentile + w_volume x
  engagement-volume percentile); weights: Awareness 0.60/0.15/0.25, Engagement 0.10/0.60/0.30,
  Sales 0.30/0.40/0.30. Niche, tier and low-ER are filters; budget is not part of the score.