from fastapi import APIRouter, HTTPException, status

app = APIRouter(
    prefix="v1/api",
    tags=['Ingestion']
)

