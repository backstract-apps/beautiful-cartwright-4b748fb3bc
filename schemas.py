from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Courses(BaseModel):
    id: int
    course_name: Optional[str]=None
    duration: Optional[Union[int, float]]=None


class ReadCourses(BaseModel):
    id: int
    course_name: Optional[str]=None
    duration: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class MaysonRequestLogger(BaseModel):
    ts_utc: datetime.time
    method: Optional[str]=None
    path: Optional[str]=None
    status_code: Optional[Union[int, float]]=None
    duration_ms: Optional[Any]=None
    client_ip: Optional[str]=None
    user_agent: Optional[str]=None
    content_length: Optional[Union[int, float]]=None
    style: Optional[str]=None
    message: Optional[str]=None


class ReadMaysonRequestLogger(BaseModel):
    ts_utc: datetime.time
    method: Optional[str]=None
    path: Optional[str]=None
    status_code: Optional[Union[int, float]]=None
    duration_ms: Optional[Any]=None
    client_ip: Optional[str]=None
    user_agent: Optional[str]=None
    content_length: Optional[Union[int, float]]=None
    style: Optional[str]=None
    message: Optional[str]=None
    class Config:
        from_attributes = True


class Students(BaseModel):
    id: int
    name: Optional[str]=None
    age: Optional[Union[int, float]]=None


class ReadStudents(BaseModel):
    id: int
    name: Optional[str]=None
    age: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


