from app import app
from models import db, Article, Category, User

def seed_articles():
    with app.app_context():
        # Récupère le premier vendeur (superadmin) ou le premier utilisateur
        seller = User.query.first()
        if not seller:
            print("Erreur : Aucun vendeur trouvé. Exécutez d'abord seed.py")
            return
        
        # Récupère quelques catégories
        categories = Category.query.all()
        if not categories:
            print("Erreur : Aucune catégorie trouvée. Exécutez d'abord seed_categories.py")
            return
        
        # Liste d'articles de test
        test_articles = [
            {
                "name": "BMW X5 2020",
                "description": "Véhicule en excellent état, climatisation, toit panoramique, GPS",
                "price": 25000,
                "display_price": 32500,
                "category": "Vente Véhicules",
                "image_url": "bmw_x5.jpg"
            },
            {
                "name": "Mercedes C-Class 2019",
                "description": "Voiture de luxe bien entretenue, tous les services à jour",
                "price": 30000,
                "display_price": 39000,
                "category": "Vente Véhicules",
                "image_url": "mercedes_c.jpg"
            },
            {
                "name": "Maison 4 chambres - Kinshasa",
                "description": "Belle maison avec jardin, proche du centre-ville",
                "price": 150000,
                "display_price": 195000,
                "category": "Vente Maisons",
                "image_url": "house_kinshasa.jpg"
            },
            {
                "name": "Tableau abstrait moderne",
                "description": "Œuvre d'art signée par artiste congolais reconnu",
                "price": 5000,
                "display_price": 6500,
                "category": "Œuvres d'Art",
                "image_url": "painting.jpg"
            },
            {
                "name": "Parcelle 2000m² - Lubumbashi",
                "description": "Terrain idéal pour construction, viabilisé",
                "price": 20000,
                "display_price": 26000,
                "category": "Parcelles",
                "image_url": "land_lub.jpg"
            },
            {
                "name": "Audi A6 2021",
                "description": "Véhicule neuf avec toutes les options",
                "price": 35000,
                "display_price": 45500,
                "category": "Vente Véhicules",
                "image_url": "audi_a6.jpg"
            }
        ]
        
        # Ajout des articles en base de données
        for article_data in test_articles:
            # Vérifie si l'article existe déjà
            exists = Article.query.filter_by(name=article_data["name"]).first()
            if not exists:
                # Récupère la catégorie correspondante
                category = Category.query.filter_by(nom=article_data["category"]).first()
                if category:
                    # Crée le nouvel article
                    new_article = Article(
                        name=article_data["name"],
                        description=article_data["description"],
                        price=article_data["price"],
                        display_price=article_data["display_price"],
                        status='disponible',  # Important : statut disponible
                        image_url=article_data["image_url"],
                        seller_id=seller.id,
                        category_id=category.id
                    )
                    db.session.add(new_article)
                    print(f"✅ Ajouté : {article_data['name']}")
                else:
                    print(f"⚠️  Catégorie non trouvée : {article_data['category']}")
            else:
                print(f"ℹ️  Déjà existe : {article_data['name']}")
        
        db.session.commit()
        print("\n✓ Seeding des articles terminé !")

if __name__ == "__main__":
    seed_articles()
