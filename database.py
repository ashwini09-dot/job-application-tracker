from motor.motor_asyncio import AsyncIOMotorClient,AsyncIOMotorGridFSBucket
from config import settings


client = AsyncIOMotorClient(settings.MONGO_URL)
db = client[settings.DB_NAME]

users_collection = db["users"]
job_application_collection = db["job_applications"]
sessions_collection = db["sessions"]
otp_collection = db["otp"]

gridfs_bucket = AsyncIOMotorGridFSBucket(db)
