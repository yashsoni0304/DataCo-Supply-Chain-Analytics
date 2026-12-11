"""Transform the wide DataCo CSV into normalized dimension and fact tables."""
from __future__ import annotations
from typing import Iterable
import pandas as pd

ALIASES = {
 "order_id":["Order Id","Order ID","order_id"], "order_item_id":["Order Item Id","Order Item ID","order_item_id"],
 "customer_id":["Order Customer Id","Customer Id","Customer ID","customer_id"],
 "first_name":["Customer Fname","Customer First Name","first_name"], "last_name":["Customer Lname","Customer Last Name","last_name"],
 "customer_segment":["Customer Segment","customer_segment"], "customer_city":["Customer City","customer_city"],
 "customer_state":["Customer State","customer_state"], "customer_country":["Customer Country","customer_country"],
 "department_id":["Department Id","Department ID","department_id"], "department_name":["Department Name","department_name"],
 "product_card_id":["Product Card Id","Product Card ID","product_card_id"],
 "category_id":["Product Category Id","Category Id","category_id"], "category_name":["Category Name","category_name"],
 "product_name":["Product Name","product_name"], "product_price":["Product Price","product_price"],
 "product_status":["Product Status","product_status"],
 "order_date":["order date (DateOrders)","Order Date","order_date"],
 "shipping_date":["shipping date (DateOrders)","Shipping Date","shipping_date"],
 "order_status":["Order Status","order_status"], "market":["Market","market"],
 "order_city":["Order City","order_city"], "order_state":["Order State","order_state"],
 "order_country":["Order Country","order_country"], "order_region":["Order Region","order_region"],
 "order_profit_per_order":["Order Profit Per Order","order_profit_per_order"],
 "quantity":["Order Item Quantity","quantity"], "discount_amount":["Order Item Discount","discount_amount"],
 "discount_rate":["Order Item Discount Rate","discount_rate"],
 "item_product_price":["Order Item Product Price","item_product_price"],
 "profit_ratio":["Order Item Profit Ratio","profit_ratio"], "item_total":["Order Item Total","item_total"],
 "sales":["Sales","Sales per customer","sales"], "transaction_type":["Type","Transaction Type","transaction_type"],
 "actual_shipping_days":["Days for shipping (real)","actual_shipping_days"],
 "scheduled_shipping_days":["Days for shipment (scheduled)","scheduled_shipping_days"],
 "benefit_per_order":["Benefit per order","benefit_per_order"], "shipping_mode":["Shipping Mode","shipping_mode"],
 "delivery_status":["Delivery Status","delivery_status"],
 "late_delivery_risk":["Late_delivery_risk","Late Delivery Risk","late_delivery_risk"],
}

def _lookup(columns: Iterable[object]) -> dict[str, object]:
    return {" ".join(str(c).strip().lower().split()): c for c in columns}

def _get(df: pd.DataFrame, field: str, required: bool=False) -> pd.Series:
    lookup = _lookup(df.columns)
    for alias in ALIASES[field]:
        key = " ".join(alias.strip().lower().split())
        if key in lookup:
            return df[lookup[key]].copy()
    if required:
        raise ValueError(f"Missing required column for {field}; accepted: {ALIASES[field]}")
    return pd.Series(pd.NA, index=df.index, dtype="object")

def _id(s: pd.Series) -> pd.Series:
    out = s.astype("string").str.strip().str.replace(r"\.0$","",regex=True)
    return out.replace({"":pd.NA,"nan":pd.NA,"<NA>":pd.NA})

def _text(s: pd.Series) -> pd.Series:
    return s.astype("string").str.strip().replace({"":pd.NA,"nan":pd.NA,"<NA>":pd.NA})

def _num(s: pd.Series, integer: bool=False) -> pd.Series:
    out = pd.to_numeric(s, errors="coerce")
    return out.round().astype("Int64") if integer else out

def _date(s: pd.Series) -> pd.Series:
    return pd.to_datetime(s, errors="coerce").dt.date

def _frame(df: pd.DataFrame, mapping: dict[str,str], required: tuple[str,...]=()) -> pd.DataFrame:
    return pd.DataFrame({target:_get(df, source, source in required) for target,source in mapping.items()}, index=df.index)

