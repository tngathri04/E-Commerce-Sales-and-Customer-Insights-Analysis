/* ============================================================
   E-Commerce Sales and Customer Insights Analysis
   SQL Analysis Script
   ============================================================
   This script assumes a table called `sales` created from the
   cleaned dataset (data/ecommerce_sales_cleaned.csv), with the
   following columns:

   Order_ID, Customer_ID, Date, Product, Category,
   Quantity, Price, Region, Revenue

   To recreate the table yourself (e.g. in MySQL/PostgreSQL):
   ============================================================ */

CREATE TABLE IF NOT EXISTS sales (
    Order_ID     INTEGER,
    Customer_ID  VARCHAR(10),
    Date         DATE,
    Product      VARCHAR(50),
    Category     VARCHAR(50),
    Quantity     INTEGER,
    Price        DECIMAL(10,2),
    Region       VARCHAR(20),
    Revenue      DECIMAL(12,2)
);

/* Load data (adjust for your database engine):
   MySQL:      LOAD DATA INFILE 'ecommerce_sales_cleaned.csv' INTO TABLE sales ...
   PostgreSQL: \copy sales FROM 'ecommerce_sales_cleaned.csv' DELIMITER ',' CSV HEADER;
   SQLite:     .import ecommerce_sales_cleaned.csv sales --csv
*/


/* ============================================================
   QUESTION 1: What is the total revenue generated?
   ============================================================ */
SELECT SUM(Revenue) AS Total_Revenue
FROM sales;


/* ============================================================
   QUESTION 2: How many total orders and unique customers?
   ============================================================ */
SELECT
    COUNT(DISTINCT Order_ID)    AS Total_Orders,
    COUNT(DISTINCT Customer_ID) AS Total_Customers,
    ROUND(SUM(Revenue) * 1.0 / COUNT(DISTINCT Order_ID), 2) AS Avg_Order_Value
FROM sales;


/* ============================================================
   QUESTION 3: Which category generates the highest revenue?
   ============================================================ */
SELECT
    Category,
    SUM(Revenue) AS Total_Revenue,
    COUNT(*) AS Orders
FROM sales
GROUP BY Category
ORDER BY Total_Revenue DESC;


/* ============================================================
   QUESTION 4: Which products generate the most revenue?
   (Top 10 products)
   ============================================================ */
SELECT
    Product,
    Category,
    SUM(Revenue) AS Total_Revenue,
    SUM(Quantity) AS Units_Sold
FROM sales
GROUP BY Product, Category
ORDER BY Total_Revenue DESC
LIMIT 10;


/* ============================================================
   QUESTION 5: Which region generates the highest revenue?
   ============================================================ */
SELECT
    Region,
    SUM(Revenue) AS Total_Revenue,
    COUNT(DISTINCT Order_ID) AS Orders
FROM sales
GROUP BY Region
ORDER BY Total_Revenue DESC;


/* ============================================================
   QUESTION 6: Who are the top 10 customers by spend?
   ============================================================ */
SELECT
    Customer_ID,
    SUM(Revenue) AS Total_Spent,
    COUNT(DISTINCT Order_ID) AS Orders_Placed
FROM sales
GROUP BY Customer_ID
ORDER BY Total_Spent DESC
LIMIT 10;


/* ============================================================
   QUESTION 7: What does the monthly revenue trend look like?
   ============================================================ */
SELECT
    strftime('%m', Date) AS Month,
    SUM(Revenue) AS Total_Revenue
FROM sales
GROUP BY Month
ORDER BY Month;


/* ============================================================
   QUESTION 8: Which categories perform best in each region?
   (using window function to rank within region)
   ============================================================ */
SELECT Region, Category, Total_Revenue
FROM (
    SELECT
        Region,
        Category,
        SUM(Revenue) AS Total_Revenue,
        RANK() OVER (PARTITION BY Region ORDER BY SUM(Revenue) DESC) AS rnk
    FROM sales
    GROUP BY Region, Category
) ranked
WHERE rnk = 1;


/* ============================================================
   QUESTION 9: Which customers placed more than 5 orders?
   (using HAVING)
   ============================================================ */
SELECT
    Customer_ID,
    COUNT(DISTINCT Order_ID) AS Orders_Placed,
    SUM(Revenue) AS Total_Spent
FROM sales
GROUP BY Customer_ID
HAVING COUNT(DISTINCT Order_ID) > 5
ORDER BY Orders_Placed DESC;


/* ============================================================
   QUESTION 10: What is the average order value per region?
   ============================================================ */
SELECT
    Region,
    ROUND(SUM(Revenue) * 1.0 / COUNT(DISTINCT Order_ID), 2) AS Avg_Order_Value
FROM sales
GROUP BY Region
ORDER BY Avg_Order_Value DESC;
