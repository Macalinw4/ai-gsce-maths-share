from sqlmodel import SQLModel
from database import engine
import models  # important!

if __name__ == "__main__":
    SQLModel.metadata.create_all(engine)
    print("✅ Database initialised with all tables.")
