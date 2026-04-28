# Importation des modules système et Flask
import os
import logging
from sqlalchemy import event
from sqlalchemy.engine import Engine
from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, flash, request, session
# Importation de SQLAlchemy et Flask-Login
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_required, current_user
# Importation des modèles de données
from models import db, User, Article, Transaction, Category, mail
# Importation des utilitaires et traductions
from modules.utils import _, add_notification
from translations import TRANSLATIONS
# Importation pour la sécurité des formulaires
from flask_wtf.csrf import CSRFProtect
# Importation pour les migrations
from flask_migrate import Migrate

# Chargement des variables d'environnement depuis le fichier .env
load_dotenv()

# Initialisation de l'application Flask
app = Flask(__name__)
# Activation de la protection contre les attaques CSRF
csrf = CSRFProtect(app)

# Configuration de la clé secrète pour les sessions
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'une-cle-tres-securisee-par-defaut')

# Assure que le dossier 'instance' existe pour la base de données SQLite
if not os.path.exists(app.instance_path):
    os.makedirs(app.instance_path)

# Configuration de l'URI de la base de données SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///' + os.path.join(app.instance_path, 'database.db'))
# Désactivation du suivi des modifications pour économiser les ressources
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# Configuration du dossier des téléchargements d'images
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')

# Sécurité supplémentaire pour les sessions en production
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
# Limite la taille des uploads à 16 Mo pour éviter la saturation du serveur
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# Configuration du logging pour suivre les erreurs en production
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration pour l'envoi d'emails (Flask-Mail)
app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'True') == 'True'
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER')

# Activation forcée des contraintes de clés étrangères pour SQLite (intégrité des données)
@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    if app.config['SQLALCHEMY_DATABASE_URI'].startswith("sqlite"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

# Création du dossier de stockage des images s'il n'existe pas      
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    # Création récursive du dossier
    os.makedirs(app.config['UPLOAD_FOLDER'])

# Liaison de la base de données à l'application
db.init_app(app)
# Initialisation des migrations
migrate = Migrate(app, db)
# Liaison du service mail à l'application
mail.init_app(app)
# Initialisation du gestionnaire de connexion
login_manager = LoginManager()
# Liaison du gestionnaire à l'application
login_manager.init_app(app)
# Définit la redirection par défaut pour les accès non autorisés
login_manager.login_view = 'auth.login'

# Chargement de l'utilisateur pour Flask-Login
@login_manager.user_loader
def load_user(user_id):
    # Recherche l'utilisateur par son ID
    return db.session.get(User, int(user_id))

# Rends des variables globales accessibles dans tous les templates
@app.context_processor
def inject_globals():
    # Détermine la langue actuelle (français par défaut)
    lang = session.get('lang', 'fr')
    # Détermine le thème actuel (sombre par défaut)
    theme = session.get('theme', 'theme-dark')
    # Retourne les variables au moteur de template Jinja2
    return dict(TRANSLATIONS=TRANSLATIONS, _=_, current_lang=lang, current_theme=theme)

# Route pour changer le thème visuel
@app.route('/set-theme/<theme>')
def set_theme(theme):
    # Enregistre le thème choisi dans la session
    session['theme'] = theme
    # Redirige l'utilisateur vers la page précédente
    return redirect(request.referrer or url_for('index'))

# Importation et enregistrement des Blueprints
from modules.auth import auth_bp
from modules.admin_routes import admin_bp
from modules.stock_routes import stock_bp
from modules.social_routes import social_bp

# Enregistrement du module d'authentification
app.register_blueprint(auth_bp)
# Enregistrement du module d'administration
app.register_blueprint(admin_bp)
# Enregistrement du module de commerce (Stock)
app.register_blueprint(stock_bp)
# Enregistrement du module social (Chat/Notifs)
app.register_blueprint(social_bp)

# Route d'accueil principale
@app.route('/')
def index():
    # Récupère les articles les plus vus et aimés (validés uniquement)
    top_viewed = Article.query.filter_by(status='disponible').order_by(Article.views.desc()).limit(4).all()
    top_liked = Article.query.filter_by(status='disponible').order_by(Article.likes.desc()).limit(4).all()
    # Affiche la page d'accueil avec les articles mis en avant
    return render_template('Acueil.html', top_viewed=top_viewed, top_liked=top_liked)

# Route pour choisir son rôle après connexion
@app.route('/choose-role')
@login_required # Connexion requise
def choose_role():
    # Affiche la page de sélection de mode (Acheter, Vendre, Admin)
    return render_template('Choix_role.html')

# Route pour définir le rôle actif en session et rediriger
@app.route('/set-role/<role>')
@login_required
def set_session_role(role):
    # Redirige selon le rôle choisi
    if role == 'buyer':
        # Vers l'interface acheteur
        return redirect(url_for('stock.acheteur'))
    elif role == 'seller':
        # Vers l'interface vendeur
        return redirect(url_for('stock.vendeur'))
    elif role == 'admin' and current_user.role in ['admin', 'superadmin']:
        # Vers le tableau de bord admin
        return redirect(url_for('admin.dashboard'))
    # Par défaut, revient au choix du rôle
    return redirect(url_for('choose_role'))

# Route pour changer la langue de l'interface
@app.route('/set-lang/<lang>')
def set_lang(lang):
    # Définit la langue dans la session de l'utilisateur
    session['lang'] = lang
    # Redirige vers la page d'où vient l'utilisateur
    return redirect(request.referrer or url_for('index'))

# Point d'entrée de l'application (pour test direct)
if __name__ == '__main__':
    # Initialisation de la base de données dans le contexte applicatif
    with app.app_context():
        # Crée les tables si elles n'existent pas
        db.create_all()
    # Lancement du serveur en mode debug sur le port 5002
    app.run(debug=True, port=5002)
