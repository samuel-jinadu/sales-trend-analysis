#!/usr/bin/env python

from faker import Faker
from faker_ecommerce import EcommerceProvider
# from faker.providers import date_time, job, barcode
import pandas as pd
import numpy as np
from datetime import date, timedelta
import sqlite3
import sys
import yaml
import os

# constants
START_DATE = date(2016, 1, 1)
END_DATE   = date.today()
SEED = 2
NO_OF_ORDERS = 100000
TRENDS = {
    "steady-christmas-boost": {"trend_slope": 0,  "seasonal_amplitude": 0.4, "seasonal_peak_day": 340},
    "growth": {"trend_slope": 0.3,  "seasonal_amplitude": 0, "seasonal_peak_day": None},
    "decline": {"trend_slope": -0.3,  "seasonal_amplitude": 0, "seasonal_peak_day": None},
    "growth-christmas-boost": {"trend_slope": 0.3,  "seasonal_amplitude": 0.4, "seasonal_peak_day": 340},
    "decline-christmas-boost": {"trend_slope": -0.3,  "seasonal_amplitude": 0.4, "seasonal_peak_day": 340},
    "steady": {"trend_slope": 0,  "seasonal_amplitude": 0, "seasonal_peak_day": None},
    "sawtooth": {"trend_slope": 0,  "seasonal_amplitude": 0.4, "seasonal_peak_day": "sawtooth"},
    "sawtooth-growth": {"trend_slope": 0.3,  "seasonal_amplitude": 0.4, "seasonal_peak_day": "sawtooth"},
    "sawtooth-decline": {"trend_slope": -0.3,  "seasonal_amplitude": 0.4, "seasonal_peak_day": "sawtooth"},
}

# setup faker module
fake = Faker()
fake.add_provider(EcommerceProvider)
# fake.add_provider(date_time)
fake.seed_instance(SEED)
np.random.seed(SEED)  


#  products table (20-30 products across 4-5 categories)

def products():
    categories = []
    while len(categories) < 5:
        cat = fake.product_category()
        if cat not in categories:
            categories.append(cat)
    products = [
        [
            fake.sku(),
            fake.product_name(),
            fake.random_element(categories),
            10.00,
            fake.random_element(list(TRENDS.keys()))
        ]
        for i in range(30)
    ]
    return pd.DataFrame(products, columns=["Product ID", "Product Name", "Product Category", "Product Price ($)", "Trend"])


# a customers table (50-100 customers)
def customers():
    segments = [fake.job() for i in range(5)]
    customers = [
        [
            fake.ean(length=8),
            fake.name(),
            fake.address(),
            fake.email() if fake.boolean(chance_of_getting_true=80) else None,
            fake.random_element(segments),
            START_DATE
        ]
        for i in range(100)
    ]
    return pd.DataFrame(customers, columns=["Customer ID", "Customer Name", "Address", "Email", "Segment", "Sign-Up Date"])


