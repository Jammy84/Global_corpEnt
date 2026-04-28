# Importation de SQLAlchemy pour la gestion de la base de données
from flask_sqlalchemy import SQLAlchemy
# Importation de UserMixin pour la compatibilité Flask-Login
from flask_login import UserMixin
# Importation de Flask-Mail
from flask_mail import Mail
# Importation de datetime pour la gestion des horodatages
from datetime import datetime

# Initialisation de l'instance de la base de données
db = SQLAlchemy()
# Initialisation de l'instance Mail
mail = Mail()

# Définition du modèle User (Utilisateur)
class User(UserMixin, db.Model):
    # Identifiant unique de l'utilisateur
    id = db.Column(db.Integer, primary_key=True)
    # Nom d'utilisateur (unique, requis)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    # Mot de passe haché
    password = db.Column(db.String(200), nullable=False)
    # Rôle de l'utilisateur (client par défaut)
    role = db.Column(db.String(20), nullable=True, default='client')
    # Niveau des superadministrateurs (1 ou 2)
    superadmin_level = db.Column(db.Integer, nullable=True)
    # Chemin vers la photo de profil
    profile_picture = db.Column(db.String(200), nullable=True, default='default.png')
    
    # Nom de famille de l'utilisateur
    nom = db.Column(db.String(100), nullable=True)
    # Post-nom (spécificité locale)
    post_nom = db.Column(db.String(100), nullable=True)
    # Prénom de l'utilisateur
    prenom = db.Column(db.String(100), nullable=True)
    # Numéro de téléphone
    phone = db.Column(db.String(20), nullable=True)
    # Adresse email (unique)
    email = db.Column(db.String(120), unique=True, nullable=True, index=True)
    # Ville de résidence
    ville = db.Column(db.String(100), nullable=True)
    # Nationalité
    nationalite = db.Column(db.String(100), nullable=True)
    
    # Âge de l'utilisateur
    age = db.Column(db.Integer, nullable=True)
    # Statut du compte (actif/inactif)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relation : un utilisateur peut avoir plusieurs articles en vente
    articles = db.relationship('Article', backref='seller', lazy=True)
    # Relation : un utilisateur peut effectuer plusieurs transactions
    transactions = db.relationship('Transaction', backref='buyer', lazy=True)
    # Relation : un utilisateur peut aimer plusieurs articles
    article_likes = db.relationship('ArticleLike', backref='user', lazy=True)

# Définition du modèle PasswordReset (Réinitialisation de mot de passe)
class PasswordReset(db.Model):
    # Identifiant unique de la demande
    id = db.Column(db.Integer, primary_key=True)
    # Email associé à la demande
    email = db.Column(db.String(120), nullable=False)
    # Code de vérification à 6 chiffres
    code = db.Column(db.String(6), nullable=False)
    # Date et heure d'expiration du code
    expires_at = db.Column(db.DateTime, nullable=False)

# Définition du modèle Category (Catégorie d'articles)
class Category(db.Model):
    # Identifiant unique de la catégorie
    id = db.Column(db.Integer, primary_key=True)
    # Nom de la catégorie
    nom = db.Column(db.String(100), unique=True, nullable=False)
    # Relation : une catégorie contient plusieurs articles
    articles = db.relationship('Article', backref='category', lazy=True)

# Définition du modèle Article
class Article(db.Model):
    # Identifiant unique de l'article
    id = db.Column(db.Integer, primary_key=True)
    # Nom de l'article
    name = db.Column(db.String(100), nullable=False)
    # Description détaillée
    description = db.Column(db.Text, nullable=False)
    # Prix d'origine fixé par le vendeur
    price = db.Column(db.Float, nullable=False)
    # Prix affiché incluant la marge de 30%
    display_price = db.Column(db.Float, nullable=False)
    # Statut (en_attente, disponible, vendu)
    status = db.Column(db.String(20), default='en_attente', index=True)
    # URL de l'image de l'article
    image_url = db.Column(db.String(200), nullable=True)
    
    # Nombre de vues
    views = db.Column(db.Integer, default=0)
    # Nombre de likes
    likes = db.Column(db.Integer, default=0)
    
    # Clé étrangère vers le vendeur (User)
    seller_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # Clé étrangère vers la catégorie
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=True)
    
    # Relation avec les transactions
    transactions = db.relationship('Transaction', backref='article', lazy=True)
    # Relation avec les likes
    article_likes = db.relationship('ArticleLike', backref='article', lazy=True)

# Définition du modèle ArticleLike (Likes sur les articles)
class ArticleLike(db.Model):
    # Identifiant unique du like
    id = db.Column(db.Integer, primary_key=True)
    # Utilisateur qui a aimé
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # Article aimé
    article_id = db.Column(db.Integer, db.ForeignKey('article.id'), nullable=False)
    
    # Contrainte : un utilisateur ne peut liker un article qu'une seule fois
    __table_args__ = (db.UniqueConstraint('user_id', 'article_id', name='_user_article_uc'),)

# Définition du modèle Transaction
class Transaction(db.Model):
    # Identifiant unique de la transaction
    id = db.Column(db.Integer, primary_key=True)
    # Date de la transaction
    date = db.Column(db.DateTime, default=datetime.utcnow)
    # Montant de la transaction
    amount = db.Column(db.Float, nullable=False, default=0.0)
    # Moyen de paiement (cash, carte, virement)
    type = db.Column(db.String(20), default='achat')
    # Statut (en_attente, valide, annule)
    status = db.Column(db.String(20), default='en_attente', index=True)
    
    # Clé étrangère vers l'acheteur (User)
    buyer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # Clé étrangère vers l'article
    article_id = db.Column(db.Integer, db.ForeignKey('article.id'), nullable=False)

# Définition du modèle Cart (Panier)
class Cart(db.Model):
    # Identifiant unique du panier
    id = db.Column(db.Integer, primary_key=True)
    # Propriétaire du panier (User)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    # Articles contenus dans le panier
    items = db.relationship('CartItem', backref='cart', lazy=True, cascade="all, delete-orphan")

# Définition du modèle CartItem (Élément du panier)
class CartItem(db.Model):
    # Identifiant unique de l'élément
    id = db.Column(db.Integer, primary_key=True)
    # Panier associé
    cart_id = db.Column(db.Integer, db.ForeignKey('cart.id'), nullable=False)
    # Article associé
    article_id = db.Column(db.Integer, db.ForeignKey('article.id'), nullable=False)
    
    # Relation directe vers l'article
    article = db.relationship('Article', backref='cart_items', lazy=True)

# Définition du modèle Notification
class Notification(db.Model):
    # Identifiant unique de la notification
    id = db.Column(db.Integer, primary_key=True)
    # Destinataire (User)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # Contenu du message
    message = db.Column(db.String(255), nullable=False)
    # Indique si lue
    is_read = db.Column(db.Boolean, default=False)
    # Date de création
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # Type (new_article, admin, etc.)
    type = db.Column(db.String(50))

# Définition du modèle Message (Chat)
class Message(db.Model):
    # Identifiant unique du message
    id = db.Column(db.Integer, primary_key=True)
    # Expéditeur
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # Destinataire
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    # Contenu textuel
    content = db.Column(db.Text, nullable=False)
    # Horodatage précis
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
