from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class ExpenseRequestDto(BaseModel):
    title: str = Field(..., description="Title of the expense", min_length=1, max_length=50)
    description: str = Field(..., description="Description of the expense")
    amount: float = Field(..., description="Amount of the expense", gt=0)
    show: bool = Field(description="Whether expense should be shown", default=True)

class ExpenseResponseDto(BaseModel):
    id: int = Field(..., description="The ID of the expense")
    title: str = Field(..., description="Title of the expense")
    description: str = Field(..., description="Description of the expense")
    amount: float = Field(..., description="Amount of the expense")
    show: bool = Field(..., description="Whether expense should be shown")
    created_at: datetime = Field(description="Creation date of the expense")

    model_config = ConfigDict(from_attributes=True)

class ExpenseListResponseDto(BaseModel):
    expenses: list[ExpenseResponseDto]
    