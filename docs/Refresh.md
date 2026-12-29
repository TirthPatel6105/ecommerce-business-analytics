# Data preparation, refresh and validation

[Excel workbook](../dashboard/Commerce.xlsx) · [Decision memo](Findings.md) · [Statistical results](Statistics.md)

## Reviewing the dashboard

Open Commerce.xlsx in desktop Excel. The workbook contains a historical snapshot. Changing the gold controls recalculates the corresponding formulas. The four filters on Overview apply to that sheet and its monthly chart data. The PivotTable on Pivot has independent filters.

To refresh the market view, select Pivot B7 and choose **PivotTable Analyze → Refresh**. The source is `Mix!B5:N188`. Rows group by Market. Values sum Revenue, Profit and Orders. Clear filters and confirm 10,859,271.62 CU in net sales, 1,321,735.75 CU in reported profit and 21,716 baskets. Audit F6:F23 should show **OK** throughout.

## Source and reporting rules

Download the original files from [DataCo, Mendeley Data v5](https://data.mendeley.com/datasets/8gx2fvg2k6/5) into `data/raw/` for local analysis. Use the original CSV bytes, since opening and resaving the source in Excel can alter formatting and the input checksum.

- `DataCoSupplyChainDataset.csv` contains the transactions.
- `DescriptionDataCoSupplyChain.csv` documents the publisher's fields.

| Step | Rule | Result |
|---|---|---|
| Profile | Validate line identifiers, timestamps, quantities and required fields. Exclude contact fields. | 180,519 rows, 53 original columns, zero duplicate line IDs |
| Select status | Reconcile nine statuses before limiting the primary analysis to COMPLETE. CLOSED is reported separately because its recognition rules are unclear. | 59,491 completed lines |
| Calculate revenue | Use Order Item Total after discount. Sum reported line profit once. Round at line level. | Gross less discount differs from the supplied completed net total by 15.05 CU across the extract. |
| Aggregate orders | Group by Order Id. Keep repeat products with distinct line IDs. | 21,716 baskets, including 15,095 with multiple lines |
| Aggregate customers | Count orders per Customer Id. Calculate recency as of 1 February 2018. | 12,523 buyers, 5,592 with two or more orders |
| Review extremes | Keep the 118 orders above the upper IQR fence and report sensitivity separately. | Weighted margin of 12.17% overall and 12.28% inside the fences |

Monthly comparisons cover 37 months. Full-year growth ends in 2017. The extract contains only January for 2018. The [decision memo](Findings.md) explains the apparent change in coverage in late 2017.

## Reproducing the analysis

The scripts were run with Python 3.12, pandas 2.3.3, NumPy 2.3.5 and SciPy 1.16.3. From the project root, with those packages available, run the following commands in sequence.

```powershell
python -B scripts/prepare.py
python -B scripts/sensitivity.py
python -B scripts/verify.py
```

| Script | Result |
|---|---|
| [prepare.py](../scripts/prepare.py) | Profiles the two CSVs, validates keys, creates line, order and buyer tables, and computes segment, cohort, product and statistical outputs. |
| [sensitivity.py](../scripts/sensitivity.py) | Refits the repeat-purchase model using QR decomposition. Compares checkout and post-shipment observation windows. |
| [verify.py](../scripts/verify.py) | Reconstructs totals from the original lines in integer cents. Compares saved Excel values, statistical results, pivot totals and chart ranges with expected values. |

The scripts regenerate the analytical data and verify the distributed workbook. They do not overwrite the Excel file. The full check log is generated locally at `qa/checks.csv`. The reference run returned **279 checks and zero exceptions**. Use the distributed file with the original filters for this test, since saved selections can change cached results.

## Optional Power Query import

The four M queries are separate source files. They are not embedded in Commerce.xlsx, and their end-to-end refresh has yet to be verified in Excel. To reproduce the transformations in a separate Excel copy, select **Data → Get Data → From Other Sources → Blank Query → Advanced Editor**. Paste the full query, use its exact name below and load each result to a new worksheet. Set `FilePath` in the first query to the full path of the local transaction CSV.

| Query in dependency order | Output | Expected rows |
|---|---|---:|
| [CompletedLines](../scripts/CompletedLines.pq) | Typed and validated completed lines with discount bands and loss flags | 59,491 |
| [OrderAudit](../scripts/OrderAudit.pq) | One row per basket with recomputed margin and effective discount | 21,716 |
| [MonthlyMix](../scripts/MonthlyMix.pq) | Additive totals by month, market and customer segment | 183 |
| [BuyerRFM](../scripts/BuyerRFM.pq) | Buyer recency, frequency, monetary value and segment | 12,523 |

Check that MonthlyMix Revenue sums to 10,859,271.62 CU and Firsts sums to 12,523. Confirm that BuyerRFM contains 4,740 buyers labeled At risk. A new reporting period requires a review of status transitions, customer identity, cohort maturity, summary ranges and statistical cutoffs before publishing updated results.
