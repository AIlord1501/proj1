from contextlib import asynccontextmanager
from fastapi import FastAPI, Request,Depends
from datetime import datetime,timezone
from typing import Any,Annotated,Generic,TypeVar
from fastapi.exceptions import HTTPException
from sqlmodel import create_engine,SQLModel,Session,select,Field,
from pydantic import BaseModel

class Campaign(SQLModel,table = True):
    id: int | None = Field(default=None,primary_key=True)
    name:str = Field(index= True)
    due_date :datetime |None = Field(default=None,index=True)
    created_at: datetime  = Field(default_factory=lambda:datetime.now(timezone.utc),nullable=True,index=True)

class CampaignCreate(SQLModel):
    name : str
    due_date :datetime | None = None

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"
connect_args = {"check_same_thread":False}
engine = create_engine(sqlite_url,connect_args=connect_args)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
    


def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session,Depends(get_session)]

@asynccontextmanager
async def lifespan(app:FastAPI):
    create_db_and_tables()
    with Session(engine) as session:
        if not session.exec(select(Campaign)).first():
            session.add_all([
                Campaign(name = "summer launch",due_date = datetime.now()),
                Campaign(name = "Black Friday",due_date = datetime.now())

            ])
            session.commit()
    
    yield



app = FastAPI(root_path="/api/v1",lifespan=lifespan)
"""
campaigns 
-campaign_id
-name
-due date
created at

pirces

-price id
campaign id 
name 
content 
content type
created at

"""
T = TypeVar("T")
class Response(BaseModel,Generic[T]):
    data : T 



@app.get("/campaigns",response_model = Response[list[Campaign]])
async def read_campaigns(session:Session):
    data = session.exec(select(Campaign)).all()
    return {"data":data}



@app.get("/campaigns/{id}",respnse_model = Response[Campaign])
async def read_campaign(id:int , session = SessionDep):
    data = session.get(Campaign,id)
    if not data:
        raise HTTPException(status_code = 404)
    return {"data":data}

@app.post("/campaigns",status_code = 201,response_model = Response[Campaign])
async def create_Campaign(campaign:CampaignCreate, session:SessionDep):
    db_campaign = Campaign.model_validate(campaign)
    session.add(campaign)
    session.comit()
    session.refresh(campaign)
    return {"data": db_campaign}

@app.put("/campaigns/{id}",Response_model = Response[Campaign])
async def update_campaign(campaign_id:id,campaign :CampaignCreate,session:sessionDep):
    data = session.get(Campaign,id)
    if not data:
        raise HTTPException(status_code = 404)
    data.name = Campaign.name
    data.due_date = Campaign.due_date
    session.add(data)
    session.comit()
    session.refresh(data)
    return {"data":data}


@app.delete("/campaigns/{id}",status_code = 204)
async def delete_campaign(id:int,session:SessionDep):
    data = session.get(Campaign,id)
    if not data:
        raise HTTPException(status_code = 404)
    session.delete(data)
    session.comit()



"""

normal dummy  apis


@app.get("/campaigns")
async def read_campaigns():
    return {"campaigns": data}

@app.get("/campaigns/{id}")
async def read_campaign(id: int):
    for campaign in data:
        if campaign.get("campaign_id") == id:
            return {"campaign":id}
        else:
            return HTTPException(status_code=404)

   
@app.post("/campaigns",status_code=201)
async def create_campaign(body : dict[str,Any]):
    

    new = {
        "campaign_id":random.randint(100,1000),
        "name": body.get("name"),
        "due_date": body.get("due_date"),
        "created_at" : datetime.now()

    }
    data.append(new)
    return {"campaign": new}


@app.put("/campaigns/{id}")
async def update_campaign(id : int ,body: dict[str,Any]):
    for index,campaign in enumerate(data):
        if campaign.get("campaign_id") == id:
            updated_campaign = {
                "campaign_id": id,
                "name": body.get("name"),
                "due_date": body.get("due_date"),
                "created_at" : campaign.get("created_at")
            }

            data[index] = updated_campaign
            return {"campaign":updated_campaign}
        raise HTTPException(status_code=404)

        

@app.delete("/campaigns/{id}",)
async def delete_campaign(id : int ,body: dict[str,Any]):
    for index,campaign in enumerate(data):
        if campaign.get("campaign_id") == id:
            data.pop(index)
            return Response(status_code=204)
        raise HTTPException(status_code=404)
        
    

            
"""