# E-commerce Sales, Profitability & Customer Intelligence

**Tirth Patel** · Microsoft Excel • Python • Power Query M

[Excel dashboard](dashboard/Commerce.xlsx) · [Business findings](docs/Findings.md) · [Statistical analysis](docs/Statistics.md) · [Data preparation and validation](docs/Refresh.md)

**Orders rose 16.2% in Q4 2017, yet revenue fell 29.7% year over year.** Average order value dropped from 528.18 to 319.48 currency units. From November onward, all 2,086 completed orders in the extract contained a single line and a first-seen buyer ID. Checking whether the order feed or customer identifiers changed is the first step before revising prices or retention targets.

![Excel dashboard showing completed sales, profit, order volume and monthly performance](images/Overview.png)

## Performance across 37 months

| Net sales | Reported profit | Margin | Completed orders | Buyers | Repeat buyer share |
|---:|---:|---:|---:|---:|---:|
| 10.86M CU | 1.32M CU | 12.17% | 21,716 | 12,523 | 44.65% |

The analysis covers January 2015 through January 2018. CU denotes source currency units. The dataset does not specify the currency, detailed costs or merchandise returns.

## Decisions the analysis informs

| Decision | Evidence | Recommended action |
|---|---|---|
| Where should merchandising focus? | Eight of 118 products generated 84.61% of sales. SKU 957 earned an 11.18% margin on 1.22M CU. | Review availability and supplier terms for the largest products. |
| Which orders deserve a cost review? | 4,562 completed orders lost money. Large baskets above the IQR threshold earned 6.09% margin versus 12.28% for the rest. | Trace high-value orders to item costs and discount approvals. |
| Who should receive a win-back offer? | The inactive repeat-buyer count falls from 4,740 to 4,036 when the cutoff moves from 180 to 240 days. | Validate customer IDs and test outreach against a holdout. |
| Can a deeper discount pay for itself? | In the simulator, moving from 10% to 15% discount requires 33.4% more units to preserve profit. | Test demand against that threshold before rollout. This is a modeled scenario. |

## Explore the Excel file

Download **[Commerce.xlsx](dashboard/Commerce.xlsx)** and open it in desktop Excel. The file contains five dashboard views, a native PivotTable and a pricing simulator. No macros or external connections are required.

1. On **Overview**, select `Y2017`, `M09`, `Europe` and `Corporate`. The dashboard returns 162 orders and 103,155.94 CU in net sales.
2. On **Merchandise**, enter `957` in D32 to inspect the high-volume product highlighted above.
3. On **Simulator**, select `Custom` in C5. D24 shows the 1,334 units needed to retain the base profit.

<details>
<summary>View product, customer, statistical and pricing dashboards</summary>

![Product concentration, loss-making products and discount bands](images/Merchandise.png)

![Customer segments and destination markets](images/Customers.png)

![Order distribution, product profitability and statistical comparisons](images/Evidence.png)

![Editable pricing and break-even scenarios](images/Simulator.png)

</details>

## Method and checks

- **Data preparation.** Reconciled 180,519 order lines across nine statuses. Grouping 59,491 completed lines into baskets preserved legitimate repeat product purchases. Margin uses total profit divided by total net sales.
- **Customer analysis.** Combined recency, frequency and monetary value (RFM) with cohort retention. The first observed purchase sets each buyer's cohort.
- **Statistical analysis.** Two Welch tests and a chi-square test used one first purchase per eligible buyer. None showed a statistically significant difference after Holm adjustment. The [statistical report](docs/Statistics.md) gives effect sizes, intervals and limitations.
- **Validation.** All 279 automated checks passed. The market PivotTable refreshed in Excel, and all 18 workbook controls reconciled after recalculation.

The [Python scripts and Power Query source](scripts) support independent review. The Excel file contains a fixed historical snapshot with interactive formulas. The four M queries are supplied separately for optional import. See [reproduction instructions](docs/Refresh.md).

## Data source

Constante, Silva and Pereira (2019), [DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS, version 5](https://doi.org/10.17632/8gx2fvg2k6.5), Mendeley Data, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Adaptations include filtering, rounding, aggregation and visualization. The publisher describes supply-chain transactions across markets. Online-only channel coverage is unconfirmed.
