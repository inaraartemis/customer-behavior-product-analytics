# Dataset Description

## Source
The dataset used is the **Online Retail** dataset, which contains all the transactions occurring between 01/12/2010 and 09/12/2011 for a UK-based and registered non-store online retail.

## Schema
| Column | Description | Data Type |
| :--- | :--- | :--- |
| **InvoiceNo** | Invoice number. Nominal, a 6-digit integral number uniquely assigned to each transaction. If this code starts with letter 'c', it indicates a cancellation. | String |
| **StockCode** | Product (item) code. Nominal, a 5-digit integral number uniquely assigned to each distinct product. | String |
| **Description** | Product (item) name. Nominal. | String |
| **Quantity** | The quantities of each product (item) per transaction. Numeric. | Integer |
| **InvoiceDate** | Invoice Date and time. Numeric, the day and time when each transaction was generated. | Datetime |
| **UnitPrice** | Unit price. Numeric, Product price per unit in sterling. | Float |
| **CustomerID** | Customer number. Nominal, a 5-digit integral number uniquely assigned to each customer. | Integer |
| **Country** | Country name. Nominal, the name of the country where each customer resides. | String |

## Data Cleaning Steps
1.  **Missing Values**: Rows with missing `CustomerID` were removed as they cannot be used for customer-level analysis.
2.  **Cancellations**: Transactions with `InvoiceNo` starting with 'C' were removed for sales analysis but kept for return rate analysis.
3.  **Data Types**: `InvoiceDate` converted to datetime objects; `CustomerID` converted to integer.
4.  **Feature Engineering**: Created `TotalAmount` (`Quantity` * `UnitPrice`).
