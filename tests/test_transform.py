import pandas as pd
from src.transform import prepare_tables

def sample_data():
    row = {
      "Order Id":1001,"Order Item Id":5001,"Order Customer Id":11,"Customer Fname":"Asha",
      "Customer Lname":"Shah","Customer Segment":"Consumer","Customer City":"Pune","Customer State":"MH",
      "Customer Country":"India","Department Id":2,"Department Name":"Fitness","Product Card Id":301,
      "Product Category Id":4,"Category Name":"Fitness","Product Name":"Yoga Mat","Product Price":20,
      "Product Status":0,"order date (DateOrders)":"2017-01-01","shipping date (DateOrders)":"2017-01-04",
      "Order Status":"COMPLETE","Market":"LATAM","Order City":"Pune","Order State":"MH",
      "Order Country":"India","Order Region":"South Asia","Order Profit Per Order":5,
      "Order Item Quantity":2,"Order Item Discount":1,"Order Item Discount Rate":.05,
      "Order Item Product Price":20,"Order Item Profit Ratio":.25,"Order Item Total":39,
      "Sales":39,"Type":"DEBIT","Days for shipping (real)":3,"Days for shipment (scheduled)":2,
      "Benefit per order":5,"Shipping Mode":"First Class","Delivery Status":"Late delivery",
      "Late_delivery_risk":1,"Customer Email":"private@example.com","Customer Password":"secret"
    }
    second = dict(row, **{"Order Item Id":5002,"Product Card Id":302,"Product Name":"Resistance Band"})
    return pd.DataFrame([row,second])

def test_order_tables_deduplicate_to_order_grain():
    tables=prepare_tables(sample_data())
    assert len(tables["fact_orders"])==1
    assert len(tables["fact_fulfillment"])==1
    assert len(tables["fact_order_items"])==2

def test_customer_contact_fields_are_not_imported():
    customers=prepare_tables(sample_data())["dim_customers"]
    assert "email" not in customers.columns
    assert "password" not in customers.columns
    assert "street" not in customers.columns

def test_ids_are_strings_without_decimal_suffix():
    tables=prepare_tables(sample_data())
    assert tables["fact_orders"].iloc[0]["order_id"]=="1001"
    assert tables["dim_products"]["product_card_id"].tolist()==["301","302"]