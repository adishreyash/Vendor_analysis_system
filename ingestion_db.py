import pandas as pd
from sqlalchemy import create_engine
import os
import logging
import time 

logging.basicConfig(
    filename='logs/inventory_db.logs',
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s',
    filemode='a'
)
# Database Congiguration
password = os.getenv('DB_PASSWORD')
host = os.getenv('DB_HOST')
user = os.getenv('DB_USER') 
database = os.getenv('DB_NAME')

# Connect to the database
engine = create_engine(f'mysql+pymysql://{user}:{password}@{host}/{database}')
def ingest_db(df, table_name,engine):
    '''this function will ingest the data into the database'''
    df.to_sql(table_name, con=engine, if_exists='replace', index=False)



"""This function is responsible for ingesting the data into the database. It takes in a dataframe, the name of the table and the engine as parameters. It then uses the to_sql method to write the data to the database. If the table already exists, it will replace it."""


def load_raw_data():
    start = time.time()
    for file in os.listdir('data'):
        if file.endswith('.csv'):
            try:
                df = pd.read_csv(os.path.join('data', file))
                logging.info(f'Ingesting {file} in db.')
                ingest_db(df, file.split('.')[0], engine)
            except Exception as e:
                logging.error(f'Error ingesting {file} in db: {e}')
    end = time.time()
    total_time = (end - start)/60
    logging.info(f'{file} Ingestion Complete')
    logging.info(f'Total time taken for ingestion: {total_time} minutes')

if __name__ == "__main__":
    load_raw_data()