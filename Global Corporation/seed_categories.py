from app import app, db
from models import Category

def seed_categories():
    categories = [
        "Œuvres d'Art",
        "Automobiles",
        "Engins",
        "Usines",
        "Parcelles",
        "Concession",
        "Machines",
        "Véhicules Neuf",
        "Véhicule de Location",
        "Moto",
        "Maison",
        "Maison de Location"
    ]
    
    with app.app_context():
        for cat_name in categories:
            # check if exists
            exists = Category.query.filter_by(nom=cat_name).first()
            if not exists:
                new_cat = Category(nom=cat_name)
                db.session.add(new_cat)
                print(f"Added category: {cat_name}")
            else:
                print(f"Category already exists: {cat_name}")
        
        db.session.commit()
        print("Seeding complete!")

if __name__ == "__main__":
    seed_categories()
