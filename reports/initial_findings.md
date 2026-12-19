# Initial audit: how to read the results

The supplied file contains 64,000 rows and 12 columns, with no missing values. There are 21,306 control assignments, 21,307 men's email assignments, and 21,387 women's email assignments. All 6,562 exact matching rows were retained: the CSV has no customer ID, and matching measured values do not prove duplicate customers.

| Assigned group | Customers | Conversions | Conversion rate | Observed spend per assigned customer |
| --- | ---: | ---: | ---: | ---: |
| No email | 21,306 | 122 | 0.573% | $0.653 |
| Men's email | 21,307 | 267 | 1.253% | $1.423 |
| Women's email | 21,387 | 189 | 0.884% | $1.077 |

The unadjusted men's-email minus control conversion-rate difference is approximately **+0.681 percentage points**; women's-email minus control is **+0.311 percentage points**. In this randomized experiment these are initial group-level estimates of assignment effects. They are not individual uplift predictions, statistical significance claims, or measured profit. Confidence intervals and covariate balance are next.

**Learning check:** A customer can be very likely to purchase with an email and also very likely to purchase without one. The difference between those probabilities, rather than the treated probability alone, is what matters for an incremental targeting decision. Can you explain why a row with `conversion = 1` does not tell us whether the email caused that purchase?
