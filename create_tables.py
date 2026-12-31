
from app.core.database import Base, engine

from app.models.document import Document
from app.models.user import User
from app.models.chat import Chat


Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")
