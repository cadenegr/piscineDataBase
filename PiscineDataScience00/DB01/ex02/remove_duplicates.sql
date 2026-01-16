-- Exercise 02: Remove duplicates
-- Remove exact duplicates and near duplicates (same event within 1 second interval)
-- Strategy: Keep only the first occurrence of each unique event

-- Step 1: Create a temporary table with deduplicated data using window function
CREATE TABLE customers_dedup AS
SELECT 
    event_time,
    event_type,
    product_id,
    price,
    user_id,
    user_session
FROM (
    SELECT 
        event_time,
        event_type,
        product_id,
        price,
        user_id,
        user_session,
        ROW_NUMBER() OVER (
            PARTITION BY 
                event_type,
                product_id,
                price,
                user_id,
                user_session
            ORDER BY event_time ASC
        ) AS rn
    FROM customers
) ranked
WHERE rn = 1;

-- Step 2: Drop the original customers table
DROP TABLE customers;

-- Step 3: Rename the deduplicated table to customers
ALTER TABLE customers_dedup RENAME TO customers;
