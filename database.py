# database.py
"""
Configuration de la base de données PostgreSQL avec SQLAlchemy.
Gère la connexion, les sessions et la base déclarative pour les modèles.
"""

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import declarative_base, sessionmaker, Session  # ✅ CORRIGÉ ICI
from sqlalchemy.pool import StaticPool
from dotenv import load_dotenv
import os
import logging

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Charger les variables d'environnement depuis .env
load_dotenv()

# Récupérer l'URL de la base de données
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://medrhoumadoner:password@localhost:5432/product_catalog"
)

logger.info(f"Database URL: {DATABASE_URL.split('@')[1] if '@' in DATABASE_URL else 'Not configured'}")

# Configuration du moteur SQLAlchemy
engine_config = {
    "echo": os.getenv("DEBUG", "True").lower() == "true",
    "pool_pre_ping": True,
    "pool_size": 10,
    "max_overflow": 20,
    "pool_recycle": 3600,
}

# Créer le moteur SQLAlchemy
try:
    engine = create_engine(DATABASE_URL, **engine_config)
    logger.info("✅ Database engine created successfully")
except Exception as e:
    logger.error(f"❌ Failed to create database engine: {e}")
    raise

# Créer une fabrique de sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base déclarative pour les modèles ORM
Base = declarative_base()  # ✅ Plus de warning maintenant

# ... reste du code ...


def get_db() -> Session:
    """
    Générateur de session de base de données pour FastAPI Dependency Injection.
    
    Usage dans FastAPI:
        @app.get("/items")
        def get_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    
    Yields:
        Session: Une session SQLAlchemy
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session error: {e}")
        db.rollback()
        raise
    finally:
        db.close()


def get_db_session() -> Session:
    """
    Créer une nouvelle session de base de données (pour utilisation directe).
    
    ⚠️ N'oubliez pas de fermer la session avec db.close() !
    
    Returns:
        Session: Une nouvelle session SQLAlchemy
    """
    return SessionLocal()


def init_db():
    """
    Initialise la base de données en créant toutes les tables.
    À appeler au démarrage de l'application ou via init_db.py
    """
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables created successfully")
    except Exception as e:
        logger.error(f"❌ Failed to create database tables: {e}")
        raise


def test_connection():
    """
    Teste la connexion à la base de données.
    
    Returns:
        bool: True si la connexion réussit, False sinon
    """
    try:
        with engine.connect() as connection:
            # ✅ CORRECTION: Utiliser text() pour exécuter du SQL brut
            connection.execute(text("SELECT 1"))
            logger.info("✅ Database connection test successful")
            return True
    except Exception as e:
        logger.error(f"❌ Database connection test failed: {e}")
        return False


# Event listeners pour le logging
@event.listens_for(engine, "connect")
def receive_connect(dbapi_conn, connection_record):
    """Log quand une nouvelle connexion est établie."""
    logger.debug("New database connection established")


@event.listens_for(engine, "checkout")
def receive_checkout(dbapi_conn, connection_record, connection_proxy):
    """Log quand une connexion est extraite du pool."""
    logger.debug("Connection checked out from pool")


if __name__ == "__main__":
    # Test de connexion lors de l'exécution directe
    print("Testing database connection...")
    if test_connection():
        print("✅ Connection successful!")
        print(f"Database: {DATABASE_URL.split('/')[-1]}")
    else:
        print("❌ Connection failed!")