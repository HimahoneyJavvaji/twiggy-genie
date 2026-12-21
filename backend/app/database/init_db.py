
from app.database.db import Base, engine
from app import models


def initialize_database():
    print("Initializing Twiggy Genie database...")

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully.")
    print("Tables created:")

    for table_name in sorted(Base.metadata.tables.keys()):
        print(f" - {table_name}")


if __name__ == "__main__":
    initialize_database()
