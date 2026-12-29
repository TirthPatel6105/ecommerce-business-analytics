# Why Q4 revenue fell despite higher order volume

**Decision memo for merchandising, operations and CRM**  
DataCo Global · completed orders · January 2015 through January 2018 · amounts in source currency units (CU)

## Executive summary

In Q4 2017, orders rose by 289 year over year while net sales fell by 280,198.53 CU. The average basket shrank from 528.18 to 319.48 CU. In November, multi-line purchases and returning IDs both disappeared from the completed-order extract. Investigate coverage and customer identity first. A promotion or retention campaign based on the apparent drop could target the wrong problem.

Across the full window, 21,716 orders generated 10,859,271.62 CU in after-discount revenue and 1,321,735.75 CU in reported profit. Eight products account for 84.61% of revenue. The most actionable review starts with high-volume products and unprofitable baskets. 

## Decisions in order of priority

| Priority | Proposed owner and action | Potential impact | Effort | Evidence to require before rollout |
|---|---|---|---|---|
| 1 | Data operations reconciles Q4 coverage with the order system | High across all decisions | Low to medium | Order and item counts by channel, stable IDs and catalog changes |
| 2 | Merchandising reviews the eight largest SKUs, beginning with 957 | High revenue exposure | Low | Landed cost, availability, refunds and contribution by SKU |
| 3 | Finance audits loss baskets and discount rules | High downside exposure | Medium | Accounting basis and contribution after shipping and refunds |
| 4 | CRM verifies identities and pilots outreach | Potentially high, uncertain | Medium | Incremental contribution per eligible customer versus a randomized holdout |
| 5 | Regional operations investigates matched market and shipping performance | Uncertain | Medium | Comparable months, categories, routes and service targets |

## Evidence behind the priorities

