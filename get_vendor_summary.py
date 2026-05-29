from sqlalchemy import create_engine 
import numpy as np
import pandas as pd 
import logging 
import time
from ingestion_db import ingest_db

logging.basicConfig(filename='logs/get_vendor_summary.log', level = logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s' ,filemode= 'a',force=True)

def create_vendor_summary(engine):
    '''This table will merge different table to get overall vendor summary and adding new columns in the resultant data'''

    vendor_summary = pd.read_sql_query("""WITH Freight_summary AS (
        SELECT VendorNumber, SUM(Freight) as FreightCost 
        FROM vendor_invoice 
        GROUP BY VendorNumber
    ),
    Purchase_summary AS (
        SELECT 
            p.VendorName,
            p.VendorNumber,
            p.Brand,
            p.Description,
            p.PurchasePrice,
            pp.Price as ActualPrice,
            pp.Volume,
            SUM(p.Quantity) as TotalPurchaseQuantity,
            SUM(p.Dollars) as TotalPurchaseDollars
        FROM purchases p
        JOIN purchase_prices pp
            ON p.Brand = pp.Brand
        WHERE p.PurchasePrice > 0
        GROUP BY 
            p.VendorNumber, 
            p.VendorName, 
            p.Brand, 
            p.Description,
            p.PurchasePrice, 
            pp.Price, 
            pp.Volume
    ),
    sales_summary AS (
        SELECT 
            VendorNo,
            VendorName,
            Brand,
            SUM(SalesPrice) as TotalSalesPrice,
            SUM(SalesDollars) as TotalSalesDollars,
            SUM(SalesQuantity) as TotalSalesQuantity,
            SUM(ExciseTax) as TotalExciseTax
        FROM sales
        GROUP BY VendorNo, VendorName, Brand
    )
    SELECT 
        ps.VendorNumber,
        ps.VendorName,
        ps.Brand,
        ps.Description,
        ps.PurchasePrice,
        ps.ActualPrice,
        ps.Volume,
        ps.TotalPurchaseQuantity,
        ps.TotalPurchaseDollars,
        ss.TotalSalesQuantity,
        ss.TotalSalesDollars,
        ss.TotalSalesPrice,
        ss.TotalExciseTax,
        fs.FreightCost
    FROM Purchase_summary ps
    LEFT JOIN sales_summary ss
        ON ps.VendorNumber = ss.VendorNo
        AND ps.Brand = ss.Brand
    LEFT JOIN Freight_summary fs
        ON ps.VendorNumber = fs.VendorNumber
    ORDER BY ps.TotalPurchaseDollars DESC;
    """,engine)
    return vendor_summary 


def clean_data_and_add_features(df):

    # Removing Inconsistencies from the data 
    df['VendorName']= df['VendorName'].str.strip()
    df['Description'] = df['Description'].str.strip()
    df.fillna(0, inplace=True)
    df['Volume'] = df['Volume'].astype('float64')

    # Adding new Features 
    df['Gross_Profit'] = df['TotalSalesDollars']-df['TotalPurchaseDollars']
    df['Profit_margin'] = (df['Gross_Profit']/df['TotalSalesDollars'])*100
    df['Stock_Turnover']= df['TotalSalesQuantity']/df['TotalPurchaseQuantity']
    df['Total_Sales_purchase_ratio'] = df['TotalSalesDollars']/df['TotalPurchaseDollars']

    # Replace infinite values
    df.replace([np.inf, -np.inf], np.nan, inplace=True)
    # Handle missing values
    df.fillna(0, inplace=True)
    
    
    return df 

if __name__ == "__main__":

    # ✅ Create SQLAlchemy engine (MySQL)
    engine = create_engine(
        "mysql+pymysql://project_user:password@localhost/inventory_db"
    )

    #Create Vendor Summary

    logging.info("Creating Vendor Summary Table.....")
    summary_df = create_vendor_summary(engine)
    logging.info(summary_df.head())
    
    # Clean Data
    logging.info("Cleaning Data.....")
    clean_df = clean_data_and_add_features(summary_df)
    logging.info(clean_df.head())

    # Step 3: Ingest Data to DB

    logging.info("Ingesting data.....")
    ingest_db(clean_df, "vendor_sales_summary", engine)
    logging.info("Completed")

    