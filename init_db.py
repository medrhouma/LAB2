# init_db.py

import sys
from pathlib import Path

# Ajouter le répertoire du projet au path
sys.path.append(str(Path(__file__).parent))

from database import engine, SessionLocal, Base, test_connection
from models import ProductDB
import logging

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def init_database():
    """
    Initialise la base de données PostgreSQL et ajoute des données de test.
    """
    print("=" * 80)
    print("🚀 INITIALISATION DE LA BASE DE DONNÉES POSTGRESQL")
    print("=" * 80)
    print(f"👤 Utilisateur: medrhoumadoner")
    print(f"📅 Date: 2025-10-15 10:41:47 UTC")
    print()
    
    # Test de connexion
    print("🔍 Test de connexion à PostgreSQL...")
    if not test_connection():
        print("❌ ERREUR: Impossible de se connecter à la base de données!")
        print("   Vérifiez que:")
        print("   1. PostgreSQL est démarré")
        print("   2. L'utilisateur 'medrhoumadoner' existe")
        print("   3. La base de données 'product_catalog' existe")
        print("   4. Le fichier .env contient les bonnes informations")
        return False
    
    print("✅ Connexion réussie!")
    print()
    
    # Créer les tables
    print("📊 Création des tables...")
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Tables créées avec succès!")
    except Exception as e:
        print(f"❌ Erreur lors de la création des tables: {e}")
        return False
    
    print()
    
    # Ajouter des produits de test
    print("📦 Ajout des produits de test...")
    db = SessionLocal()
    
    try:
        # Vérifier si des produits existent déjà
        existing_count = db.query(ProductDB).count()
        
        if existing_count > 0:
            print(f"ℹ️  La base de données contient déjà {existing_count} produit(s).")
            response = input("   Voulez-vous réinitialiser les données? (oui/non): ")
            
            if response.lower() in ['oui', 'o', 'yes', 'y']:
                print("🗑️  Suppression des produits existants...")
                db.query(ProductDB).delete()
                db.commit()
                print("✅ Produits supprimés!")
            else:
                print("ℹ️  Conservation des données existantes.")
                db.close()
                print()
                print("=" * 80)
                print("✅ INITIALISATION TERMINÉE")
                print("=" * 80)
                return True
        
        # Produits de test à ajouter
        initial_products = [
            ProductDB(
                name="Laptop Gaming ASUS ROG",
                price=1299.99,
                description="Ordinateur portable haute performance avec RTX 4060, 16Go RAM, SSD 1To"
            ),
            ProductDB(
                name="Souris Sans Fil Logitech MX Master 3",
                price=99.99,
                description="Souris ergonomique sans fil avec capteur haute précision et batterie longue durée"
            ),
            ProductDB(
                name="Clavier Mécanique Corsair K95",
                price=179.99,
                description="Clavier mécanique RGB avec switchs Cherry MX, repose-poignet et touches macro"
            ),
            ProductDB(
                name="Écran 4K Dell UltraSharp 27\"",
                price=549.99,
                description="Moniteur professionnel 4K UHD, 99% sRGB, port USB-C avec PowerDelivery"
            ),
            ProductDB(
                name="Casque Audio Sony WH-1000XM5",
                price=399.99,
                description="Casque sans fil à réduction de bruit active, autonomie 30h, son Hi-Res"
            ),
            ProductDB(
                name="Webcam Logitech Brio 4K",
                price=199.99,
                description="Webcam 4K Ultra HD avec autofocus, HDR et champ de vision ajustable"
            ),
            ProductDB(
                name="Hub USB-C Anker 7-en-1",
                price=79.99,
                description="Adaptateur USB-C avec HDMI 4K, USB 3.0, lecteur SD/microSD et port Ethernet"
            ),
            ProductDB(
                name="Tapis de Souris XL RGB",
                price=39.99,
                description="Tapis de souris XXL avec éclairage RGB personnalisable, surface micro-texturée"
            ),
            ProductDB(
                name="Microphone Blue Yeti",
                price=129.99,
                description="Microphone USB professionnel avec 4 modes de capture, support ajustable"
            ),
            ProductDB(
                name="Disque Dur Externe 2To Seagate",
                price=89.99,
                description="Disque dur externe USB 3.0, compact et portable, sauvegarde automatique"
            ),
        ]
        
        # Ajouter les produits
        for product in initial_products:
            db.add(product)
            print(f"   ➕ {product.name} - {product.price}€")
        
        db.commit()
        
        # Compter les produits ajoutés
        total_products = db.query(ProductDB).count()
        
        print()
        print(f"✅ {total_products} produits ajoutés avec succès!")
        
        # Afficher un résumé
        print()
        print("📊 RÉSUMÉ DU CATALOGUE:")
        print("-" * 80)
        
        products = db.query(ProductDB).all()
        for product in products:
            print(f"   ID: {product.id:3d} | {product.name:40s} | {product.price:8.2f}€")
        
        prices = [p.price for p in products]
        print("-" * 80)
        print(f"   Total: {len(products)} produits")
        print(f"   Prix moyen: {sum(prices)/len(prices):.2f}€")
        print(f"   Prix min: {min(prices):.2f}€")
        print(f"   Prix max: {max(prices):.2f}€")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        db.rollback()
        return False
        
    finally:
        db.close()
    
    print()
    print("=" * 80)
    print("✅ INITIALISATION TERMINÉE AVEC SUCCÈS!")
    print("=" * 80)
    print()
    print("🎯 PROCHAINES ÉTAPES:")
    print("   1. Démarrez l'API: uvicorn main:app --reload")
    print("   2. Démarrez le serveur MCP: python mcp_server.py")
    print("   3. Redémarrez Claude Desktop")
    print("   4. Accédez à la documentation: http://localhost:8000/docs")
    print()
    
    return True


if __name__ == "__main__":
    success = init_database()
    sys.exit(0 if success else 1)