from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session

from database import SessionLocal, engine
import models
import schemas

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="CRUD Dasar", version="1.0")

# dependency

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
def startup_populate():
    # populate sample data if empty
    db = SessionLocal()
    try:
        count = db.query(models.Item).count()
        if count == 0:
            sample = [
                models.Item(name="Item 1", description="First item"),
                models.Item(name="Item 2", description="Second item"),
            ]
            db.add_all(sample)
            db.commit()
    finally:
        db.close()


@app.get("/items/", response_model=list[schemas.Item])
def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Retrieve a list of items (optional pagination)."""
    items = db.query(models.Item).offset(skip).limit(limit).all()
    return items


@app.get("/items/{item_id}", response_model=schemas.Item)
def read_item(item_id: int, db: Session = Depends(get_db)):
    """Retrieve a single item by its ID."""
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
