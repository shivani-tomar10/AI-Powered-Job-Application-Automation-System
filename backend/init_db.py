
from backend.database import Base, engine
from backend.models.job_application import JobApplication

print("Creating database tables...")

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")