# an orders table
def orders(customers_df, products_df):
    
    orders = [ fake.full_order() for i in range(NO_OF_ORDERS) ]
    # {
    #   'order_id': 'ORD-891234567',
    #   'product': 'Apple Classic Aluminum Laptop',
    #   'sku': 'DLL-4821-KP',
    #   'price': '$899.99',
    #   'payment_method': 'Credit Card',
    #   'customer_type': 'Prime',
    #   'status': 'Shipped',
    #   'carrier': 'UPS',
    #   'tracking_number': '1Z87654...',
    #   'review_rating': 5
    # }
    idx = 0
    for order in orders:
        product_row = products_df.sample(1).iloc[0]   # random product
        customer_row = customers_df.sample(1).iloc[0]  # random customer
        
        idx += 1
        order['order_id'] = f'ORD-{idx+1:09d}'   # e.g., ORD-000000001
        order["product"] = product_row["Product Name"]
        order["sku"]     = product_row["Product ID"]
        order.pop("price", None)
        order["price ($)"]   = product_row["Product Price ($)"]
        order["date"] = fake.date_between_dates(customer_row["Sign-Up Date"], END_DATE)
        order["customer name"] = customer_row["Customer Name"]
        order["customer id"] = customer_row["Customer ID"]
        order["customer_type"] = customer_row["Segment"]

        # the more complex calculations - the quantity bought is supposed to depend on the trend of the product
        config = TRENDS[product_row["Trend"]]

        days_since_start = (order["date"] - START_DATE).days
        trend_factor = 1.0 + config["trend_slope"] * (days_since_start / 365.0)

        if config["seasonal_peak_day"] == "sawtooth":
            month = order["date"].month
            seasonal_factor = 1.0 + config["seasonal_amplitude"] * (month - 6) / 12   # sawtooth
        elif config["seasonal_peak_day"] is not None:
            day_of_year = order["date"].timetuple().tm_yday
            peak = config["seasonal_peak_day"]
            seasonal_factor = 1.0 + config["seasonal_amplitude"] * np.cos(2 * np.pi * (day_of_year - peak) / 365)
        else:
            seasonal_factor = 1.0

        # noise
        noise = np.random.normal(1.0, 0.05)

        # Base demand
        base_demand = 10

        order['quantity'] = max(0, round(base_demand * trend_factor * seasonal_factor * noise))


    return pd.DataFrame(orders)

def main():
    products_df = products()
    customers_df = customers()
    orders_df = orders(customers_df, products_df)
    trend_debug_df = products_df[["Product Name", "Trend"]].copy()
    print(trend_debug_df)
    # trend_debug_df.to_sql("Product Trend Debug", conn, index=False)
    trend_map = trend_debug_df.set_index('Product Name')['Trend'].to_dict()
    # yaml_data = trend_debug_df.to_dict(orient='records')   # list of dicts
    with open('product-trend-debug.yaml', 'w') as f:
        yaml.dump(trend_map, f, default_flow_style=False)
    products_df = products_df.drop("Trend", axis=1)

    
    if os.path.exists("fake-data.db"):
        os.remove("fake-data.db")
    
    with  sqlite3.connect("fake-data.db", timeout=10) as conn:
        cursor = conn.cursor()

        # Drop existing tables (fresh start)
        cursor.execute("DROP TABLE IF EXISTS Orders")
        cursor.execute("DROP TABLE IF EXISTS Customers")
        cursor.execute("DROP TABLE IF EXISTS Products")

        cursor.execute(
            """
                CREATE TABLE Products (
                    "Product ID" TEXT PRIMARY KEY,
                    "Product Name" TEXT,
                    "Product Category" TEXT,
                    "Product Price ($)" REAL
                )
            """
        )
        cursor.execute("""
            CREATE TABLE Customers (
                "Customer ID"   TEXT PRIMARY KEY,
                "Customer Name" TEXT,
                "Address"       TEXT,
                "Email"         TEXT,
                "Segment"       TEXT,
                "Sign-Up Date"  TEXT
            )
        """)
        cursor.execute("""
            CREATE TABLE Orders (
                order_id        TEXT PRIMARY KEY,   -- from fake.full_order()
                product         TEXT,
                sku             TEXT,
                "price ($)"           REAL,              
                payment_method  TEXT,
                customer_type   TEXT,
                status          TEXT,
                carrier         TEXT,
                tracking_number TEXT,
                review_rating   INTEGER,
                date            TEXT,
                "customer name" TEXT,
                "customer id"   TEXT,
                quantity        INTEGER
            )
        """)

        products_df.to_sql("Products", conn, if_exists="append", index=False)
        customers_df.to_sql("Customers", conn, if_exists="append", index=False)
        orders_df.to_sql("Orders", conn, if_exists="append", index=False)
        conn.commit()
        return 0

if __name__ == "__main__":
    sys.exit(main())