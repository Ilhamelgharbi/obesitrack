# Author: Ilham
# Database initialization
# Optional script to create database tables
# backend/database/init_db.py



from app.database.db import create_tables
#❌ dont remove the comments , only if you created the models 
from app.auth import models as auth_models
# from app.user_management import models as user_models
# from app.books import models as book_models
# from app.reservations import models as reservation_models
# from app.emprunts import models as emprunt_models
# from app.notifications import models as notification_models

def init_db():
    # Importing models ensures they are registered in Base.metadata
    create_tables()
    print("Database tables created successfully!")

if __name__ == "__main__":
    init_db()
