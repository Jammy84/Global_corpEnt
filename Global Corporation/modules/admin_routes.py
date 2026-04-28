# Importation des modules Flask nécessaires
from flask import Blueprint, render_template, redirect, url_for, flash, request, session
# Importation de Flask-Login pour l'accès aux données utilisateur et protection des routes
from flask_login import current_user, login_required
# Importation des modèles de données
from models import db, User, Article, Transaction, Category
# Importation des utilitaires et décorateurs
from modules.utils import admin_required, superadmin_required, add_notification, _
# Importation de datetime pour les statistiques temporelles
from datetime import datetime, timedelta
# Importation pour le hachage des mots de passe
from werkzeug.security import check_password_hash

# Création du Blueprint pour les routes administratives
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Route pour le tableau de bord administrateur
@admin_bp.route('/dashboard')
@admin_required # Exige les droits admin
def dashboard():
    # Compte le nombre total d'utilisateurs
    total_users = User.query.count()
    # Compte le nombre d'articles en attente de validation
    waiting_articles = Article.query.filter_by(status='en_attente').count()
    # Calcule le total des ventes validées
    total_sales = db.session.query(db.func.sum(Transaction.amount)).filter_by(status='valide').scalar() or 0
    # Affiche la page du tableau de bord avec les statistiques
    return render_template('Administrateur.html', 
                           total_users=total_users, 
                           articles_en_attente=waiting_articles, 
                           total_ventes=total_sales,
                           total_articles=Article.query.count())

# API pour les statistiques de répartition des utilisateurs
@admin_bp.route('/api/stats/users')
@admin_required
def api_stats_users():
    # Récupère le nombre d'utilisateurs par rôle
    acheteur_count = User.query.filter_by(role='acheteur').count()
    vendeur_count = User.query.filter_by(role='vendeur').count()
    admin_count = User.query.filter_by(role='admin').count() + User.query.filter_by(role='superadmin').count()
    # Retourne les données en JSON pour Chart.js
    return {
        'labels': ['Acheteurs', 'Vendeurs', 'Administration'],
        'data': [acheteur_count, vendeur_count, admin_count]
    }

# API pour les statistiques du catalogue par catégorie
@admin_bp.route('/api/stats/categories')
@admin_required
def api_stats_categories():
    # Récupère toutes les catégories
    categories = Category.query.all()
    labels = []
    data = []
    # Pour chaque catégorie, compte les articles
    for cat in categories:
        labels.append(cat.nom)
        data.append(Article.query.filter_by(category_id=cat.id).count())
    # Retourne les données en JSON
    return {
        'labels': labels,
        'data': data
    }

# Route pour la gestion des utilisateurs
@admin_bp.route('/users')
@admin_required # Exige les droits admin
def users():
    # Récupère tous les utilisateurs de la base
    all_users = User.query.all()
    # Affiche la page de gestion des utilisateurs
    return render_template('Admin_users.html', users=all_users)

# Route pour bannir ou réactiver un utilisateur
@admin_bp.route('/users/toggle/<int:user_id>')
@superadmin_required # Réservé aux SuperAdministrateurs
def toggle_user(user_id):
    # Trouve l'utilisateur par son ID
    user = User.query.get_or_404(user_id)
    # Inverse son statut d'activation
    user.is_active = not user.is_active
    # Enregistre le changement
    db.session.commit()
    # Message de confirmation
    flash(f"Statut de {user.username} mis à jour.")
    # Redirige vers la liste des utilisateurs
    return redirect(url_for('admin.users'))

