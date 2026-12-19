# Phase 1: data dictionary

Definitions follow the [dataset author's description](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html). Observed categories are from the supplied CSV.

| Column | Role | Meaning |
| --- | --- | --- |
| `recency` | Pre-treatment | Months since last purchase (observed 1–12) |
| `history_segment` | Pre-treatment | Past-year spend band (seven labeled categories) |
| `history` | Pre-treatment | Actual past-year spending in dollars |
| `mens` | Pre-treatment | Purchased men's merchandise in past year (0/1) |
| `womens` | Pre-treatment | Purchased women's merchandise in past year (0/1) |
| `zip_code` | Pre-treatment | Urban / Rural / `Surburban` (the source CSV's spelling) |
| `newbie` | Pre-treatment | New customer in previous twelve months (0/1) |
| `channel` | Pre-treatment | Past purchase channel: Phone, Web, Multichannel |
| `segment` | Treatment assignment | Men's email, women's email, or no email |
| `visit` | Post-treatment outcome | Website visit in next two weeks (0/1) |
| `conversion` | Post-treatment outcome | Purchase in next two weeks (0/1) |
| `spend` | Post-treatment outcome | Dollars spent in next two weeks |

`history_segment` summarizes `history`; retaining both initially is acceptable but assess redundancy when building models. `Surburban` may be relabeled in a fitted display layer but the raw CSV must be preserved.
