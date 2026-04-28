from app import app
from models import db, User, Category
from werkzeug.security import generate_password_hash

def seed_database():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # 1. NEW GOBAL CORPORATION Categories
        cats = [
            "Automobile", "Engins lourd", "Maison d'habitation en location", 
            "Local de service en location", "Terrain en vente", "Oeuvre d'art", 
            "Machine", "Moteurs", "Bien de valeurs", "Terrain vide", "Morcellement"
        ]
        for c_name in cats:
            db.session.add(Category(nom=c_name))
        
        # 2. Default users with updated fields and Hashed Passwords
        superadmin = User(
            username="superadmin", password=generate_password_hash("password123"), role="superadmin",
            nom="SUPER", post_nom="ADMIN", prenom="Global", 
            email="superadmin@globalcorp.com", phone="+123456789",
            ville="Kinshasa", nationalite="Congolaise", is_active=True
        )
        
        superadmin2 = User(
            username="superadmin2", password=generate_password_hash("password123"), role="superadmin",
            nom="SUPER2", post_nom="ADMIN2", prenom="Global2", 
            email="superadmin2@globalcorp.com", phone="+1122334455",
            ville="Lubumbashi", nationalite="Congolaise", is_active=True
        )

        admin = User(
            username="admin", password=generate_password_hash("password123"), role="admin",
            nom="OFFICER", post_nom="ADMIN", prenom="Local", 
            email="admin@globalcorp.com", phone="+987654321",
            ville="Paris", nationalite="Française", is_active=True
        )

        db.session.add_all([superadmin, superadmin2, admin])
        db.session.commit()
        print("Database initialized for GOBAL CORPORATION with Secure Passwords!")

if __name__ == '__main__':
    seed_database()
