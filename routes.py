from fastapi import APIRouter, Request, Depends, HTTPException, UploadFile,Query, Form
from sqlalchemy.orm import Session
from typing import List,Annotated
import service, models, schemas
from fastapi import Query
from database import SessionLocal, engine
from resources import ResourceManager

from middleware.application_middleware import default_dependency
models.Base.metadata.create_all(bind=engine)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Global resource manager instance
resource_manager = ResourceManager()

def get_resource_manager():
    return resource_manager

@router.post('/get_image')
async def post_get_image(request: Request, image_path: Annotated[str, Query(max_length=100)], db: Session = Depends(get_db), resources: ResourceManager = Depends(get_resource_manager), protected_deps_1: dict = Depends(default_dependency)):
    try:
        return await service.post_get_image(request, db, resources, image_path)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/delete_file')
async def post_delete_file(request: Request, delete_file: Annotated[str, Query(max_length=100)], db: Session = Depends(get_db), resources: ResourceManager = Depends(get_resource_manager), protected_deps_1: dict = Depends(default_dependency)):
    try:
        return await service.post_delete_file(request, db, resources, delete_file)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/image')
async def post_image(request: Request, image: UploadFile, db: Session = Depends(get_db), resources: ResourceManager = Depends(get_resource_manager), protected_deps_1: dict = Depends(default_dependency)):
    try:
        return await service.post_image(request, db, resources, image)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

