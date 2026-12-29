# Statistical methods and results

## Unit of analysis and scope

For basket size, one order contributes one row. Products in a basket share a customer and decisions. Ten baskets from one customer also share habits. Descriptive totals legitimately include them all. For the three comparisons, use the first observed COMPLETE order per customer, ordered by timestamp then ID. This trades some information for less dependence and changes the question to first purchases. It cannot remove shared households, shared market shocks or prior unobserved shopping.

The file is a fixed administrative extract. Its observed totals have no sampling error relative to these rows. The tests below are exploratory models of how results could vary across comparable first buyers under a stable process. The dataset gives no probability sample or guarantee of stability. Interpret intervals conditionally. Avoid population claims, predictions of future profit and causal language.

## Basket distribution

![Order-value box plot](../images/Order_value.svg)

Orders C6:C21721 holds revenue. Statistics C6:C24 calculates the following measures. The supporting box plot uses actual observations. Its horizontal axis is CU. Vertical offsets separate dots visually.

| Measure | Result | Meaning |
|---|---:|---|
| Mean, median, mode | 500.06, 452.04, 129.99 | Revenue per order, middle basket, most common exact two-decimal basket |
| Minimum, maximum, range | 8.47, 2,768.41, 2,759.94 | Extent of recorded basket values |
| Sample variance and SD | 103,694.68 CU² and 322.02 CU | Spread using n − 1. SD returns to the original unit. Use VAR.P for a purely finite-population description. |
| Coefficient of variation | 64.40% | SD divided by mean. It is unstable near a zero mean. |
| Q1, Q3, IQR | 241.46, 713.6975, 472.2375 | Middle half of baskets. Inclusive linear interpolation uses fractional index (n − 1)p in zero-based order. |
| P90, P95, P99 | 950.82, 1,087.87, 1,349.76 | About 5% exceed the middle threshold. Rounding and ties affect exact counts. |
| Skewness and excess kurtosis | 0.6650, 0.2013 | Right tail and mildly higher fourth moment than a Gaussian reference. Neither is a normality test. |

Read the histogram from Statistics E6:H17. Bins include their lower endpoint and exclude the next one. The last bin is open-ended. Bins count **orders**, whereas the scatter on Evidence plots one point per SKU.

IQR fences are Q1 − 1.5 × IQR = −466.89625 and Q3 + 1.5 × IQR = 1,422.05375. Whiskers are the nearest observed inliers, 8.47 and 1,420.91. All 118 flags are high. A z-score is (value − 500.0586) / 322.0166. The maximum has z ≈ 7.04. Only 63 orders exceed three SDs in absolute value. A long right tail increases both the mean and SD, so use z as a sensitivity check.

| Scope | Orders | Revenue | Profit | AOV | Margin |
|---|---:|---:|---:|---:|---:|
| All | 21,716 | 10,859,271.62 | 1,321,735.75 | 500.06 | 12.17% |
| Inside fences | 21,598 | 10,676,195.44 | 1,310,586.00 | 494.31 | 12.28% |
| Outside | 118 | 183,076.18 | 11,149.75 | 1,551.49 | 6.09% |

Both groups have positive total profit. Keeping the extremes reduces the weighted margin by about 0.10 percentage points versus the unrounded inlier estimate. Rounding displayed percentages before subtracting can yield 0.11. There is no direct evidence that large baskets are erroneous.

## Relationships

Pearson r is covariance divided by the two SDs. Spearman applies Pearson to ranks, assigning average ranks to ties. Both range from −1 to 1. Near zero can hide a threshold or subgroup effect. See Statistics C28:G32 and C37:G41.

| Order measures | Pearson | Spearman | What to examine |
|---|---:|---:|---|
| Revenue and profit | 0.2057 | 0.4303 | Ranking is more consistent than unit-for-unit movement. Large losses may influence the linear relationship. |
| Units and profit | 0.1304 | 0.2882 | Quantity is incomplete without unit economics and assortment. |
| Effective discount and margin | −0.0201 | −0.0184 | Very weak aggregate association. Compare like products and promotion eligibility. |
| Effective discount and profit | −0.0234 | −0.0387 | Price, order size, market and year differ across offers. |
| Revenue and units | 0.6761 | 0.7274 | Units enter revenue mechanically. Avoid marketing a mathematical identity as a discovery. |

Margin includes profit in its numerator. Their correlation is partly mechanical. For rank replication read the CSV with `float_precision="round_trip"`. Some almost equal rates merge into artificial ties under default parsing. The precision change altered correlations by less than 0.000004.

