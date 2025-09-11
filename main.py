from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

import models, schemas, crud
from database import engine, get_db
from fastapi.middleware.cors import CORSMiddleware

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Tienda de Libros")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# AUTORES 

@app.post("/autores/", response_model=schemas.Autor)
def crear_autor(autor: schemas.AutorCreate, db: Session = Depends(get_db)):
    return crud.crear_autor(db=db, autor=autor)

@app.get("/autores/", response_model=List[schemas.Autor])
def listar_autores(db: Session = Depends(get_db)):
    return crud.obtener_autores(db)

@app.get("/autores/{autor_id}", response_model=schemas.AutorConLibros)
def obtener_autor_con_libros(autor_id: int, db: Session = Depends(get_db)):
    autor = crud.obtener_autor_con_libros(db, autor_id=autor_id)
    if not autor:
        raise HTTPException(status_code=404, detail="Autor no encontrado")
    return autor

# LIBROS 

@app.post("/libros/", response_model=schemas.LibroConAutor)
def crear_libro(libro: schemas.LibroCreate, db: Session = Depends(get_db)):
    return crud.crear_libro(db=db, libro=libro)

@app.get("/libros/", response_model=List[schemas.LibroConAutor])
def listar_libros(db: Session = Depends(get_db)):
    return crud.obtener_libros(db)

@app.get("/libros/buscar/")
def buscar_libros(
    titulo: Optional[str] = Query(None, description="Buscar por título"),
    autor: Optional[str] = Query(None, description="Buscar por autor"),
    precio_min: Optional[float] = Query(None, description="Precio mínimo"),
    precio_max: Optional[float] = Query(None, description="Precio máximo"),
    db: Session = Depends(get_db)
):
    if titulo:
        libros = crud.buscar_libros_por_titulo(db, titulo)
    elif autor:
        libros = crud.buscar_libros_por_autor(db, autor)
    elif precio_min is not None and precio_max is not None:
        libros = crud.obtener_libros_por_precio(db, precio_min, precio_max)
    else:
        libros = crud.obtener_libros(db)

    return {
        "libros": libros,
        "total": len(libros)
    }

@app.get("/estadisticas/")
def estadisticas_libros(db: Session = Depends(get_db)):
    total_libros = db.query(models.Libro).count()
    total_autores = db.query(models.Autor).count()

    if total_libros > 0:
        precios = [libro.precio for libro in db.query(models.Libro).all()]
        precio_promedio = sum(precios) / len(precios)
        precio_max = max(precios)
        precio_min = min(precios)
    else:
        precio_promedio = precio_max = precio_min = 0

    return {
        "total_libros": total_libros,
        "total_autores": total_autores,
        "precio_promedio": precio_promedio,
        "precio_mas_alto": precio_max,
        "precio_mas_bajo": precio_min
    }
