import uuid
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.models.base import get_db
from app.models.models import Users, Document
from app.dependencies.dependency import get_current_user
from app.s3 import upload_photo,get_document_upload_url,get_document_download_url,delete_documents

router=APIRouter(prefix="/upload",tags=["upload"])

@router.post("/photo")
async def upload_profile_photo(
    file: UploadFile = File(...),
    current_user: Users = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    file_bytes = await file.read()
    s3_key, photo_url = upload_photo(str(current_user.id), file_bytes, file.filename or "photo.jpg")
    current_user.picture_key = s3_key
    db.add(current_user)
    db.commit()
    return {"photo_url": photo_url, "s3_key": s3_key}

class DocumentUrlRequest(BaseModel):
    filename: str
    


@router.post("/document/url")
def document_upload_url(
    body: DocumentUrlRequest,
    current_user: Users = Depends(get_current_user),
):
    upload_url, s3_key = get_document_upload_url(str(current_user.id), body.filename)
    return {"upload_url": upload_url, "s3_key": s3_key}


class DocumentConfirm(BaseModel):
    s3_key: str
    filename: str

@router.post("/document/confirm")
def document_confirm(
    body: DocumentConfirm,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user),
):
    doc = Document(
        user_id=current_user.id,
        s3_key=body.s3_key,
        filename=body.filename,
    )
    db.add(doc)
    db.commit()
    return {"message": "Document saved", "document_id": str(doc.id)}


@router.get("/documents")
def list_documents(
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user),
):
    docs = db.query(Document).filter(Document.user_id == current_user.id).all()
    return [{"id": str(doc.id), "filename": doc.filename} for doc in docs]


@router.get("/document/{doc_id}/url")
def document_download_url(
    doc_id: str,
    db: Session = Depends(get_db),
    current_user: Users = Depends(get_current_user),
):
    try:
        doc_uuid = uuid.UUID(doc_id)
    except ValueError:
        raise HTTPException(400, "Invalid document ID")
    doc = db.query(Document).filter(
        Document.id == doc_uuid,
        Document.user_id == current_user.id,
    ).first()
    if not doc:
        raise HTTPException(404, "Document not found")
    return {"download_url": get_document_download_url(doc.s3_key)}



@router.delete("/document/{doc_id}") 
def delete_document(
    doc_id:str,
    db:Session =Depends(get_db),
    current_user: Users=Depends(get_current_user)
):
    try:
        doc__uuid=uuid.UUID(doc_id)
    
    except ValueError:
        raise HTTPException(400, "Invalid document ID")

    doc= db.query(Document).filter(
        Document.id==doc__uuid,
        Document.user_id==current_user.id
    ).first()

    if not doc:
        raise HTTPException(404, "Document not found")
    
    delete_documents(doc.s3_key)
    db.delete(doc)
    db.commit()
    return {"message": "Document deleted"}




    



    
