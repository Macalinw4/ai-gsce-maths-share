from sqlmodel import SQLModel
from database import engine
import models  # make sure models are imported so tables register

if __name__ == "__main__":
    SQLModel.metadata.create_all(engine)
    print("✅ Database initialised with all tables.")

