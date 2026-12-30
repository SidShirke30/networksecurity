
import os
import sys
import json

import certifi
import pandas as pd
import pymongo

from dotenv import load_dotenv
from networksecurity.exception.exception import NetworkSecurityException
from networksecurity.logging.logger import logging

load_dotenv()

MONGO_DB_URL = os.getenv("MONGO_DB_URL")
ca = certifi.where()


class NetworkDataExtract:

    def __init__(self):
        try:
            if not MONGO_DB_URL:
                raise ValueError(
                    "MONGO_DB_URL is missing from the .env file"
                )

        except Exception as e:
            raise NetworkSecurityException(e, sys)

    def csv_to_json_convertor(self, file_path):
        try:
            data = pd.read_csv(file_path)

            data.reset_index(drop=True, inplace=True)

            records = list(
                json.loads(data.T.to_json()).values()
            )

            logging.info(
                f"CSV converted successfully. Records: {len(records)}"
            )

            return records

        except Exception as e:
            raise NetworkSecurityException(e, sys)

    def insert_data_mongodb(self, records, database, collection):
        mongo_client = None

        try:
            if not records:
                raise ValueError("No records available to insert")

            logging.info("Connecting to MongoDB Atlas...")

            # MongoDB connection with certificate verification
            mongo_client = pymongo.MongoClient(
                MONGO_DB_URL,
                tls=True,
                tlsCAFile=ca,
                serverSelectionTimeoutMS=30000,
                connectTimeoutMS=20000,
                socketTimeoutMS=30000
            )

            # Test connection before inserting data
            mongo_client.admin.command("ping")

            logging.info("MongoDB Atlas connected successfully")

            db = mongo_client[database]
            collection_obj = db[collection]

            # Insert records
            result = collection_obj.insert_many(records)

            inserted_count = len(result.inserted_ids)

            logging.info(
                f"Successfully inserted {inserted_count} records"
            )

            return inserted_count

        except Exception as e:
            logging.error(f"MongoDB insertion failed: {e}")
            raise NetworkSecurityException(e, sys)

        finally:
            if mongo_client is not None:
                mongo_client.close()
                logging.info("MongoDB connection closed")


if __name__ == "__main__":

    FILE_PATH = r"Network_Data\PhishingDataSet.csv"

    DATABASE = "SIDDHIAI"

    COLLECTION = "NetworkData"

    networkobj = NetworkDataExtract()

    records = networkobj.csv_to_json_convertor(
        file_path=FILE_PATH
    )

    print(f"Total records read from CSV: {len(records)}")

    no_of_records = networkobj.insert_data_mongodb(
        records,
        DATABASE,
        COLLECTION
    )

    print(f"Successfully inserted records: {no_of_records}")