| Observation | Plausible explanation and business consequence | Next action and limitation |
|---|---|---|
| **1. Scope changes the answer.** COMPLETE is 21,716 of 65,752 orders. Adding CLOSED would include 7,249 more and raise sales to 14,476,738.43 CU. | CLOSED may be an administrative state. Treating it as recognized revenue would raise the baseline by 33.3%. | Obtain the status transition and refund rules. The publisher supplies neither. See Status. |
| **2. The quarter broke trend.** Q4 orders went from 1,785 to 2,074, up 16.2%. Revenue went from 942,799.31 to 662,600.78 CU, down 29.7%. Units fell from 11,850 to 2,243. | Fewer items per basket outweighed order growth. An extraction change could mimic a demand shock. | Match daily SKU and line counts to invoices before changing sales targets. Trend rows 53 and 57. |
| **3. Buyer continuity is doubtful.** September 2017 had 118 first-seen orders out of 591. November through January had 2,086 first-seen orders out of 2,086, all single-line. | A new channel or re-keyed accounts might explain the change. Apparent acquisition can mask lost identity links. | Compare customer key formats and channel feeds. Never call these customers confirmed new acquisitions. Trend rows 38–42. |
| **4. The full year tells a different story.** From 2016 to 2017 sales fell 6.03% and profit rose 6.24%. Margin rose from 11.44% to 12.94%. | More profitable mix or fewer losses can offset weaker sales. Loss orders fell from 1,569 to 1,430. | Split the changes into matched SKU, price and mix effects before crediting management. The portfolio changed. Trend rows 61–62. |
| **5. Eight of 118 products account for 84.61% of net sales.** SKU 1004 alone contributed 2,027,782.14 CU and 248,022.93 CU of profit. | Concentrated demand makes stock availability important. The leading SKU could also have longer time on sale. | Check lead times and days in stock before setting reorder points. Revenue ABC cannot estimate safety stock. Products and Portfolio. |
| **6. High sales can hide a thin margin.** SKU 957 generated 1,215,539.21 CU at 11.18%, about one point below the 12.17% portfolio margin. | Price mix or costs could make a high-volume SKU relatively thin. Its 135,854.84 CU of profit still matters. | Reconcile supplier terms and discount mix before repricing. Costs and substitution are unavailable. |
| **7. Seven SKUs lost money in aggregate at SKU level.** SKU 208 lost 1,597.02 CU on 17,589.90 CU of sales across ten orders. SKU 860 lost 270.68 CU in only two. | A few exceptional deals can dominate a sparse item. Broad delisting could destroy complementary sales. | Inspect individual transactions and related basket profits. Require more exposure before delisting. Portfolio column L. |
| **8. Losses are more widespread at basket level.** 4,562 orders, or 21.01%, lost 855,498.62 CU together. The remaining orders contributed 2,177,234.37 CU. | A profitable SKU can be sold on loss-making orders. Allocation conventions may also create negative rows. | Trace the largest losses to cost and fulfillment records. The loss total is exposure, never a recoverable savings estimate. Orders column D. |
| **9. Large baskets are thinner.** The 118 orders above 1,422.05 CU generated 183,076.18 CU at 6.09% margin versus 12.28% inside the fences. | Larger orders may contain expensive, low-margin merchandise. Excluding them flatters margin. | Retain all orders. Inspect quantity breaks and large-ticket SKUs. This comparison depends on the fence. Statistics rows 20–21. |
| **10. Deep discounts warrant a test.** Zero-discount lines earned 13.26% margin versus 11.36% at 20% or more. The latter still produced 119,838.70 CU of profit. | Different products and customers may receive different offers. The observed gap does not measure lift. | Randomize eligible offers within comparable SKUs, tracking incremental contribution and conversion. No whole band lost money. Discounts rows 27–32. |
| **11. The deepest band varies by segment.** Home Office earned 8.62% across 1,231 lines versus Corporate at 12.46% across 2,015. | Product mix could make one uniform discount cap unsuitable. | Compare overlapping products and periods before changing rules. Multiple lines can belong to a single buyer. Discounts rows 6–23. |
| **12. Regional exposure differs from regional margin.** Europe delivered 3,264,250.94 CU at 12.57%. Africa reached 12.69% on 702,312.02 CU. West Asia reached just 9.88% on 669 orders. | Differences in availability, timing or assortment could explain regional results. Some months contain only one market. | Compare common calendar months and SKUs or report that no fair match exists. Regions columns F–L. |
| **13. Repeat purchase matters.** 5,592 buyers returned at least once, 44.65% of IDs. Purchases after the first contributed 4,927,833.87 CU, 45.38% of net sales. | Returning baskets are a material revenue stream, but early buyers had longer to return. | Compare equal follow-up windows. The January 2015 cohort had 20 of 573 active in February, or 3.49%. Cohorts D6. |
| **14. The inactivity rule is sensitive.** At 180 days, 4,740 repeat buyers were inactive, including 1,965 high spenders. All 4,740 together spent 6,481,548.70 CU historically. At 240 days the group falls to 4,036. | A timing rule can overstate churn when coverage shifts. Historical spend is neither forecast revenue nor money at risk. | Validate identities, permissions and purchase cadence. Compare a small pilot to a holdout using contribution net of contact costs. |
| **15. Product concentration exceeds customer concentration.** The 627 largest buyers contributed 16.17% of sales. The top spender placed ten orders worth 6,082.45 CU yet lost 20.55 CU. | Spend is a weak substitute for economic value in individual cases. | Screen reward eligibility on both spend and profit. The file lacks acquisition and service costs needed for lifetime value. Example B19. |
| **16. Shipping is a service issue with uncertain retention impact.** In mature first orders, repeat rates were 24.00% after a late delivery and 24.09% otherwise. The gap interval spans −1.87 to +1.71 points. | Delays might affect complaints even when measured repeat behavior is similar. | Track complaints and lateness against promised dates. The extract cannot establish the causal impact of faster service. Inference rows 8 and 16–17. |

## A prospective test

After confirming cost data, assign eligible customers once to the current offer or a smaller discount. Keep the assignment stable across orders. Stratify by product family and prior behavior. Predefine a minimum useful increase in net contribution per assigned buyer, calculate sample size using pilot variance and set one decision date. Include buyers who never purchase. Monitor conversion, refunds, stockouts and complaints. Report the interval around incremental contribution and compare it with operating costs. No experiment was performed here.
