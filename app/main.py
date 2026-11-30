from fastapi import FastAPI

from app.routes import auth

app = FastAPI(
    title="Plataforma SaaS para Associações",
    version="0.1.0",
    description="API RESTful para gestão, transparência e auditoria de ONGs.",
)

app.include_router(auth.router)