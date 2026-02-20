from fastapi import FastAPI
from app.models import user, transcription_session
from app.api.routes import router as api_router
from app.api.auth import router as auth_router, fastapi_users
from app.models.user import UserRead, UserUpdate
from app.api.sessions import router as session_router
from database.core import Base, engine
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Depends
from app.models.user import User
from app.api.auth import get_user_manager

app = FastAPI(title="Audigest API",
              docs_url="/api/docs",
              openapi_url="/api/openapi.json",
               swagger_ui_init_oauth={"usePkceWithAuthorizationCodeGrant": True},) #swagger wasnt authorising JWT cookies from the browser so we need to include this

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(api_router, prefix="/api")
app.include_router(session_router, prefix="/api")


CurrentUser = fastapi_users.current_user(active=True, verified=False)

@app.delete("/users/me", status_code=204)
async def delete_me(user: User = Depends(CurrentUser), user_manager=Depends(get_user_manager)):
    await user_manager.delete(user)
    return

#users router here so python reaches the first delete since its not allowing me use fast-api users tp delete the current user
app.include_router(fastapi_users.get_users_router(UserRead, UserUpdate, requires_verification=False),prefix="/users",tags=["users"],)


@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)