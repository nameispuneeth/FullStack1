from fastapi import FastAPI,Depends,Header

from fastapi.middleware.cors import CORSMiddleware

import jwt
import bcrypt

from models.users_model import User, LoginRequest, QuoteRequest
from contextlib import asynccontextmanager
from database import client,return_db

JWT_SECRET = "highly-secret"
JWT_ALGORITHM = "HS256"

@asynccontextmanager
async def lifespan(app:FastAPI):
    yield
    client.close()

app=FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:3000'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

users_db=[]

@app.get("/")
def greet():
    return {"message":"Hello World"}

# @app.get("/users")
# async def getUsers(db=Depends(return_db)):
#     users=await db.users.find({}).to_list(length=None)
#     for user in users:
#         user['_id']=str(user['_id'])
#     return users

@app.post("/api/login")
async def login(data:LoginRequest,db=Depends(return_db)):
    try:
        user=await db.users.find_one({'email':data.email},{'_id':0})
        if(not user or not bcrypt.checkpw(data.password.encode("utf-8"),user['password'].encode("utf-8"))):
            return {"status":"error","error":"No Data Found"}
        token=jwt.encode({"email":user['email'],"name":user['name']},JWT_SECRET,algorithm=JWT_ALGORITHM)
        return {"status":"ok","userName":token}
    except Exception as e:
        print(e)
        return {"status":"error","error":"No Data Found"}


@app.post("/api/register")
async def register(user:User,db=Depends(return_db)):
    # users_db.append(user)
    try:
        existing_user=await db.users.find_one({'email':user.email})
        if(existing_user):
            return {"status":"error","error":"User Already Exists"}
        else:
            new_pwd=bcrypt.hashpw(user.password.encode("utf-8"),bcrypt.gensalt(10)).decode("utf-8")
            user.password=new_pwd
            await db.users.insert_one(user.model_dump())
            return {"status":"ok"}
    except Exception as e:
        print(e)
        return {"status":"error","error":"Network Issues"}

# @app.put("/update_password")
# async def updatePassword(id:int,new_pwd:str,db=Depends(return_db)):
#     # users_db.append(User)
#     try:
#         existing_user=await db.users.find_one({'id':id})
#         if(not existing_user):
#             return {"message":"User does not exist"}
#         else:
#             await db.users.update_one(id,{"$set":{"password":new_pwd}})
#             return {"message":"Password updated successfully"}
#     except Exception as e:
#         return {"message":"Error updating password"}


# @app.delete("/user")
# async def deleteUser(id:str,db=Depends(return_db)):
#     # users_db.append(User)
#     try:
#         existing_user=await db.users.find_one({'id':id})
#         if(not existing_user):
#             return {"message":"User doesnt exists"}
#         else:
#             await db.users.delete_one({'id':id})
#             return {"message":"User deleted successfully"}
#     except Exception as e:
#         return {"message":"Error deleting user"}

@app.get("/api/quote")
async def get_quote(x_access_token:str=Header(),db=Depends(return_db)):
    try:
        token=jwt.decode(x_access_token,JWT_SECRET,algorithms=[JWT_ALGORITHM])
        email=token['email']
        user=await db.users.find_one({'email':email},{'_id':0})
        if not user:
            return {"status":"error","error":"Invalid Token"}
        return {"status":"ok","quote":user.get('quote') or ""}
    except Exception as e:
        print(e)
        return {"status":"error","error":"Invalid Token"}

@app.post("/api/quote")
async def update_quote(data:QuoteRequest,x_access_token:str=Header(),db=Depends(return_db)):
    try:
        token=jwt.decode(x_access_token,JWT_SECRET,algorithms=[JWT_ALGORITHM])
        email=token['email']
        result=await db.users.update_one({'email':email},{'$set':{'quote':data.quote}})
        if result.matched_count == 0:
            return {"status":"error","error":"Invalid Token"}
        return {"status":"ok","quote":data.quote}
    except Exception as e:
        print(e)
        return {"status":"error","error":"Invalid Token"}