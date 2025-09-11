from sqlalchemy.orm import Session
from sqlalchemy import or_
import models

def crear_autor(db: Session, autor):
    db_autor = models.Autor(**autor.dict())
    db.add(db_autor)
    db.commit()
    db.refresh(db_autor)
    return db_autor

def obtener_autores(db: Session):
    return db.query(models.Autor).all()

def obtener_autor_con_libros(db: Session, autor_id: int):
    return db.query(models.Autor).filter(models.Autor.id == autor_id).first()

def crear_libro(db: Session, libro):
    db_libro = models.Libro(**libro.dict())
    db.add(db_libro)
    db.commit()
    db.refresh(db_libro)
    return db_libro

def obtener_libros(db: Session):
    return db.query(models.Libro).all()

def buscar_libros_por_titulo(db: Session, busqueda: str):
    return db.query(models.Libro).filter(models.Libro.titulo.contains(busqueda)).all()

def buscar_libros_por_autor(db: Session, nombre_autor: str):
    return db.query(models.Libro).join(models.Autor).filter(models.Autor.nombre.contains(nombre_autor)).all()

def obtener_libros_por_precio(db: Session, precio_min: float, precio_max: float):
    return db.query(models.Libro).filter(models.Libro.precio >= precio_min, models.Libro.precio <= precio_max).all()
