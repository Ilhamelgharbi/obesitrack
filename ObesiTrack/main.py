import os
from fastapi import Depends, FastAPI 
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.dashboard import routes
from app.database.db import get_db
from app.auth.routes import router as auth_router
from app.dashboard.routes import router as shared
from app.user_management.routes import admin_router , router , user_router
from app.prediction.routes import router as pred_router
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database.db import create_tables
#❌ dont remove the comments , only if you created the models 
from app.auth import models as auth_models
from app.prediction import models as prediction_models
create_tables()
app = FastAPI(title="ObesiTrack")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust as needed for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
templates = Jinja2Templates(directory="../frontend/templates")
assets_path = os.path.join(os.path.dirname(__file__), "../frontend/templates/assets")
app.mount("/assets", StaticFiles(directory=assets_path), name="assets")


@app.get("/")
def read_root():
    return {"msg": "Hello ObesiTrack 🚀"}
@app.get("/health/db")
def test_db_connection(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))  # Simple SQL test
        return {"status": "ok", "message": "Database successful"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
@app.get("/home")
async def get_home():
    return templates.TemplateResponse("user/home.html", {"request": {}})


app.include_router(auth_router)
app.include_router(shared)
app.include_router(router)
app.include_router(user_router)
app.include_router(admin_router)
app.include_router(pred_router, prefix="/api")