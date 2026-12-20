from motor.motor_asyncio import AsyncIOMotorClient

mongoURI="mongodb://puneeth:password@localhost:27017/DummyDB"

client = AsyncIOMotorClient(mongoURI)

def return_db():
    return client["DummyDB"]