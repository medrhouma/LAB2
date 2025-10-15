# main.py

from fastapi import FastAPI, HTTPException, Depends, Query, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
import logging

from database import get_db, engine, Base, test_connection
from models import ProductDB

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Créer les tables au démarrage
try:
    Base.metadata.create_all(bind=engine)
    logger.info("✅ Database tables created/verified")
except Exception as e:
    logger.error(f"❌ Failed to create tables: {e}")

# Initialize FastAPI app
app = FastAPI(
    title="Product Catalog API",
    description="API REST pour gérer un catalogue de produits avec PostgreSQL",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En production, spécifiez les domaines autorisés
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Modèles Pydantic ====================

class ProductBase(BaseModel):
    """Modèle de base pour les produits."""
    name: str = Field(..., min_length=1, max_length=255, description="Nom du produit")
    price: float = Field(..., gt=0, description="Prix du produit (doit être > 0)")
    description: Optional[str] = Field(None, max_length=500, description="Description du produit")
    
    @validator('price')
    def validate_price(cls, v):
        if v <= 0:
            raise ValueError('Le prix doit être supérieur à 0')
        return round(v, 2)


class ProductCreate(ProductBase):
    """Modèle pour créer un produit."""
    pass


class ProductUpdate(BaseModel):
    """Modèle pour mettre à jour un produit (tous les champs optionnels)."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    price: Optional[float] = Field(None, gt=0)
    description: Optional[str] = Field(None, max_length=500)
    
    @validator('price')
    def validate_price(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Le prix doit être supérieur à 0')
        return round(v, 2) if v is not None else v


class Product(ProductBase):
    """Modèle complet d'un produit avec ID."""
    id: int
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    
    class Config:
        from_attributes = True


class ProductList(BaseModel):
    """Réponse pour liste de produits."""
    total: int
    products: List[Product]


class MessageResponse(BaseModel):
    """Réponse générique avec message."""
    message: str
    details: Optional[dict] = None


# ==================== Endpoints ====================

@app.get("/", response_model=MessageResponse)
async def root(db: Session = Depends(get_db)):
    """
    Endpoint racine avec informations sur l'API.
    """
    total_products = db.query(ProductDB).count()
    connection_ok = test_connection()
    
    return MessageResponse(
        message="Bienvenue sur l'API Product Catalog (PostgreSQL)",
        details={
            "version": "1.0.0",
            "database": "PostgreSQL",
            "user": "medrhoumadoner",
            "connection_status": "✅ Connected" if connection_ok else "❌ Disconnected",
            "total_products": total_products,
            "documentation": "/docs",
            "alternative_docs": "/redoc"
        }
    )


@app.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """Vérification de l'état de santé de l'API."""
    try:
        db.execute("SELECT 1")
        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": "2025-10-15 10:41:47"
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service unavailable"
        )


@app.get("/products", response_model=ProductList)
async def list_products(
    skip: int = Query(0, ge=0, description="Nombre de produits à ignorer"),
    limit: int = Query(100, ge=1, le=1000, description="Nombre maximum de produits à retourner"),
    db: Session = Depends(get_db)
):
    """
    Récupérer la liste de tous les produits avec pagination.
    """
    try:
        total = db.query(ProductDB).count()
        products = db.query(ProductDB).offset(skip).limit(limit).all()
        
        return ProductList(
            total=total,
            products=[Product.from_orm(p) for p in products]
        )
    except Exception as e:
        logger.error(f"Error listing products: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la récupération des produits"
        )


@app.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: int, db: Session = Depends(get_db)):
    """
    Récupérer un produit spécifique par son ID.
    """
    product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produit avec l'ID {product_id} introuvable"
        )
    
    return Product.from_orm(product)


