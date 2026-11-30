from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import HASH_FALSO, criar_token, gerar_hash, verificar_senha
from app.database.database import get_db
from app.models.user import RoleEnum, User
from app.schemas.user import Token, UsuarioCriar, UsuarioLer, UsuarioLogin

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/cadastro", response_model=UsuarioLer, status_code=status.HTTP_201_CREATED)
def cadastrar(dados: UsuarioCriar, db: Session = Depends(get_db)):
    email = dados.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="E-mail já cadastrado.")

    usuario = User(
        nome=dados.nome.strip(),
        email=email,
        senha_hash=gerar_hash(dados.senha),
        perfil=RoleEnum.PUBLICO,
    )
    db.add(usuario)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="E-mail já cadastrado.")
    db.refresh(usuario)
    return usuario


@router.post("/login", response_model=Token)
def login(dados: UsuarioLogin, db: Session = Depends(get_db)):
    usuario = db.scalar(select(User).where(User.email == dados.email.lower()))
    hash_alvo = usuario.senha_hash if usuario else HASH_FALSO
    senha_ok = verificar_senha(dados.senha, hash_alvo)

    if not usuario or not senha_ok or not usuario.ativo:
        raise HTTPException(status_code=401, detail="Credenciais inválidas.")

    return Token(access_token=criar_token(usuario.id))