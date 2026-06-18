from sqlalchemy import create_engine                                                                                                                                   #SABZ IS HERE
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from config.settings import DATABASE_URL

engine = create_engine(DATABASE_URL, echo=True)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()