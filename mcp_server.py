# mcp_server.py
"""
Serveur MCP (Model Context Protocol) pour Claude Desktop.
Permet à Claude d'interagir avec la base de données PostgreSQL du catalogue de produits.
"""

import sys
from pathlib import Path
from typing import List, Optional, Dict
import logging

# Ajouter le répertoire parent au path Python
sys.path.append(str(Path(__file__).parent))

from fastmcp import FastMCP
from database import get_db_session
from models import ProductDB
from sqlalchemy import and_

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialiser FastMCP
mcp = FastMCP(
    name="Product Catalog MCP Server"  # ✅ CORRIGÉ - Pas de 'description'
)

# ... reste du code ...

def safe_db_operation(operation_name: str):
    """
    Décorateur pour gérer les erreurs de base de données.
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            db = None
            try:
                db = get_db_session()
                result = func(db, *args, **kwargs)
                return result
            except Exception as e:
                logger.error(f"❌ Error in {operation_name}: {e}")
                return {
                    "error": f"Erreur lors de {operation_name}",
                    "details": str(e)
                }
            finally:
                if db:
                    db.close()
        return wrapper
    return decorator


# ==================== Outils MCP ====================

@mcp.tool()
def list_products() -> List[Dict]:
    """
    Liste tous les produits disponibles dans le catalogue PostgreSQL.
    
    Returns:
        Liste de tous les produits avec leurs détails complets (ID, nom, prix, description, timestamps)
    """
    db = get_db_session()
    try:
        products = db.query(ProductDB).all()
        result = [product.to_dict() for product in products]
        logger.info(f"✅ Listed {len(result)} products")
        return result
    except Exception as e:
        logger.error(f"❌ Error listing products: {e}")
        return {"error": f"Erreur lors de la liste des produits: {str(e)}"}
    finally:
        db.close()


@mcp.tool()
def get_product(product_id: int) -> Dict:
    """
    Récupère les détails d'un produit spécifique par son ID.
    
    Args:
        product_id: L'identifiant unique du produit
        
    Returns:
        Détails complets du produit ou message d'erreur si non trouvé
    """
    db = get_db_session()
    try:
        product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
        
        if product:
            logger.info(f"✅ Found product: {product_id}")
            return product.to_dict()
        
        logger.warning(f"⚠️ Product not found: {product_id}")
        return {"error": f"Produit avec l'ID {product_id} introuvable"}
        
    except Exception as e:
        logger.error(f"❌ Error getting product {product_id}: {e}")
        return {"error": f"Erreur lors de la récupération: {str(e)}"}
    finally:
        db.close()


@mcp.tool()
def add_product(name: str, price: float, description: Optional[str] = None) -> Dict:
    """
    Ajoute un nouveau produit au catalogue PostgreSQL.
    
    Args:
        name: Le nom du produit (obligatoire)
        price: Le prix du produit en euros (doit être > 0)
        description: Description optionnelle du produit
        
    Returns:
        Le produit nouvellement créé avec son ID assigné
    """
    db = get_db_session()
    try:
        # Validation
        if not name or len(name.strip()) == 0:
            return {"error": "Le nom du produit ne peut pas être vide"}
        
        if price <= 0:
            return {"error": "Le prix doit être supérieur à 0"}
        
        # Créer le nouveau produit
        new_product = ProductDB(
            name=name.strip(),
            price=round(price, 2),
            description=description.strip() if description else None
        )
        
        db.add(new_product)
        db.commit()
        db.refresh(new_product)
        
        logger.info(f"✅ Product added: {new_product.id} - {new_product.name}")
        
        return {
            "success": True,
            "message": f"Produit '{name}' ajouté avec succès",
            "product": new_product.to_dict()
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"❌ Error adding product: {e}")
        return {"error": f"Erreur lors de l'ajout du produit: {str(e)}"}
    finally:
        db.close()


@mcp.tool()
def update_product(
    product_id: int,
    name: Optional[str] = None,
    price: Optional[float] = None,
    description: Optional[str] = None
) -> Dict:
    """
    Met à jour les informations d'un produit existant.
    
    Args:
        product_id: L'identifiant unique du produit à mettre à jour
        name: Nouveau nom du produit (optionnel)
        price: Nouveau prix du produit (optionnel, doit être > 0)
        description: Nouvelle description (optionnel)
        
    Returns:
        Le produit mis à jour ou message d'erreur
    """
    db = get_db_session()
    try:
        product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
        
        if not product:
            logger.warning(f"⚠️ Product not found for update: {product_id}")
            return {"error": f"Produit avec l'ID {product_id} introuvable"}
        
        # Validation et mise à jour
        if name is not None:
            if len(name.strip()) == 0:
                return {"error": "Le nom ne peut pas être vide"}
            product.name = name.strip()
        
        if price is not None:
            if price <= 0:
                return {"error": "Le prix doit être supérieur à 0"}
            product.price = round(price, 2)
        
        if description is not None:
            product.description = description.strip() if description else None
        
        db.commit()
        db.refresh(product)
        
        logger.info(f"✅ Product updated: {product_id}")
        
        return {
            "success": True,
            "message": f"Produit {product_id} mis à jour avec succès",
            "product": product.to_dict()
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"❌ Error updating product {product_id}: {e}")
        return {"error": f"Erreur lors de la mise à jour: {str(e)}"}
    finally:
        db.close()


@mcp.tool()
def delete_product(product_id: int) -> Dict:
    """
    Supprime un produit du catalogue.
    
    Args:
        product_id: L'identifiant unique du produit à supprimer
        
    Returns:
        Message de succès ou d'erreur
    """
    db = get_db_session()
    try:
        product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
        
        if not product:
            logger.warning(f"⚠️ Product not found for deletion: {product_id}")
            return {"error": f"Produit avec l'ID {product_id} introuvable"}
        
        product_name = product.name
        db.delete(product)
        db.commit()
        
        logger.info(f"✅ Product deleted: {product_id} - {product_name}")
        
        return {
            "success": True,
            "message": f"Produit '{product_name}' (ID: {product_id}) supprimé avec succès"
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"❌ Error deleting product {product_id}: {e}")
        return {"error": f"Erreur lors de la suppression: {str(e)}"}
    finally:
        db.close()


@mcp.tool()
def search_products(query: str) -> Dict:
    """
    Recherche des produits par nom (insensible à la casse).
    
    Args:
        query: Terme de recherche à rechercher dans les noms de produits
        
    Returns:
        Liste des produits correspondants ou liste vide si aucun résultat
    """
    db = get_db_session()
    try:
        if not query or len(query.strip()) == 0:
            return {"error": "Le terme de recherche ne peut pas être vide"}
        
        products = db.query(ProductDB).filter(
            ProductDB.name.ilike(f"%{query.strip()}%")
        ).all()
        
        results = [product.to_dict() for product in products]
        
        logger.info(f"✅ Search '{query}': found {len(results)} products")
        
        if not results:
            return {
                "message": f"Aucun produit trouvé pour '{query}'",
                "results": []
            }
        
        return {
            "message": f"Trouvé {len(results)} produit(s) correspondant à '{query}'",
            "results": results
        }
        
    except Exception as e:
        logger.error(f"❌ Error searching products: {e}")
        return {"error": f"Erreur lors de la recherche: {str(e)}"}
    finally:
        db.close()


@mcp.tool()
def get_catalog_stats() -> Dict:
    """
    Obtient des statistiques complètes sur le catalogue de produits.
    
    Returns:
        Statistiques incluant nombre total, prix min/max/moyen, etc.
    """
    db = get_db_session()
    try:
        products = db.query(ProductDB).all()
        
        if not products:
            logger.info("ℹ️ Catalog is empty")
            return {
                "total_products": 0,
                "message": "Le catalogue est vide"
            }
        
        prices = [p.price for p in products]
        
        stats = {
            "total_products": len(products),
            "min_price": min(prices),
            "max_price": max(prices),
            "average_price": round(sum(prices) / len(prices), 2),
            "products_with_description": sum(1 for p in products if p.description),
            "products_without_description": sum(1 for p in products if not p.description),
            "database_user": "medrhoumadoner"
        }
        
        logger.info(f"✅ Stats calculated: {len(products)} products")
        return stats
        
    except Exception as e:
        logger.error(f"❌ Error getting stats: {e}")
        return {"error": f"Erreur lors du calcul des statistiques: {str(e)}"}
    finally:
        db.close()


@mcp.tool()
def filter_products_by_price(min_price: float = 0, max_price: float = 999999) -> Dict:
    """
    Filtre les produits par gamme de prix.
    
    Args:
        min_price: Prix minimum (inclus, par défaut 0)
        max_price: Prix maximum (inclus, par défaut 999999)
        
    Returns:
        Liste des produits dans la gamme de prix spécifiée
    """
    db = get_db_session()
    try:
        if min_price < 0:
            return {"error": "Le prix minimum ne peut pas être négatif"}
        
        if max_price < min_price:
            return {"error": "Le prix maximum doit être supérieur au prix minimum"}
        
        products = db.query(ProductDB).filter(
            and_(
                ProductDB.price >= min_price,
                ProductDB.price <= max_price
            )
        ).all()
        
        results = [product.to_dict() for product in products]
        
        logger.info(f"✅ Price filter [{min_price}-{max_price}]: found {len(results)} products")
        
        return {
            "message": f"Trouvé {len(results)} produit(s) entre {min_price}€ et {max_price}€",
            "min_price": min_price,
            "max_price": max_price,
            "results": results
        }
        
    except Exception as e:
        logger.error(f"❌ Error filtering by price: {e}")
        return {"error": f"Erreur lors du filtrage: {str(e)}"}
    finally:
        db.close()


@mcp.tool()
def get_expensive_products(limit: int = 5) -> Dict:
    """
    Récupère les produits les plus chers du catalogue.
    
    Args:
        limit: Nombre de produits à retourner (par défaut 5)
        
    Returns:
        Liste des produits les plus chers
    """
    db = get_db_session()
    try:
        if limit <= 0:
            return {"error": "La limite doit être supérieure à 0"}
        
        products = db.query(ProductDB).order_by(ProductDB.price.desc()).limit(limit).all()
        results = [product.to_dict() for product in products]
        
        logger.info(f"✅ Retrieved top {len(results)} expensive products")
        
        return {
            "message": f"Top {len(results)} produits les plus chers",
            "results": results
        }
        
    except Exception as e:
        logger.error(f"❌ Error getting expensive products: {e}")
        return {"error": f"Erreur: {str(e)}"}
    finally:
        db.close()


@mcp.tool()
def get_cheap_products(limit: int = 5) -> Dict:
    """
    Récupère les produits les moins chers du catalogue.
    
    Args:
        limit: Nombre de produits à retourner (par défaut 5)
        
    Returns:
        Liste des produits les moins chers
    """
    db = get_db_session()
    try:
        if limit <= 0:
            return {"error": "La limite doit être supérieure à 0"}
        
        products = db.query(ProductDB).order_by(ProductDB.price.asc()).limit(limit).all()
        results = [product.to_dict() for product in products]
        
        logger.info(f"✅ Retrieved top {len(results)} cheap products")
        
        return {
            "message": f"Top {len(results)} produits les moins chers",
            "results": results
        }
        
    except Exception as e:
        logger.error(f"❌ Error getting cheap products: {e}")
        return {"error": f"Erreur: {str(e)}"}
    finally:
        db.close()


# ==================== Point d'entrée ====================

if __name__ == "__main__":
    logger.info("🚀 Starting Product Catalog MCP Server...")
    logger.info("👤 Database user: medrhoumadoner")
    logger.info("📅 Current date: 2025-10-15 10:41:47 UTC")
    mcp.run()