## Three related business questions

All alternatives are two-sided. Set family alpha to 0.05. First-order comparisons stop before 1 October 2017 because customer identity and assortment change sharply that quarter. The cutoff and discount split are exploratory choices made while reviewing this dataset. The first two tests cover 9,765 first buyers before any segment exclusion. The third needs enough time to observe a second completed order within 180 days before the cutoff. The last eligible first order is on 3 April 2017.

| Test | Group 1 vs group 2 | Difference | Test statistic and df | Raw p | Unadjusted 95% interval | Effect |
|---|---|---:|---|---:|---|---|
| First-order margin | ≥12% effective discount, 3,541 vs lower, 6,224 | −0.664 pp | t = −0.8674, df = 7,079.06 | 0.3858 | −2.164 to +0.837 pp | g = −0.0185 |
| First-order spend | Corporate, 2,945 vs Consumer, 5,057 | +0.117 CU | t = 0.0166, df = 6,211.44 | 0.9867 | −13.71 to +13.94 CU | g = 0.00038 |
| Repeat within 180 days | Late, 5,108 vs other, 3,828 | −0.084 pp | χ² = 0.00848, df = 1 | 0.9266 | −1.875 to +1.707 pp | V = 0.00097 |

pp means percentage points. The three Holm-adjusted p-values are all 1.000. Sort p-values smallest to largest. Compare with 0.05/3, 0.05/2 and 0.05 sequentially, stopping at the first failure. For adjusted p, multiply by 3, 2 and 1, take the running maximum and cap at one. Even the first raw p multiplied by three exceeds one. Each interval above is for one contrast, without family adjustment.

### H1. Does first-basket margin differ at a 12% effective discount?

H0 says the two mean buyer-level first-order margins are equal. H1 says they differ. Divide total order discount by gross, then compare the mean of order margins. The 12% threshold separates heavier offers and leaves thousands on both sides. It is a study rule, not an optimal pricing threshold. Unlike overall margin, this question gives each first buyer equal weight.

Welch’s t handles unequal variances and sample sizes. It assumes independent observations, meaningful means and sufficiently stable sample-mean approximations. Large groups help, though shared promotions and heavy losses still matter. The group means were 11.2237% and 11.8876%. SDs were 0.369636 and 0.352823 in fractional units.

1. Set a = 0.369636² / 3,541 and b = 0.352823² / 6,224. Standard error = √(a + b) ≈ 0.00765.
2. Gap = 0.112237 − 0.118876 = −0.006639. Divide by SE to get approximately −0.8674.
3. Welch degrees of freedom = (a + b)² / [a²/(n1 − 1) + b²/(n2 − 1)]. Use both tails of the Student distribution. In Excel try `=T.DIST.2T(ABS(H6),I6)` on Inference. Excel may truncate fractional df.
4. The estimate plus or minus a critical t times SE gives the interval. Hedges g divides the gap by pooled within-group SD, with small-sample correction 1 − 3/[4(n1 + n2) − 9]. The test itself uses separate variances.

There is insufficient evidence for a difference. A modest margin decline remains compatible with the interval. Run a controlled contribution test before imposing a discount cap. The deep-discount **line** results answer a different question.

### H2. Do Corporate and Consumer first baskets differ in value?

H0 says equal first-order mean spend. H1 permits any difference. This pairwise comparison excludes 1,763 Home Office buyers. For an omnibus comparison across all three, Welch ANOVA is a reasonable extension. The two-group calculation uses the same assumptions and Welch equations as H1.

The means are 531.949 and 531.832 CU, with SDs 303.024 and 306.409 CU. The gap of 0.117 CU divided by about 7.05 CU gives t ≈ 0.0166. The estimated difference is tiny. The interval still allows differences of nearly 14 CU. Do not allocate a different first-order budget on segment alone. Segment labels do not measure customer potential, and this comparison does not address later purchases.

### H3. Is late delivery associated with repeat purchasing within 180 days?

H0 says lateness and repeat are independent among eligible first orders. H1 says they are associated. Use Pearson’s chi-square without continuity correction. The unit is one eligible buyer. Groups are mutually exclusive and all expected counts exceed 920. The source flag is a delivery classification, not an independent delivery audit.

| First delivery | Returned | Did not return | Total |
|---|---:|---:|---:|
| Late | 1,226 | 3,882 | 5,108 |
| Early or on time | 922 | 2,906 | 3,828 |

