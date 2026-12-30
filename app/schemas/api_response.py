from pydantic import BaseModel
from typing import Optional, TypeVar, Generic

T = TypeVar("T")

class ApiResponse(BaseModel, Generic[T]):
    message: str
    status: str
    data: Optional[T] = None