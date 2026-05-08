from __future__ import annotations
from app.core.dependencies import get_current_user
from fastapi import Depends, HTTPException, APIRouter, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.room import RoomService
from app.schemas.room import RoomCreate, RoomResponse, RoomUpdate, SortBy
from app.models.user import User
from app.models.room import Room, RoomType
from datetime import datetime
from app.repositories.room import RoomRepository
from app.core.exceptions import NotFoundError, ForbiddenError, ConflictError, ValidationError, BusinessLogicError
from decimal import Decimal
router = APIRouter(prefix="/room", tags=["rooms"])


@router.post("/create", response_model=RoomResponse)
async def create(data: RoomCreate, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    service = RoomService(db=db)

    try:
        room = await service.create_room(data=data, user_id=user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    return room



@router.patch("/update/{room_id}", response_model=RoomResponse)
async def update_room(data: RoomUpdate,room_id: int,  user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = RoomService(db=db)
    try:
        room = await service.change_info(room_id=room_id, user_id=user.id, data=data)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return room
    

@router.get("/available", response_model= list[RoomResponse])
async def available_rooms(start_time: datetime = Query(...), end_time: datetime = Query(...), capacity: int | None = Query(None), 
                          cities: list[str] | None = Query(None), sort_by: SortBy | None = Query(None), room_types: list[RoomType] | None = Query(None),
                          db: AsyncSession = Depends(get_db)):
    service = RoomService(db=db)

    try:
        rooms = await service.get_available_rooms(start_time=start_time, end_time=end_time,capacity=capacity,
                                                  cities=cities, room_types=room_types, sort_by=sort_by)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ForbiddenError as e:
        raise HTTPException(status_code=403, detail=str(e))
    return rooms


@router.get("/delete_preview/{room_id}")
async def preview_penalty(room_id: int, db: AsyncSession = Depends(get_db)):
    service = RoomService(db=db)

    try:
        total_fine = await service.delete_preview(room_id=room_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"total_fine": total_fine}


@router.get("/{room_id}", response_model=RoomResponse)
async def get_room(room_id: int, db: AsyncSession = Depends(get_db)):
    room_repo = RoomRepository(db=db)
    room = await room_repo.get_by_id(room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Комната не найдена")
    return room

@router.delete("/{room_id}")
async def delete_room(room_id: int, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = RoomService(db=db)
    try:
        await service.remove_room(room_id=room_id, user_id=user.id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ForbiddenError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except BusinessLogicError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return {"message": "room was deleted"}
    

