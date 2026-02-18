import uvicorn
from fastapi import Depends, FastAPI
from api import project_router, track_router, clip_router
from auth import security, get_current_user

app = FastAPI()

app.include_router(security.router)
app.include_router(project_router.router, dependencies=[Depends(get_current_user)])
app.include_router(track_router.router, dependencies=[Depends(get_current_user)])
app.include_router(clip_router.router, dependencies=[Depends(get_current_user)])


def main():
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

if __name__ == "__main__":
    main()