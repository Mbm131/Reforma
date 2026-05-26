from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import Base, engine
from app.routers import admin, checkins, hrf, profile, tasks, users, webapp

settings = get_settings()

app = FastAPI(title="Re:Forma API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.environment == "development" else [str(settings.webapp_url)],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(profile.router)
app.include_router(tasks.router)
app.include_router(hrf.router)
app.include_router(webapp.router)
app.include_router(checkins.router)
app.include_router(admin.router)


@app.on_event("startup")
def startup() -> None:
    if settings.environment == "development":
        Base.metadata.create_all(bind=engine)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "reforma-api"}


@app.get("/privacy")
def privacy():
    return {
        "title": "Re:Forma Privacy Policy",
        "summary": (
            "Re:Forma stores Telegram profile data, messages, wellness analyses, tasks and HRF transactions "
            "only to provide the service. You can delete your data with /delete_data. Re:Forma is not a "
            "medical service and does not provide diagnosis or treatment."
        ),
    }