The expected late-and-repeat cell is 5,108 × 2,148 / 8,936 ≈ 1,227.84. Sum (observed − expected)² / expected over four cells. The result is 0.00848. For a 2×2 table V = √(χ²/n). The risk difference interval uses the unpooled large-sample SE √[p1(1−p1)/n1 + p2(1−p2)/n2]. Repeat is another purchase, never a merchandise return.

The data do not show a clear association. Shipping can still matter for complaints or loyalty. Location, service level, availability, time to second purchase and identity quality may confound this result.

### What p and confidence mean

A p-value is the probability, under the null and model assumptions, of a statistic at least as extreme as the observed one. It is not the probability that H0 is true. A 95% procedure would cover the fixed target in about 95% of repeated comparable samples under its assumptions. Failure to reject does not establish equivalence. Formal equivalence needs a justified materiality bound chosen in advance. For very skewed samples, compare a buyer bootstrap for the mean or choose a robust estimand. A rank test concerns distributions and generally answers a different question.

## Exploratory regression

The linear probability model in Inference B21:F27 uses the same 8,936 mature first buyers. Outcome is 1 for a subsequent completed order within 180 days. Predictors are recorded on the first basket or at delivery. Future frequency, recency, lifetime spend, customer identity and subsequent transactions are excluded from predictors. This is a retrospective association model as of fulfillment. The repeat window starts at order placement, so some second purchases might precede delivery.

| Term | Coefficient | Interpretation holding other terms fixed |
|---|---:|---|
| Intercept | 0.252656 | Reference consumer on 1 Jan 2015 at zero spend and discount, with a non-late delivery. Zero spend is extrapolation. |
| Late | −0.000628 | About −0.063 pp for late delivery, approximate 95% interval −1.86 to +1.73 pp |
| Hundreds | 0.000654 | +0.065 pp per additional 100 CU of first-order sales |
| TenPts | −0.009394 | −0.939 pp per ten percentage points of effective discount |
| Corp | −0.005458 | −0.546 pp relative to Consumer |
| Home | −0.011654 | −1.165 pp relative to Consumer |
| Trend | −0.002298 | −0.230 pp per elapsed year since 1 Jan 2015 |

Least squares minimizes summed squared residuals. A buyer who returns at fitted probability 0.24 has residual 0.76. A non-returner has −0.24. Binary outcomes have varying error variance. HC3 scales each residual by 1/(1−leverage) before forming the robust covariance matrix. It does not repair omitted variables or dependence. Maximum leverage is 0.00220. Fitted values span 0.214 to 0.258 and RMSE is 0.4273 in sample.

R² = 1 − residual sum of squares / total sum of squares = 0.000276. The model explains about 0.028% of outcome variation. Adjusted R² = 1 − (1 − R²)(n − 1)/(n − 7) = −0.000396 after accounting for six slopes. This offers little beyond an overall repeat rate. Do not deploy it as a propensity score. A logistic model with a temporal holdout, stronger pre-decision features, calibration checks and stable identities would be next if prediction were the objective. The regression intervals are exploratory, outside the three primary tests.

## Could the delivery flag arrive too late?

Yes. In the 8,936-buyer study, **47** buyers placed another completed order by the first shipment timestamp. That makes the main late-flag model unsuitable for prediction at checkout. Two sensitivity checks in the locally generated `timing_sensitivity.csv` address different decisions.

| Information available | Follow-up clock | Result |
|---|---|---|
| At checkout, exclude Late | 180 days after first order, 8,936 buyers | R² 0.000275 and adjusted R² −0.000285. The order variables alone have little explanatory power. |
| At shipping, include Late as a recorded shipping classification | Look for any later order strictly after Ship and through Ship + 180 days. Require the entire interval before 1 October 2017. 8,909 buyers qualify. | Late group 1,220 / 5,089 (23.97%), other group 921 / 3,820 (24.11%). Adjusted late coefficient −0.128 percentage points, approximate 95% interval −1.923 to +1.667 points. |

The second clock includes buyers who also purchased before shipping, but counts only their qualifying post-shipment purchases. Ship is not confirmed delivery to the customer. The late flag's precise availability is unknown. A real operational model must establish when each field first becomes observable. These checks probe timing and do not establish equivalence or a causal shipping effect. They are exploratory robustness checks outside the three primary contrasts.

The [sensitivity script](../scripts/sensitivity.py) also reproduces all seven original coefficients, HC3 standard errors and interval bounds using a different numerical approach based on QR decomposition.

