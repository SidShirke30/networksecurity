from pymongo import MongoClient
uri = "mongodb+srv://shirkesid125_db_user:Admin12345@cluster0.cohtogg.mongodb.net/"
client = MongoClient(uri)
try:
    client.admin.command("ping")
    print("Connected successfully")
    client.close()

except Exception as e:
    raise Exception(
        "The following error occurred: ", e)