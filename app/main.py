import os
from functools import lru_cache
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

from app.llm import GeminiClient

app = FastAPI(
    title="Mini Catalog API",
    description=(
        "Piccola API educativa per mostrare ai ragazzi cosa significa esporre "
        "dati e operazioni tramite HTTP."
    ),
    version="1.0.0",
)


class Item(BaseModel):
    id: int = Field(..., ge=0, description="Identificativo numerico")
    name: str = Field(..., min_length=1, description="Nome dell'oggetto")
    description: Optional[str] = Field(None, description="Descrizione breve")


class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1)
    description: Optional[str] = None


class ItemUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1)
    description: Optional[str] = None


class AIAnswer(BaseModel):
    question: str
    answer: str
    model: str


# archivio in memoria solo per la demo
catalog: List[Item] = [
    Item(id=0, name="Matita", description="Perfetta per prendere appunti."),
    Item(id=1, name="Quaderno", description="Per tracciare le idee."),
]


@lru_cache(maxsize=1)
def _cached_gemini_client(model_name: str) -> GeminiClient:
    return GeminiClient(model_name=model_name)


def get_gemini_client() -> GeminiClient:
    if not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail="Imposta la variabile GEMINI_API_KEY per usare l'endpoint AI.",
        )
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    return _cached_gemini_client(model_name)


@app.get("/")
async def root():
    """Introduce il concetto di API agli studenti."""
    return {
        "message": "Benvenuti nella Mini Catalog API",
        "what_is_an_api": (
            "Una API (Application Programming Interface) è come un menù: "
            "indica quali operazioni sono disponibili e come richiederle via HTTP."
        ),
        "next_steps": [
            "Vai su /docs per esplorare e provare gli endpoint",
            "Usa gli esempi per creare, leggere, aggiornare e cancellare oggetti",
        ],
    }


@app.get("/items", response_model=List[Item])
async def list_items():
    return catalog


@app.get("/items/{item_id}", response_model=Item)
async def get_item(item_id: int):
    for item in catalog:
        if item.id == item_id:
            return item
    raise HTTPException(status_code=404, detail="Oggetto non trovato")


@app.post("/items", response_model=Item, status_code=201)
async def create_item(payload: ItemCreate):
    new_id = catalog[-1].id + 1 if catalog else 0
    item = Item(id=new_id, **payload.model_dump())
    catalog.append(item)
    return item


@app.put("/items/{item_id}", response_model=Item)
async def update_item(item_id: int, payload: ItemUpdate):
    for index, item in enumerate(catalog):
        if item.id == item_id:
            updated = item.model_copy(update=payload.model_dump(exclude_unset=True))
            catalog[index] = updated
            return updated
    raise HTTPException(status_code=404, detail="Oggetto non trovato")


@app.delete("/items/{item_id}", status_code=204)
async def delete_item(item_id: int):
    for index, item in enumerate(catalog):
        if item.id == item_id:
            catalog.pop(index)
            return
    raise HTTPException(status_code=404, detail="Oggetto non trovato")


@app.get("/ai/answer", response_model=AIAnswer)
async def ask_gemini(
    question: str = Query(
        ...,
        min_length=3,
        description="Domanda testuale da inoltrare a Gemini",
    ),
    client: GeminiClient = Depends(get_gemini_client),
):
    try:
        answer = await run_in_threadpool(client.ask, question)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return AIAnswer(question=question, answer=answer, model=client.model_name)
