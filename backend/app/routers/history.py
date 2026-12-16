from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import Scan, ScanItem, User
from ..schemas import NoteUpdate, ScanOut
from ..serializers import scan_out

router = APIRouter(prefix="/history", tags=["history"])


@router.get("", response_model=list[ScanOut])
def list_history(
    q: str = "",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Scan).filter(Scan.user_id == user.id)
    term = q.strip()
    if term:
        like = f"%{term}%"
        matching_scans = select(ScanItem.scan_id).where(ScanItem.name.ilike(like))
        query = query.filter(or_(Scan.note.ilike(like), Scan.id.in_(matching_scans)))
    scans = query.order_by(Scan.created_at.desc(), Scan.id.desc()).all()
    return [scan_out(s) for s in scans]


@router.patch("/{scan_id}", response_model=ScanOut)
def update_note(
    scan_id: int,
    payload: NoteUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scan = db.get(Scan, scan_id)
    if scan is None or scan.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Scan not found")
    scan.note = payload.note
    db.commit()
    db.refresh(scan)
    return scan_out(scan)


@router.delete("/{scan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_history_item(
    scan_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scan = db.get(Scan, scan_id)
    if scan is None or scan.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Scan not found")
    db.delete(scan)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
