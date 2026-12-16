from fastapi import APIRouter, Depends, HTTPException, status

from ..deps import get_current_user
from ..models import User
from ..schemas import BarcodeRequest
from ..services.barcode import BarcodeLookupError, lookup_barcode

router = APIRouter(prefix="/barcode", tags=["barcode"])


@router.post("/scan")
def scan_barcode(payload: BarcodeRequest, user: User = Depends(get_current_user)):
    try:
        product = lookup_barcode(payload.barcode)
    except BarcodeLookupError:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, "Product database is not reachable")
    if product is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Product not found for this barcode")
    return product
