-- CSX Eats: the order database of a fictional food-delivery app in Bangkok.
-- Run it from the top folder of the repo:  psql -f labs/week03/sql/1_schema.sql
-- It drops the tables first, so you can run it again at any time (it then starts empty).

SET client_min_messages = warning;  -- hide the notices about tables that do not exist yet

DROP TABLE IF EXISTS payments, order_items, orders, menu_items, riders,
                     restaurants, customers, districts CASCADE;

CREATE TABLE districts (
    district_id   smallint PRIMARY KEY,
    name          text     NOT NULL UNIQUE
);

CREATE TABLE customers (
    customer_id   integer  PRIMARY KEY,
    full_name     text     NOT NULL,
    email         text     NOT NULL UNIQUE,
    district_id   smallint NOT NULL REFERENCES districts,
    signed_up_on  date     NOT NULL
);

CREATE TABLE restaurants (
    restaurant_id integer  PRIMARY KEY,
    name          text     NOT NULL,
    cuisine       text     NOT NULL,
    district_id   smallint NOT NULL REFERENCES districts,
    opened_on     date     NOT NULL
);

CREATE TABLE riders (
    rider_id      integer  PRIMARY KEY,
    full_name     text     NOT NULL,
    vehicle       text     NOT NULL CHECK (vehicle IN ('motorbike', 'bicycle', 'car')),
    joined_on     date     NOT NULL
);

CREATE TABLE menu_items (
    item_id       integer  PRIMARY KEY,
    restaurant_id integer  NOT NULL REFERENCES restaurants,
    name          text     NOT NULL,
    price_thb     numeric(8,2) NOT NULL CHECK (price_thb > 0)
);

CREATE TABLE orders (
    order_id         integer   PRIMARY KEY,
    customer_id      integer   NOT NULL REFERENCES customers,
    restaurant_id    integer   NOT NULL REFERENCES restaurants,
    rider_id         integer   REFERENCES riders,         -- empty for a cancelled order
    ordered_at       timestamp NOT NULL,                  -- Bangkok time
    status           text      NOT NULL CHECK (status IN ('delivered', 'cancelled')),
    delivery_fee_thb numeric(6,2) NOT NULL CHECK (delivery_fee_thb >= 0)
);

CREATE TABLE order_items (
    order_id         integer   REFERENCES orders,
    item_id          integer   REFERENCES menu_items,
    quantity         smallint  NOT NULL CHECK (quantity > 0),
    unit_price_thb   numeric(8,2) NOT NULL CHECK (unit_price_thb > 0),
    PRIMARY KEY (order_id, item_id)
);

CREATE TABLE payments (
    payment_id       integer   PRIMARY KEY,
    order_id         integer   NOT NULL UNIQUE REFERENCES orders,
    method           text      NOT NULL CHECK (method IN ('promptpay', 'card', 'wallet', 'cash')),
    amount_thb       numeric(10,2) NOT NULL CHECK (amount_thb > 0),
    paid_at          timestamp NOT NULL
);
