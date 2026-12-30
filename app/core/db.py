from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


DATABASE_URL="sqlite:///./expense.db"


# create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread":False
    }
)

#session

LocalSession = sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=engine
)

#dependency
#this is used as a fastapi dependency
def get_session():
    db = LocalSession()

    try:
        # this gives session to the fastapi
        yield db
    finally:
        # always executed: db close hona important hai
        db.close()


Base = declarative_base()