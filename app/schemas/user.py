from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.user import RoleEnum


class UsuarioCriar(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    email: EmailStr
    senha: str = Field(min_length=8)

    @field_validator("senha")
    @classmethod
    def senha_cabe_no_bcrypt(cls, valor: str) -> str:
        if len(valor.encode("utf-8")) > 72:
            raise ValueError("Senha longa demais (máximo de 72 bytes).")
        return valor


class UsuarioLogin(BaseModel):
    email: EmailStr
    senha: str


class UsuarioLer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    email: EmailStr
    perfil: RoleEnum
    ativo: bool | None = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"