from pydantic import BaseModel

class User(BaseModel):
    name:str
    email:str
    password:str
    quote:str|None=None

class LoginRequest(BaseModel):
    email:str
    password:str

class QuoteRequest(BaseModel):
    quote:str
    
