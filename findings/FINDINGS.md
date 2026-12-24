# Olist Project Findings

## Executive headline
- **99,441 total orders** generated **R$13,591,644** in product revenue.
- **Repeat-purchase rate:** 3.1%.
- **Late delivery rate:** 6.8% among delivered orders.
- **Average review score:** 4.16/5.
- Delivery delay and review score correlation: Pearson **-0.267** and Spearman **-0.176**.

## Top category opportunities

| product_category_name_english   |    revenue |   freight |   units |   average_review_score |
|:--------------------------------|-----------:|----------:|--------:|-----------------------:|
| health_beauty                   | 1258681.34 | 182566.73 |    9670 |                   4.14 |
| watches_gifts                   | 1205005.68 | 100535.93 |    5991 |                   4.02 |
| bed_bath_table                  | 1036988.68 | 204693.04 |   11115 |                   3.90 |
| sports_leisure                  |  988048.97 | 168607.51 |    8641 |                   4.11 |
| computers_accessories           |  911954.32 | 147318.08 |    7827 |                   3.93 |
| furniture_decor                 |  729762.49 | 172749.30 |    8334 |                   3.91 |
| cool_stuff                      |  635290.85 |  84039.10 |    3796 |                   4.15 |
| housewares                      |  632248.66 | 146149.11 |    6964 |                   4.05 |
| auto                            |  592720.11 |  92664.21 |    4235 |                   4.06 |
| garden_tools                    |  485256.46 |  98962.75 |    4347 |                   4.05 |

## RFM segments

| segment             |   customers |
|:--------------------|------------:|
| At Risk             |       22975 |
| Loyal Customers     |       19306 |
| Hibernating         |       15463 |
| Potential Loyalists |       15389 |
| Champions           |       15376 |
| Needs Attention     |        7587 |

## Repeat purchase and retention

- RFM analysis uses snapshot date **2018-10-18**, and scores customers on recency, frequency, and monetary value.
- Cohort month and month-index outputs are included in `cohort_retention.csv`.
- Best month-1 retention among cohorts with at least 50 customers: **2018-07 (0.7%; cohort size 6,071)**

## State-level logistics

| customer_state   |   orders |    revenue |   late_rate |   average_review_score |
|:-----------------|---------:|-----------:|------------:|-----------------------:|
| AL               |      413 |   80314.81 |        0.21 |                   3.76 |
| MA               |      747 |  119648.22 |        0.17 |                   3.76 |
| SE               |      350 |   58920.85 |        0.15 |                   3.81 |
| PI               |      495 |   86914.08 |        0.13 |                   3.92 |
| CE               |     1336 |  227254.71 |        0.13 |                   3.85 |
| BA               |     3380 |  511349.99 |        0.12 |                   3.86 |
| RJ               |    12852 | 1824092.67 |        0.12 |                   3.88 |
| PA               |      975 |  178947.81 |        0.11 |                   3.85 |
| RR               |       46 |    7829.43 |        0.11 |                   3.61 |
| ES               |     2033 |  275037.31 |        0.11 |                   4.04 |

## Methodology
- Revenue = sum of item `price`; freight is reported separately.
- AOV = product revenue divided by distinct orders.
- Repeat customer = a unique customer with more than one order.
- Late delivery = delivered customer date minus estimated delivery date, in days.
- Cohort retention = distinct customers active in a month divided by cohort size.
- Correlation uses delivered orders with a review score.

## Caveats
- Olist is a historical marketplace dataset; findings are descriptive, not causal.
- The dataset may contain missing delivery and review fields.
- A negative delay indicates delivery before the estimated date.
