from typing import Annotated
from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import PaginationDep, get_current_user, get_db
from app.models.shared import ResponseMessage
from app.utils.file_utils import delete_file, validate_file, save_file
from app.models.user import User
from app.models.document import Document, DocumentRead, DocumentUpdate
from app.repositories.document import document_repository
from app.services.pdf_parser import process_pdf

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=DocumentRead)
async def create_document(
    filename: Annotated[str, Form(description="Name of the document")],
    file: Annotated[UploadFile, File(description="The file to upload")],
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    background_tasks: BackgroundTasks
    ):
    """
    Endpoint to create a new document. Accepts a file upload and associates it with the current user.
    """
    await validate_file(file)

    file_path = await save_file(file)
    document = Document(
        filename=filename,
        file_path=str(file_path),
        user_id=current_user.id
    )

    await document_repository.create(db, document)
    background_tasks.add_task(process_pdf, document.id, str(file_path))
    return document


@router.get("/{document_id}", response_model=DocumentRead)
async def get_document(document_id: int, db: Annotated[AsyncSession, Depends(get_db)], current_user: Annotated[User, Depends(get_current_user)]):
    """
    Endpoint to retrieve a document by its ID. Only the owner of the document can access it.
    """
    document = await document_repository.get_by_id(db, document_id)
    
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    if document.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized access")
    
    return document


@router.get("/", response_model=list[DocumentRead])
async def list_documents(db: Annotated[AsyncSession, Depends(get_db)], current_user: Annotated[User, Depends(get_current_user)], pagination: PaginationDep):
    """
    Endpoint to list all documents belonging to the current user.
    """
    documents = await document_repository.get_all(
        db, 
        filters={"user_id": current_user.id}, 
        limit=pagination.limit, 
        skip=pagination.skip
    )
    return documents


@router.delete("/{document_id}", response_model=ResponseMessage)
async def delete_document(document_id: int, db: Annotated[AsyncSession, Depends(get_db)], current_user: Annotated[User, Depends(get_current_user)]):
    """
    Endpoint to delete a document by its ID. Only the owner of the document can delete it.
    """
    document = await document_repository.get_by_id(db, document_id)
    
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    if document.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized access")
    
    await document_repository.delete(db, document_id)
    delete_file(document.file_path)
    return ResponseMessage(message="Document deleted successfully")



@router.put("/{document_id}", response_model=DocumentRead)
async def update_document(document_id: int, data: DocumentUpdate, db: Annotated[AsyncSession, Depends(get_db)], current_user: Annotated[User, Depends(get_current_user)]):
    """
    Endpoint to update a document's metadata. Only the owner of the document can update it.
    """
    document = await document_repository.get_by_id(db, document_id)

    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    

    if document.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized access")
    

    if data.filename is not None:
        document.filename = data.filename

    updated_document = await document_repository.update(db, document_id, document)
    return updated_document