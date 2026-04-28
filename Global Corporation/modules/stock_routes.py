# Importation des modules Flask
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
# Importation de Flask-Login
from flask_login import login_required, current_user
# Importation des modèles
from models import db, Article, Category, Transaction, Cart, CartItem, ArticleLike
# Importation des utilitaires
from modules.utils import add_notification, _
# Importation pour la gestion des fichiers et images
import os
from werkzeug.utils import secure_filename

# Création du Blueprint pour le commerce (Stock)
stock_bp = Blueprint('stock', __name__)

# Route pour la page vendeur
@stock_bp.route('/vendeur', methods=['GET', 'POST'])
@login_required # Connexion requise
def vendeur():
    # Récupération de toutes les catégories pour le formulaire
    categories = Category.query.all()
    # Si soumission d'une nouvelle annonce
    if request.method == 'POST':
        # Données de l'article
        name = request.form.get('name')
        price = float(request.form.get('price'))
        description = request.form.get('description')
        category_name = request.form.get('category_name')
        
        # Recherche ou création de la catégorie
        category = Category.query.filter_by(nom=category_name).first()
        if not category:
            category = Category(nom=category_name)
            db.session.add(category)
            db.session.commit()
        
        # Calcul du prix affiché (+30%)
        display_price = price * 1.3
        
        # Création de l'article
        new_art = Article(
            name=name, description=description, price=price,
            display_price=display_price, seller_id=current_user.id,
            category_id=category.id, status='en_attente'
        )
        
        # Gestion de l'image
        file = request.files.get('image')
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            new_art.image_url = filename
            
        # Enregistrement
        db.session.add(new_art)
        db.session.commit()
        # Message de succès
        flash("Annonce publiée et en attente de validation.")
        
    # Liste des articles du vendeur connecté
    my_articles = Article.query.filter_by(seller_id=current_user.id).all()
    # Affichage de la page
    return render_template('Vendeur.html', categories=categories, articles=my_articles)

# Route pour la page acheteur (Magasin)
@stock_bp.route('/acheteur')
@login_required
def acheteur():
    # Récupération des filtres
    cat_id = request.args.get('category')
    search = request.args.get('search')
    
    # Requête de base (articles validés uniquement)
    query = Article.query.filter_by(status='disponible')
    
    # Application des filtres
    if cat_id:
        query = query.filter_by(category_id=cat_id)
    if search:
        query = query.filter(Article.name.contains(search))
        
    # Liste finale des articles
    articles = query.all()
    # Liste des catégories pour le filtre
    categories = Category.query.all()
    # Affichage
    return render_template('Acheteur.html', articles=articles, categories=categories)

# Route pour ajouter au panier
@stock_bp.route('/cart/add/<int:article_id>')
@login_required
def add_to_cart(article_id):
    # Récupère le panier de l'utilisateur
    cart = Cart.query.filter_by(user_id=current_user.id).first()
    # Crée un nouvel élément de panier
    item = CartItem(cart_id=cart.id, article_id=article_id)
    # Ajoute
    db.session.add(item)
    db.session.commit()
    # Confirmation
    flash("Article ajouté au panier.")
    # Retour au magasin
    return redirect(url_for('stock.acheteur'))

# Route pour voir le panier
@stock_bp.route('/cart')
@login_required
def view_cart():
    # Trouve le panier de l'utilisateur
    cart = Cart.query.filter_by(user_id=current_user.id).first()
    # Affiche le panier avec le template dédié
    return render_template('Panier.html', cart=cart)

# Route pour retirer un article du panier
@stock_bp.route('/cart/remove/<int:item_id>', methods=['POST'])
@login_required
def remove_from_cart(item_id):
    # Trouve l'élément du panier par son ID
    item = CartItem.query.get_or_404(item_id)
    # Vérifie qu'il appartient bien à l'utilisateur
    if item.cart.user_id == current_user.id:
        # Supprime
        db.session.delete(item)
        db.session.commit()
    # Confirmation
    flash("Article retiré du panier.")
    # Retour au panier
    return redirect(url_for('stock.view_cart'))

# Route pour valider le panier et créer les transactions
@stock_bp.route('/cart/validate', methods=['POST'])
@login_required
def validate_cart():
    # Trouve le panier
    cart = Cart.query.filter_by(user_id=current_user.id).first()
    # Pour chaque article dans le panier
    for item in cart.items:
        # Crée une transaction en attente de paiement
        trans = Transaction(
            buyer_id=current_user.id, article_id=item.article_id,
            amount=item.article.display_price, status='en_attente'
        )
        # Marque l'article comme vendu (réservé)
        item.article.status = 'vendu'
        db.session.add(trans)
        # Supprime l'élément du panier
        db.session.delete(item)
    # Enregistre tout
    db.session.commit()
    # Message
    flash("Commande validée. Veuillez procéder au paiement.")
    # Redirige vers les achats
    return redirect(url_for('stock.my_purchases'))

# Route pour voir ses achats
@stock_bp.route('/mes-achats')
@login_required
def my_purchases():
    # Récupère les transactions de l'utilisateur
    purchases = Transaction.query.filter_by(buyer_id=current_user.id).all()
    # Affiche
    return render_template('Mes_achats.html', purchases=purchases)
