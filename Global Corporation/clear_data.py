from app import app
from models import db

def clear_data():
    with app.app_context():
        # Delete all data from all tables (escape reserved keywords)
        db.session.execute(db.text('DELETE FROM "cart_item"'))
        db.session.execute(db.text('DELETE FROM "cart"'))
        db.session.execute(db.text('DELETE FROM "transaction"'))
        db.session.execute(db.text('DELETE FROM article_like'))
        db.session.execute(db.text('DELETE FROM message'))
        db.session.execute(db.text('DELETE FROM notification'))
        db.session.execute(db.text('DELETE FROM article'))
        db.session.execute(db.text('DELETE FROM category'))
        db.session.execute(db.text('DELETE FROM password_reset'))
        db.session.execute(db.text('DELETE FROM "user"'))
        
        db.session.commit()
        print("All data deleted successfully!")

if __name__ == '__main__':
    clear_data()