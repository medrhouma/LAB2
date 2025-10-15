# models.py

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Index
from sqlalchemy.sql import func
from datetime import datetime
from typing import Dict, Optional
from database import Base


class ProductDB(Base):
    """
    Modèle SQLAlchemy pour la table 'products'.
    
    Attributes:
        id: Identifiant unique auto-incrémenté
        name: Nom du produit (indexé pour recherche rapide)
        price: Prix du produit
        description: Description optionnelle du produit
        created_at: Date et heure de création (auto-généré)
        updated_at: Date et heure de dernière modification (auto-mis à jour)
    """
    
    __tablename__ = "products"
    
    # Colonnes
    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True,
        comment="Identifiant unique du produit"
    )
    
    name = Column(
        String(255),
        nullable=False,
        index=True,
        comment="Nom du produit"
    )
    
    price = Column(
        Float,
        nullable=False,
        comment="Prix du produit en euros"
    )
    
    description = Column(
        Text,
        nullable=True,
        comment="Description détaillée du produit"
    )
    
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="Date et heure de création"
    )
    
    updated_at = Column(
        DateTime(timezone=True),
        onupdate=func.now(),
        nullable=True,
        comment="Date et heure de dernière modification"
    )
    
    # Index composé pour recherche par nom et prix
    __table_args__ = (
        Index('ix_products_name_price', 'name', 'price'),
    )
    
    def __repr__(self) -> str:
        """Représentation textuelle du produit."""
        return f"<Product(id={self.id}, name='{self.name}', price={self.price})>"
    
    def __str__(self) -> str:
        """Conversion en chaîne lisible."""
        return f"{self.name} - {self.price}€"
    
    def to_dict(self) -> Dict:
        """
        Convertit l'objet Product en dictionnaire.
        
        Returns:
            Dict: Dictionnaire contenant tous les champs du produit
        """
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
    
    def to_dict_simple(self) -> Dict:
        """
        Convertit en dictionnaire simplifié (sans timestamps).
        
        Returns:
            Dict: Dictionnaire avec id, name, price, description uniquement
        """
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "description": self.description,
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ProductDB':
        """
        Crée un objet Product à partir d'un dictionnaire.
        
        Args:
            data: Dictionnaire contenant les données du produit
            
        Returns:
            ProductDB: Nouvelle instance de Product
        """
        return cls(
            name=data.get("name"),
            price=data.get("price"),
            description=data.get("description")
        )
    
    def update_from_dict(self, data: Dict) -> None:
        """
        Met à jour les champs du produit depuis un dictionnaire.
        
        Args:
            data: Dictionnaire contenant les champs à mettre à jour
        """
        if "name" in data and data["name"] is not None:
            self.name = data["name"]
        if "price" in data and data["price"] is not None:
            self.price = data["price"]
        if "description" in data:
            self.description = data["description"]


# Fonction utilitaire pour créer un produit
def create_product(name: str, price: float, description: Optional[str] = None) -> ProductDB:
    """
    Fonction helper pour créer un nouveau produit.
    
    Args:
        name: Nom du produit
        price: Prix du produit
        description: Description optionnelle
        
    Returns:
        ProductDB: Nouvelle instance de Product
    """
    return ProductDB(
        name=name,
        price=price,
        description=description
    )