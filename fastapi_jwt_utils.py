# FastAPI용 JWT 유틸리티
# Spring Boot에서 생성한 JWT 토큰을 FastAPI에서 검증하기 위한 로직

import jwt
import os
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from enum import Enum

class Role(Enum):
    USER = "USER"
    ADMIN = "ADMIN"

class JWTValidator:
    def __init__(self, secret_key: str):
        """
        Spring Boot와 동일한 SECRET_KEY를 사용하여 JWT 검증기 초기화

        Args:
            secret_key: Spring Boot application.yml의 spring.jwt.secret과 동일한 값
        """
        self.secret_key = secret_key
        self.algorithm = "HS256"  # Spring Boot JwtProvider와 동일한 알고리즘

    def validate_token(self, token: str) -> bool:
        """
        JWT 토큰의 유효성을 검증

        Args:
            token: Bearer 토큰에서 추출한 JWT 문자열

        Returns:
            bool: 토큰이 유효하면 True, 그렇지 않으면 False
        """
        try:
            jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )
            return True
        except jwt.ExpiredSignatureError:
            print("토큰이 만료되었습니다.")
            return False
        except jwt.InvalidTokenError:
            print("유효하지 않은 토큰입니다.")
            return False
        except Exception as e:
            print(f"토큰 검증 중 오류 발생: {e}")
            return False

    def extract_email(self, token: str) -> Optional[str]:
        """
        JWT 토큰에서 이메일(subject) 추출

        Args:
            token: 검증된 JWT 토큰

        Returns:
            Optional[str]: 토큰의 subject(이메일), 실패시 None
        """
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )
            return payload.get("sub")  # Spring에서 subject로 이메일 저장
        except Exception as e:
            print(f"이메일 추출 중 오류 발생: {e}")
            return None

    def extract_role(self, token: str) -> Optional[Role]:
        """
        JWT 토큰에서 역할 정보 추출

        Args:
            token: 검증된 JWT 토큰

        Returns:
            Optional[Role]: 사용자 역할, 실패시 None
        """
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )
            role_str = payload.get("role")
            if role_str:
                return Role(role_str)
            return None
        except Exception as e:
            print(f"역할 추출 중 오류 발생: {e}")
            return None

    def extract_all_claims(self, token: str) -> Optional[Dict[str, Any]]:
        """
        JWT 토큰에서 모든 클레임 정보 추출

        Args:
            token: 검증된 JWT 토큰

        Returns:
            Optional[Dict]: 모든 클레임 정보, 실패시 None
        """
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )
            return payload
        except Exception as e:
            print(f"클레임 추출 중 오류 발생: {e}")
            return None

def extract_bearer_token(authorization_header: str) -> Optional[str]:
    """
    Authorization 헤더에서 Bearer 토큰 추출

    Args:
        authorization_header: "Bearer {token}" 형식의 헤더 값

    Returns:
        Optional[str]: 추출된 토큰, 실패시 None
    """
    if not authorization_header:
        return None

    if not authorization_header.startswith("Bearer "):
        return None

    return authorization_header[7:]  # "Bearer " 이후의 토큰 부분

# 사용 예시
if __name__ == "__main__":
    # Spring Boot와 동일한 SECRET_KEY 사용
    SECRET_KEY = "M8l7MhUQKFNq/YqmbxTEub24lAdshDImzyNzJC0TEOdCgFgcrUZB869nl3f1pyzEokpBFkjpskYAk1EM0uMsyA=="

    jwt_validator = JWTValidator(SECRET_KEY)

    # 예시 사용법
    sample_token = "your_jwt_token_here"

    if jwt_validator.validate_token(sample_token):
        email = jwt_validator.extract_email(sample_token)
        role = jwt_validator.extract_role(sample_token)
        print(f"인증된 사용자: {email}, 역할: {role}")
    else:
        print("토큰이 유효하지 않습니다.")
