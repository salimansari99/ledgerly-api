from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.schemas.expense import ExpenseRequestDto, ExpenseResponseDto, ExpenseListResponseDto
from app.schemas.api_response import ApiResponse
from app.models.expense import Expense
from app.models.user import User
from app.core.db import get_session

#middleware
from app.core.secure_middleware import get_current_user

import logging
logger = logging.getLogger(__name__)

expense_router = APIRouter(prefix="/expenses", tags=["Expenses"])

#create expense
@expense_router.post("/", response_model=ApiResponse[ExpenseResponseDto], status_code=status.HTTP_201_CREATED)
def create_expense(
    expense: ExpenseRequestDto, 
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user)
    ):
    try:
        new_expense = Expense(
            title = expense.title,
            description = expense.description,
            amount = expense.amount,
            show = expense.show
        )
         
        session.add(new_expense)
        session.commit()
        session.refresh(new_expense)
        print("new expense created", {new_expense})

        # Convert SQLAlchemy model into Pydantic model
        expense_response = ExpenseResponseDto.model_validate(new_expense)
        
        # return new_expense
        return ApiResponse[ExpenseResponseDto](
            message="Expense created successfully", status="success", data=expense_response
        )

    except SQLAlchemyError:
        session.rollback()
        logger.exception("Database error while creating expense")
        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        )
    
    except Exception:
        session.rollback()
        logger.exception("Unexpected error while creating expense")
        raise HTTPException(
            status_code=500,
            detail="Failed to create expense"
        )


#get all expenses
@expense_router.get("/", response_model=ApiResponse[ExpenseListResponseDto])
def get_all_expenses(session: Session = Depends(get_session)):
    expenses = session.query(Expense).all()
    expense_list = ExpenseListResponseDto(
        expenses= [ExpenseResponseDto.model_validate(expense) for expense in expenses]
    )
    return ApiResponse[ExpenseListResponseDto](
        message="Expenses retrieved successfully",
        status="success",
        data=expense_list
    )


#search expense by title
@expense_router.get("/search", response_model=ApiResponse[ExpenseListResponseDto])
def search_expenses(title: str, session: Session = Depends(get_session)):
    expenses = session.query(Expense).filter(Expense.title.ilike(f"%{title}%")).all()

    expense_list = ExpenseListResponseDto(
        expenses= [ExpenseResponseDto.model_validate(expense) for expense in expenses]
    )

    return ApiResponse[ExpenseListResponseDto](
        message="Expenses retrieved successfully",
        status="success",
        data=expense_list
    )

#get expense by id
@expense_router.get("/{expense_id}", response_model=ApiResponse[ExpenseResponseDto])
def get_expense_by_id(expense_id: int, session: Session = Depends(get_session)):
    expense = session.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    
    return ApiResponse[ExpenseResponseDto](
        message="Expense retrieved successfully",
        status="success",
        data=expense
    )

#update expense by id
@expense_router.put("/{expand_id}", response_model=ApiResponse[ExpenseResponseDto])
def update_expense(expand_id: int, expense_request_dto: ExpenseRequestDto, session: Session = Depends(get_session)):
    expense = session.query(Expense).filter(Expense.id == expand_id).first()
    if not expense: 
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")

    expense.title = expense_request_dto.title
    expense.description = expense_request_dto.description
    expense.amount = expense_request_dto.amount
    expense.show = expense_request_dto.show

    session.commit()
    session.refresh(expense)

    return ApiResponse[ExpenseResponseDto](
        message="Expense updated successfully",
        status="success",
         data=expense
    )

#delete expense by id
@expense_router.delete("/{expense_id}", response_model=ApiResponse)
def delete_expense(expense_id: int, session: Session = Depends(get_session)):
    expense = session.query(Expense).filter(Expense.id == expense_id).first()

    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
    try:
        session.delete(expense)
        session.commit()
        return ApiResponse(
                message="Expense deleted successfully",
                status="success"
            )
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Something went wrong")

    