# Route pour la gestion des finances
@admin_bp.route('/finances', methods=['GET', 'POST'])
@admin_required # Ouvert à tous les administrateurs
def finances():
    # Initialise l'affichage du budget comme masqué
    show_budget = False
    
    # Si le SuperAdmin soumet son mot de passe pour révéler le budget
    if request.method == 'POST' and current_user.role == 'superadmin':
        # Récupère le mot de passe saisi
        password = request.form.get('password')
        # Vérifie si le mot de passe correspond à celui de session
        if check_password_hash(current_user.password, password):
            # Autorise l'affichage
            show_budget = True
        else:
            # Message d'erreur
            flash(_('access_denied'))

    # Calcul des statistiques financières (uniquement ventes validées)
    now = datetime.utcnow()
    # Somme totale historique
    total_budget = db.session.query(db.func.sum(Transaction.amount)).filter_by(status='valide').scalar() or 0
    # Somme des dernières 24 heures
    daily = db.session.query(db.func.sum(Transaction.amount)).filter(Transaction.status == 'valide', Transaction.date >= now - timedelta(days=1)).scalar() or 0
    # Somme de la semaine
    weekly = db.session.query(db.func.sum(Transaction.amount)).filter(Transaction.status == 'valide', Transaction.date >= now - timedelta(weeks=1)).scalar() or 0
    # Somme du mois
    monthly = db.session.query(db.func.sum(Transaction.amount)).filter(Transaction.status == 'valide', Transaction.date >= now - timedelta(days=30)).scalar() or 0
    # Somme de l'année
    yearly = db.session.query(db.func.sum(Transaction.amount)).filter(Transaction.status == 'valide', Transaction.date >= now - timedelta(days=365)).scalar() or 0
    
    # Historique des 50 dernières transactions
    transactions = Transaction.query.order_by(Transaction.date.desc()).limit(50).all()
    
    # Affiche la page de gestion financière
    return render_template('Admin_finances.html', 
                           total_budget=total_budget,
                           daily_total=daily,
                           weekly_total=weekly,
                           monthly_total=monthly,
                           yearly_total=yearly,
                           transactions=transactions,
                           show_budget=show_budget)

@admin_bp.route('/stock')
@admin_required
def stock():
    # Liste les articles en attente de validation
    waiting = Article.query.filter_by(status='en_attente').all()
    # Liste les articles déjà disponibles à la vente
    available = Article.query.filter_by(status='disponible').all()
    # Liste les articles vendus
    sold = Article.query.filter_by(status='vendu').all()
    # Affiche la page de gestion globale avec les listes séparées
    return render_template('Admin_stock.html', 
                           en_attente=waiting, 
                           disponible=available, 
                           vendu=sold)

# Route pour valider un article
@admin_bp.route('/stock/validate/<int:art_id>')
@admin_required
def validate_article(art_id):
    # Trouve l'article
    art = Article.query.get_or_404(art_id)
    # Met à jour le statut
    art.status = 'disponible'
    # Enregistre
    db.session.commit()
    # Notifie le vendeur
    add_notification(art.seller_id, f"Votre article '{art.name}' a été validé.")
    # Message de confirmation
    flash(f"L'article {art.name} est maintenant disponible.")
    # Retour au stock
    return redirect(url_for('admin.stock'))

# Route pour rejeter un article
@admin_bp.route('/stock/reject/<int:art_id>')
@admin_required
def reject_article(art_id):
    # Trouve l'article
    art = Article.query.get_or_404(art_id)
    # Met à jour le statut
    art.status = 'rejete'
    # Enregistre
    db.session.commit()
    # Notifie le vendeur
    add_notification(art.seller_id, f"Votre article '{art.name}' a été rejeté par l'administration.")
    # Message
    flash(f"L'article {art.name} a été rejeté.")
    # Retour au stock
    return redirect(url_for('admin.stock'))

# Route pour supprimer tous les utilisateurs (sauf superadmins)
@admin_bp.route('/users/cleanup', methods=['POST'])
@superadmin_required
def cleanup_users():
    # Supprime tous les utilisateurs non superadmin
    User.query.filter(User.role != 'superadmin').delete()
    # Enregistre
    db.session.commit()
    # Message
    flash("Tous les utilisateurs (hors SuperAdmins) ont été supprimés.")
    # Retour à la liste
    return redirect(url_for('admin.users'))

# API pour vérifier le mot de passe avant de révéler le budget
@admin_bp.route('/verify-password', methods=['POST'])
@login_required
def verify_password():
    # Récupère le mot de passe envoyé en JSON
    data = request.get_json()
    password = data.get('password')
    # Vérifie si correct
    if check_password_hash(current_user.password, password):
        # Retourne succès
        return {'success': True}
    # Sinon échec
    return {'success': False}
