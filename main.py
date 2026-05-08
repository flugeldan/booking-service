from fastapi import FastAPI
from app.api.auth import router as auth_router
from app.api.booking import router as booking_router
from app.api.room import router as room_router

app = FastAPI(title="Booking Service", version="1.0.0" )


app.include_router(auth_router)
app.include_router(room_router)
app.include_router(booking_router)


