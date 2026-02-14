# Methodology

## Cohort Analysis
**Cohort Analysis** is a behavioral analytics tool that breaks the data in a data set into related groups before analysis. These groups, or cohorts, usually share common characteristics or experiences within a defined time-span.

- **Cohort Definition**: Customers are grouped by their **Acquisition Month** (the month of their first purchase).
- **Metric**: **Retention Rate**, defined as the percentage of customers from the original cohort who made a purchase in subsequent months.

## RFM Segmentation
**RFM (Recency, Frequency, Monetary)** analysis is a marketing technique used to quantitatively rank and group customers based on the recency, frequency and monetary total of their recent transactions.

### Metrics
1.  **Recency (R)**: How many days have passed since the customer's last purchase? (Lower is better)
2.  **Frequency (F)**: How many times has the customer purchased? (Higher is better)
3.  **Monetary (M)**: How much has the customer spent in total? (Higher is better)

### Scoring
- We assign a score from 1 to 4 for each metric using **Quartiles**.
- **Best Score**: 444 (Recent purchase, High frequency, High spend).
- **Worst Score**: 111 (Long time since purchase, Low frequency, Low spend).

### Segments
Based on the total RFM score (R+F+M), we classify customers into:
- **Gold**: Score 9-12 (Loyal, high-value)
- **Silver**: Score 5-8 (Promising, potential to upsell)
- **Bronze**: Score 3-4 (At risk, low value)
