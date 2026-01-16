-- Exercise 03: Fusion
-- Join customers table with items table on product_id
-- This enriches customer events with product information
-- Using LEFT JOIN to keep all customer events even if product info is missing

CREATE TABLE fusion AS
SELECT 
    c.event_time,
    c.event_type,
    c.product_id,
    c.price,
    c.user_id,
    c.user_session,
    i.category_id,
    i.category_code,
    i.brand
FROM customers c
LEFT JOIN items i ON c.product_id = i.product_id;
