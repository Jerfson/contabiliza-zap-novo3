"""Pydantic schemas for authentication."""

from __future__ import annotations

from pydantic import BaseModel


class AuthCredentials(BaseModel):
    username: str = ""
    password: str = ""


class ChangePasswordRequest(BaseModel):
    currentPassword: str = ""
    newPassword: str = ""