def prepare_tables(raw: pd.DataFrame) -> dict[str,pd.DataFrame]:
    """Return cleaned DataFrames ready for MySQL. The input grain is order item."""
    if raw.empty:
        raise ValueError("The supplied CSV contains no rows.")

    customers = _frame(raw, {
        "customer_id":"customer_id","first_name":"first_name","last_name":"last_name",
        "customer_segment":"customer_segment","city":"customer_city","state":"customer_state","country":"customer_country",
    }, ("customer_id",))
    customers["customer_id"] = _id(customers["customer_id"])
    for col in ["first_name","last_name","customer_segment","city","state","country"]:
        customers[col] = _text(customers[col])
    customers = customers.dropna(subset=["customer_id"]).drop_duplicates("customer_id")

    departments = _frame(raw, {"department_id":"department_id","department_name":"department_name"})
    departments["department_id"] = _id(departments["department_id"])
    departments["department_name"] = _text(departments["department_name"])
    departments = departments.dropna(subset=["department_id"]).drop_duplicates("department_id")

    products = _frame(raw, {
        "product_card_id":"product_card_id","category_id":"category_id","category_name":"category_name",
        "product_name":"product_name","product_price":"product_price","product_status":"product_status",
    }, ("product_card_id",))
    products["product_card_id"] = _id(products["product_card_id"])
    products["category_id"] = _id(products["category_id"])
    for col in ["category_name","product_name"]:
        products[col] = _text(products[col])
    products["product_price"] = _num(products["product_price"])
    products["product_status"] = _num(products["product_status"], True)
    products = products.dropna(subset=["product_card_id"]).drop_duplicates("product_card_id")

    orders = _frame(raw, {
        "order_id":"order_id","customer_id":"customer_id","department_id":"department_id",
        "order_date":"order_date","shipping_date":"shipping_date","order_status":"order_status",
        "market":"market","order_city":"order_city","order_state":"order_state","order_country":"order_country",
        "order_region":"order_region","order_profit_per_order":"order_profit_per_order",
    }, ("order_id",))
    for col in ["order_id","customer_id","department_id"]:
        orders[col] = _id(orders[col])
    for col in ["order_status","market","order_city","order_state","order_country","order_region"]:
        orders[col] = _text(orders[col])
    orders["order_date"] = _date(orders["order_date"])
    orders["shipping_date"] = _date(orders["shipping_date"])
    orders["order_profit_per_order"] = _num(orders["order_profit_per_order"])
    orders = orders.dropna(subset=["order_id"]).drop_duplicates("order_id")

    items = _frame(raw, {
        "order_item_id":"order_item_id","order_id":"order_id","product_card_id":"product_card_id",
        "quantity":"quantity","discount_amount":"discount_amount","discount_rate":"discount_rate",
        "item_product_price":"item_product_price","profit_ratio":"profit_ratio","item_total":"item_total","sales":"sales",
    }, ("order_item_id","order_id"))
    for col in ["order_item_id","order_id","product_card_id"]:
        items[col] = _id(items[col])
    items["quantity"] = _num(items["quantity"], True)
    for col in ["discount_amount","discount_rate","item_product_price","profit_ratio","item_total","sales"]:
        items[col] = _num(items[col])
    items = items.dropna(subset=["order_item_id","order_id"]).drop_duplicates("order_item_id")

    fulfillment = _frame(raw, {
        "order_id":"order_id","transaction_type":"transaction_type","actual_shipping_days":"actual_shipping_days",
        "scheduled_shipping_days":"scheduled_shipping_days","benefit_per_order":"benefit_per_order",
        "shipping_mode":"shipping_mode","delivery_status":"delivery_status","late_delivery_risk":"late_delivery_risk",
    }, ("order_id",))
    fulfillment["order_id"] = _id(fulfillment["order_id"])
    for col in ["transaction_type","shipping_mode","delivery_status"]:
        fulfillment[col] = _text(fulfillment[col])
    for col in ["actual_shipping_days","scheduled_shipping_days","benefit_per_order"]:
        fulfillment[col] = _num(fulfillment[col])
    fulfillment["late_delivery_risk"] = _num(fulfillment["late_delivery_risk"], True)
    fulfillment = fulfillment.dropna(subset=["order_id"]).drop_duplicates("order_id")

    valid_customers = set(customers["customer_id"].dropna())
    valid_departments = set(departments["department_id"].dropna())
    valid_products = set(products["product_card_id"].dropna())
    orders = orders[orders["customer_id"].isin(valid_customers)]
    orders = orders[orders["department_id"].isna() | orders["department_id"].isin(valid_departments)]
    valid_orders = set(orders["order_id"])
    items = items[items["order_id"].isin(valid_orders)]
    items = items[items["product_card_id"].isna() | items["product_card_id"].isin(valid_products)]
    fulfillment = fulfillment[fulfillment["order_id"].isin(valid_orders)]

    return {
        "dim_customers":customers, "dim_departments":departments, "dim_products":products,
        "fact_orders":orders, "fact_fulfillment":fulfillment, "fact_order_items":items,
    }