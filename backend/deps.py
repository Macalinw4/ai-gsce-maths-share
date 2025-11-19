from fastapi import Depends, Header, HTTPException, status
from sqlmodel import Session

from backend.database import get_session          # <- use the one from database.py
from backend.models import User

def get_current_user(
    session: Session = Depends(get_session),
    x_user_id: int | None = Header(default=None, alias="X-User-Id"),
) -> User:
    """
    DEV-ONLY auth: read the user id from X-User-Id header, load from DB.
    """
    if x_user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-User-Id header",
        )

    # simpler and faster than a select(...)
    user = session.get(User, x_user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user",
        )

    return user