-- Load the CSV files from make_data.py into the tables.
-- Run it from the top folder of the repo:  psql -f labs/week03/sql/2_load.sql
-- \copy reads the files on YOUR side (the codespace) and sends them to the database server.
-- The order matters: a table is loaded after the tables its foreign keys point to.

\set ON_ERROR_STOP on
\timing on

\copy districts   FROM 'labs/week03/data/raw/districts.csv'   WITH (FORMAT csv, HEADER true)
\copy customers   FROM 'labs/week03/data/raw/customers.csv'   WITH (FORMAT csv, HEADER true)
\copy restaurants FROM 'labs/week03/data/raw/restaurants.csv' WITH (FORMAT csv, HEADER true)
\copy riders      FROM 'labs/week03/data/raw/riders.csv'      WITH (FORMAT csv, HEADER true)
\copy menu_items  FROM 'labs/week03/data/raw/menu_items.csv'  WITH (FORMAT csv, HEADER true)
\copy orders      FROM 'labs/week03/data/raw/orders.csv'      WITH (FORMAT csv, HEADER true)
\copy order_items FROM 'labs/week03/data/raw/order_items.csv' WITH (FORMAT csv, HEADER true)
\copy payments    FROM 'labs/week03/data/raw/payments.csv'    WITH (FORMAT csv, HEADER true)

-- Fresh statistics help the planner choose good plans (Part F).
ANALYZE;

SELECT 'districts' AS table_name, count(*) AS row_count FROM districts
UNION ALL SELECT 'customers',   count(*) FROM customers
UNION ALL SELECT 'restaurants', count(*) FROM restaurants
UNION ALL SELECT 'riders',      count(*) FROM riders
UNION ALL SELECT 'menu_items',  count(*) FROM menu_items
UNION ALL SELECT 'orders',      count(*) FROM orders
UNION ALL SELECT 'order_items', count(*) FROM order_items
UNION ALL SELECT 'payments',    count(*) FROM payments
ORDER BY row_count;
