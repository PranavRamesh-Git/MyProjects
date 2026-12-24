from pymongo import MongoClient
from django.conf import settings


client = MongoClient(settings.MONGO_URI)

db = client[settings.MONGO_DB_NAME]

application_forms = db["application_forms"]
applications = db["applications"]