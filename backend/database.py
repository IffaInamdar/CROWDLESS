
from sqlmodel import SQLModel, Session, create_engine

# Database file name
sqlite_file_name = "crowdless.db"

# SQLite database URL
sqlite_url = f"sqlite:///{sqlite_file_name}"

# SQLite connection settings
connect_args = {"check_same_thread": False}

# Create database engine
engine = create_engine(
    sqlite_url,
    echo=True,
    connect_args=connect_args
)

# Function to create database tables
def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

# Function to get database session
def get_session():
    with Session(engine) as session:
        yield session
