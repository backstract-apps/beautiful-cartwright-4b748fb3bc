from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Courses(Base):
    __tablename__ = 'courses'
    id = Column(Integer, primary_key=True )
    course_name = Column(String, primary_key=False, autoincrement=True )
    duration = Column(Integer, primary_key=False )


class MaysonRequestLogger(Base):
    __tablename__ = 'mayson_request_logger'
    id = Column(Integer, primary_key=True, autoincrement=True )
    ts_utc = Column(DateTime, primary_key=False, autoincrement=True )
    method = Column(Text, primary_key=False, autoincrement=True )
    path = Column(Text, primary_key=False, autoincrement=True )
    status_code = Column(Integer, primary_key=False )
    duration_ms = Column(Float, primary_key=False, autoincrement=True )
    client_ip = Column(Text, primary_key=False, autoincrement=True )
    user_agent = Column(Text, primary_key=False, autoincrement=True )
    content_length = Column(Integer, primary_key=False )
    style = Column(Text, primary_key=False, autoincrement=True )
    message = Column(Text, primary_key=False, autoincrement=True )


class Students(Base):
    __tablename__ = 'students'
    id = Column(Integer, primary_key=True )
    name = Column(String, primary_key=False, autoincrement=True )
    age = Column(Integer, primary_key=False )


