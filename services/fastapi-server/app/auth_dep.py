# app/auth_dep.py
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app_config import settings
from jwt_utils import JWTValidator

security = HTTPBearer()
_validator = JWTValidator(settings.SECRET_KEY)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    if not _validator.validate_token(token):
        raise HTTPException(status_code=401, detail="Invalid token")
    email = _validator.extract_email(token)
    role = _validator.extract_role(token)
    if not email:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    return {"email": email, "role": role.value if role else None}
