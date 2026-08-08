import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlmodel import Session

from auth import get_current_user
from database.session import get_session
from models.document import Document
from models.user import User


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".jpg",
    ".jpeg",
    ".png",
    ".docx",
}

MAX_UPLOAD_SIZE = 5 * 1024 * 1024


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    city: str = "Nairobi",
    country: str = "Kenya",
    description: str | None = None,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="File type not allowed",
        )

    content = await file.read()

    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File too large. Maximum size is 5MB",
        )

    stored_filename = f"{uuid.uuid4()}{extension}"
    file_path = UPLOAD_DIR / stored_filename

    with open(file_path, "wb") as buffer:
        buffer.write(content)

    document = Document(
        filename=stored_filename,
        original_filename=file.filename or stored_filename,
        file_size=len(content),
        file_type=file.content_type or "application/octet-stream",
        status="uploaded",
        city=city,
        country=country,
        description=description,
        uploader_id=current_user.id,
        file_path=str(file_path),
    )

    session.add(document)
    session.commit()
    session.refresh(document)

    return {
        "message": "Document uploaded successfully",
        "document_id": document.id,
        "filename": document.original_filename,
        "size": document.file_size,
        "status": document.status,
    }
@router.get("/")
def get_my_documents(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    documents = session.query(Document).where(
        Document.uploader_id == current_user.id
    ).all()

    return documents
@router.get("/{document_id}")
def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    document = session.get(Document, document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    if document.uploader_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to access this document",
        )

    return document