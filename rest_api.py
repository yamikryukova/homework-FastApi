from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from uuid import uuid4

app = FastAPI()


class Advertisement(BaseModel):
    id: str
    title: str = Field(..., example="Заголовок: продажа автомобиля")
    description: str = Field(..., example="Описание: Автомобиль Ford Fusion 2006 г.в. в хорошем состоянии")
    price: float = Field(..., gt=0, example=15000)
    author: str = Field(..., example="Продавец:Иван Иванов")
    created_at: datetime


class CreateAdvertisement(BaseModel):
    title: str
    description: str
    price: float
    author: str


class UpdateAdvertisement(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    author: Optional[str] = None


DB: Dict[str, Advertisement] = {}


@app.post("/advertisement", response_model=Advertisement, status_code=201)
def create_ad(ad: CreateAdvertisement):
    ad_id = str(uuid4())
    ad_created = Advertisement(
        id=ad_id,
        title=ad.title,
        description=ad.description,
        price=ad.price,
        author=ad.author,
        created_at=datetime.utcnow()
    )
    DB[ad_id] = ad_created
    return ad_created


@app.get("/advertisement/{advertisement_id}", response_model=Advertisement)
def get_ad(advertisement_id: str):
    ad = DB.get(advertisement_id)
    if not ad:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    return ad


@app.patch("/advertisement/{advertisement_id}", response_model=Advertisement)
def update_ad(advertisement_id: str, ad_update: UpdateAdvertisement):
    ad = DB.get(advertisement_id)
    if not ad:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    ad_data = ad.dict()
    update_data = ad_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        if value is not None:
            ad_data[key] = value
    updated_ad = Advertisement(**ad_data)
    DB[advertisement_id] = updated_ad
    return updated_ad


@app.delete("/advertisement/{advertisement_id}", status_code=204)
def delete_ad(advertisement_id: str):
    if advertisement_id not in DB:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    del DB[advertisement_id]


@app.get("/advertisement", response_model=List[Advertisement])
def search_ads(
        title: Optional[str] = Query(None),
        description: Optional[str] = Query(None),
        price_min: Optional[float] = Query(None, ge=0),
        price_max: Optional[float] = Query(None, ge=0),
        author: Optional[str] = Query(None),
):
    results = []
    for ad in DB.values():
        if title and title.lower() not in ad.title.lower():
            continue
        if description and description.lower() not in ad.description.lower():
            continue
        if price_min is not None and ad.price < price_min:
            continue
        if price_max is not None and ad.price > price_max:
            continue
        if author and author.lower() != ad.author.lower():
            continue
        results.append(ad)
    return results
