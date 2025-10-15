# 🛍️ Product Catalog API avec PostgreSQL

API REST complète pour gérer un catalogue de produits, utilisant FastAPI et PostgreSQL.

## 👤 Utilisateur

- **Nom d'utilisateur PostgreSQL**: `medrhoumadoner`
- **Base de données**: `product_catalog`
- **Date de création**: 2025-10-15

## 🚀 Installation

### 1. Prérequis

- Python 3.9+
- PostgreSQL 13+
- pip

### 2. Configuration PostgreSQL

```sql
-- Se connecter à PostgreSQL
psql -U postgres

-- Créer l'utilisateur
CREATE USER medrhoumadoner WITH PASSWORD 'votre_mot_de_passe';

-- Créer la base de données
CREATE DATABASE product_catalog OWNER medrhoumadoner;

-- Donner les privilèges
GRANT ALL PRIVILEGES ON DATABASE product_catalog TO medrhoumadoner;
```

### 3. Installation des dépendances

```powershell
# Créer l'environnement virtuel
python -m venv venv

# Activer l'environnement
.\venv\Scripts\Activate.ps1

# Installer les dépendances
pip install -r requirements.txt
```

### 4. Configuration

Créez le fichier `.env` :

```env
DATABASE_URL=postgresql://medrhoumadoner:votre_mot_de_passe@localhost:5432/product_catalog
```

### 5. Initialisation de la base de données

```powershell
python init_db.py
```

## 📡 Utilisation

### Démarrer l'API

```powershell
uvicorn main:app --reload --host localhost --port 8000
```

### Démarrer le serveur MCP

```powershell
python mcp_server.py
```

### Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔌 Configuration Claude Desktop

Fichier: `C:\Users\mohamed\AppData\Roaming\Claude\claude_desktop_config.json`

```json
{
    "mcpServers": {
        "product-catalog": {
            "command": "C:\\Users\\mohamed\\Desktop\\product-catalog-lab\\venv\\Scripts\\python.exe",
            "args": ["C:\\Users\\mohamed\\Desktop\\product-catalog-lab\\mcp_server.py"]
        }
    }
}
```

## 📚 Endpoints API

### Produits

- `GET /` - Informations sur l'API
- `GET /health` - État de santé
- `GET /products` - Liste tous les produits (avec pagination)
- `GET /products/{id}` - Récupère un produit par ID
- `POST /products` - Créer un nouveau produit
- `PUT /products/{id}` - Mettre à jour un produit
- `DELETE /products/{id}` - Supprimer un produit
- `GET /products/search/by-name?query=...` - Rechercher par nom
- `GET /products/filter/by-price?min_price=...&max_price=...` - Filtrer par prix
- `GET /stats` - Statistiques du catalogue

## 🛠️ Outils MCP (Claude Desktop)

- `list_products()` - Liste tous les produits
- `get_product(product_id)` - Récupère un produit
- `add_product(name, price, description)` - Ajoute un produit
- `update_product(product_id, ...)` - Met à jour un produit
- `delete_product(product_id)` - Supprime un produit
- `search_products(query)` - Recherche par nom
- `get_catalog_stats()` - Statistiques
- `filter_products_by_price(min, max)` - Filtre par prix
- `get_expensive_products(limit)` - Produits les plus chers
- `get_cheap_products(limit)` - Produits les moins chers

## 🧪 Tests

```powershell
# Test de connexion
python -c "from database import test_connection; print(test_connection())"

# Test API
curl http://localhost:8000/products

# Test avec PowerShell
Invoke-RestMethod -Uri "http://localhost:8000/products" -Method Get
```

## 📊 Structure de la base de données

```sql
Table: products
├── id (INTEGER, Primary Key, Auto-increment)
├── name (VARCHAR(255), NOT NULL, Indexed)
├── price (FLOAT, NOT NULL)
├── description (TEXT, NULL)
├── created_at (TIMESTAMP, Auto-generated)
└── updated_at (TIMESTAMP, Auto-updated)
```

## 🔧 Dépannage

### PostgreSQL ne démarre pas

```powershell
# Vérifier l'état
Get-Service -Name postgresql*

# Démarrer
Start-Service postgresql-x64-XX
```

### Erreur de connexion

Vérifiez:
1. PostgreSQL est démarré
2. L'utilisateur `medrhoumadoner` existe
3. La base `product_catalog` existe
4. Le fichier `.env` est correct

### Port 8000 déjà utilisé

```powershell
# Utiliser un autre port
uvicorn main:app --reload --port 8080
```

## 📝 Licence

MIT

## 👨‍💻 Auteur

Mohamed (medrhoumadoner)
Date: 2025-10-15