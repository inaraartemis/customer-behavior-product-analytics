-- 1. Sales Overview
-- Calculate total revenue and number of transactions
SELECT
    COUNT(DISTINCT InvoiceNo) AS TotalTransactions,
    SUM(Quantity * UnitPrice) AS TotalRevenue,
    COUNT(DISTINCT CustomerID) AS TotalCustomers
FROM Transactions
WHERE InvoiceNo NOT LIKE 'C%';

-- 2. Cohort Analysis (Retention)
-- Assign acquisition month to each customer
WITH Cohort AS (
    SELECT
        CustomerID,
        MIN(TRUNC(InvoiceDate, 'MM')) as AcquisitionMonth
    FROM Transactions
    GROUP BY 1
),
-- Calculate months since acquisition for each transaction
Activity AS (
    SELECT
        t.CustomerID,
        TRUNC(t.InvoiceDate, 'MM') as ActivityMonth,
        c.AcquisitionMonth,
        MONTHS_BETWEEN(TRUNC(t.InvoiceDate, 'MM'), c.AcquisitionMonth) as CohortIndex
    FROM Transactions t
    JOIN Cohort c ON t.CustomerID = c.CustomerID
)
-- Count unique customers per cohort and index
SELECT
    AcquisitionMonth,
    CohortIndex,
    COUNT(DISTINCT CustomerID) as ActiveCustomers
FROM Activity
GROUP BY 1, 2
ORDER BY 1, 2;

-- 3. RFM Segmentation
-- Calculate Recency, Frequency, Monetary for each customer
WITH RFM_Base AS (
    SELECT
        CustomerID,
        MAX(InvoiceDate) as LastPurchaseDate,
        COUNT(DISTINCT InvoiceNo) as Frequency,
        SUM(Quantity * UnitPrice) as Monetary
    FROM Transactions
    WHERE InvoiceNo NOT LIKE 'C%'
    GROUP BY 1
),
-- Assign Quartiles (approximate logic, exact ntiles depend on SQL dialect)
RFM_Score AS (
    SELECT
        *,
        NTILE(4) OVER (ORDER BY LastPurchaseDate ASC) as R_Score, -- Recent dates are larger, so ASC gives lower score to older dates? careful with date sort
        NTILE(4) OVER (ORDER BY Frequency ASC) as F_Score,
        NTILE(4) OVER (ORDER BY Monetary ASC) as M_Score
    FROM RFM_Base
)
SELECT * FROM RFM_Score;

-- 4. Product Performance & Returns
-- Identify high-return products
SELECT
    StockCode,
    Description,
    SUM(CASE WHEN Quantity > 0 THEN Quantity ELSE 0 END) as UnitsSold,
    SUM(CASE WHEN Quantity < 0 THEN ABS(Quantity) ELSE 0 END) as UnitsReturned,
    (SUM(CASE WHEN Quantity < 0 THEN ABS(Quantity) ELSE 0 END) * 1.0 / 
     NULLIF(SUM(CASE WHEN Quantity > 0 THEN Quantity ELSE 0 END), 0)) as ReturnRate
FROM Transactions
GROUP BY 1, 2
HAVING SUM(Quantity) > 50 -- Filter for significant volume
ORDER BY ReturnRate DESC;