@app.post("/products", response_model=Product, status_code=status.HTTP_201_CREATED)
async def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    """
    Créer un nouveau produit dans le catalogue.
    """
    try:
        new_product = ProductDB(
            name=product.name,
            price=product.price,
            description=product.description
        )
        
        db.add(new_product)
        db.commit()
        db.refresh(new_product)
        
        logger.info(f"✅ Product created: {new_product.id} - {new_product.name}")
        return Product.from_orm(new_product)
        
    except Exception as e:
        db.rollback()
        logger.error(f"❌ Error creating product: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la création du produit"
        )


@app.put("/products/{product_id}", response_model=Product)
async def update_product(
    product_id: int,
    product_update: ProductUpdate,
    db: Session = Depends(get_db)
):
    """
    Mettre à jour un produit existant par son ID.
    """
    product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produit avec l'ID {product_id} introuvable"
        )
    
    try:
        # Mettre à jour uniquement les champs fournis
        update_data = product_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(product, field, value)
        
        db.commit()
        db.refresh(product)
        
        logger.info(f"✅ Product updated: {product_id}")
        return Product.from_orm(product)
        
    except Exception as e:
        db.rollback()
        logger.error(f"❌ Error updating product: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la mise à jour du produit"
        )


@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: int, db: Session = Depends(get_db)):
    """
    Supprimer un produit par son ID.
    """
    product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produit avec l'ID {product_id} introuvable"
        )
    
    try:
        product_name = product.name
        db.delete(product)
        db.commit()
        
        logger.info(f"✅ Product deleted: {product_id} - {product_name}")
        return
        
    except Exception as e:
        db.rollback()
        logger.error(f"❌ Error deleting product: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la suppression du produit"
        )


@app.get("/products/search/by-name", response_model=List[Product])
async def search_products(
    query: str = Query(..., min_length=1, description="Terme de recherche"),
    db: Session = Depends(get_db)
):
    """
    Rechercher des produits par nom (insensible à la casse).
    """
    try:
        products = db.query(ProductDB).filter(
            ProductDB.name.ilike(f"%{query}%")
        ).all()
        
        if not products:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Aucun produit trouvé pour '{query}'"
            )
        
        return [Product.from_orm(p) for p in products]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error searching products: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la recherche"
        )


@app.get("/products/filter/by-price", response_model=List[Product])
async def filter_by_price(
    min_price: float = Query(0, ge=0, description="Prix minimum"),
    max_price: float = Query(999999, ge=0, description="Prix maximum"),
    db: Session = Depends(get_db)
):
    """
    Filtrer les produits par gamme de prix.
    """
    try:
        products = db.query(ProductDB).filter(
            and_(
                ProductDB.price >= min_price,
                ProductDB.price <= max_price
            )
        ).all()
        
        return [Product.from_orm(p) for p in products]
        
    except Exception as e:
        logger.error(f"❌ Error filtering products: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors du filtrage"
        )


@app.get("/stats", response_model=dict)
async def get_stats(db: Session = Depends(get_db)):
    """
    Obtenir des statistiques sur le catalogue.
    """
    try:
        products = db.query(ProductDB).all()
        
        if not products:
            return {
                "total_products": 0,
                "message": "Le catalogue est vide"
            }
        
        prices = [p.price for p in products]
        
        return {
            "total_products": len(products),
            "min_price": min(prices),
            "max_price": max(prices),
            "average_price": round(sum(prices) / len(prices), 2),
            "products_with_description": sum(1 for p in products if p.description),
            "products_without_description": sum(1 for p in products if not p.description)
        }
        
    except Exception as e:
        logger.error(f"❌ Error getting stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors du calcul des statistiques"
        )


# Event handlers
@app.on_event("startup")
async def startup_event():
    """Actions au démarrage de l'application."""
    logger.info("🚀 Starting Product Catalog API...")
    logger.info(f"👤 Database user: medrhoumadoner")
    if test_connection():
        logger.info("✅ Database connection successful")
    else:
        logger.error("❌ Database connection failed")


@app.on_event("shutdown")
async def shutdown_event():
    """Actions à l'arrêt de l'application."""
    logger.info("🛑 Shutting down Product Catalog API...")