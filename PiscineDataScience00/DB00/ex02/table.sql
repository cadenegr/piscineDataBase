-- Exercise 02: First table
-- Create a PostgreSQL table from data_2022_dec.csv
-- Using PostgreSQL-specific data types (NOT MariaDB)

CREATE TABLE IF NOT EXISTS data_2022_dec (
    -- DATETIME column as FIRST column (mandatory)
    event_time TIMESTAMP WITH TIME ZONE NOT NULL,
    
    -- Data type 2: VARCHAR (for text with max length)
    event_type VARCHAR(50) NOT NULL,
    
    -- Data type 3: BIGINT (large integer for product IDs)
    product_id BIGINT NOT NULL,
    
    -- Data type 4: NUMERIC (decimal for prices)
    price NUMERIC(10, 2) NOT NULL,
    
    -- Data type 5: BIGINT (large integer for user IDs)
    user_id BIGINT NOT NULL,
    
    -- Data type 6: UUID (universally unique identifier - PostgreSQL specific)
    -- Allow NULL for missing session IDs in the data
    user_session UUID
);
