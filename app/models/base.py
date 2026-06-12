import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from  dotenv import load_dotenv
load_dotenv()

class Base(DeclarativeBase):
    pass
  
engine=create_engine(os.getenv("DATABASE_URL"), echo=True)
session=sessionmaker(bind=engine)

def get_db():
    db=session()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()