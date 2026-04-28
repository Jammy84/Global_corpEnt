from app import app
from models import User

with app.app_context():
    u = User.query.filter_by(username='superadmin').first()
    print('Superadmin exists:', u is not None)
    if u:
        print('Username:', u.username, 'Role:', u.role)