# Importation des modules Flask nécessaires
from flask import Blueprint, render_template, redirect, url_for, flash, request, session
# Importation des outils de sécurité
from werkzeug.security import generate_password_hash, check_password_hash
# Importation de Flask-Login pour la gestion de session
from flask_login import login_user, logout_user, login_required, current_user
# Importation de Message pour l'envoi d'email
from flask_mail import Message
# Importation des modèles de données
from models import db, User, PasswordReset, Cart, mail
# Importation des outils utilitaires
from modules.utils import generate_username, add_notification, _
# Importation pour les codes aléatoires et le temps
import random, os
from datetime import datetime, timedelta

# Création du Blueprint pour l'authentification
auth_bp = Blueprint('auth', __name__)

# Route pour la page de connexion
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # Si déjà connecté, rediriger vers le choix du rôle
    if current_user.is_authenticated:
        # Redirection vers la page de choix de rôle
        return redirect(url_for('choose_role'))
    # Si le formulaire est soumis
    if request.method == 'POST':
        # Récupération de l'identifiant (email ou username) — accepte les deux noms de champ
        login_id = request.form.get('login_id') or request.form.get('username')
        # Récupération du mot de passe
        password = request.form.get('password')
        # Recherche de l'utilisateur par username ou email
        user = User.query.filter((User.username == login_id) | (User.email == login_id)).first()
        # Si utilisateur trouvé et mot de passe correct
        if user and check_password_hash(user.password, password):
            # Vérifie si le compte n'est pas banni/désactivé
            if not user.is_active:
                flash("Votre compte est désactivé. Veuillez contacter l'administration.")
                return redirect(url_for('auth.login'))
            # Connexion de l'utilisateur
            login_user(user)
            # Message de succès
            flash(f"Bienvenue, {user.username}!")
            # Redirection vers le choix du rôle
            return redirect(url_for('choose_role'))
    # Affichage de la page de connexion
    return render_template('Connexion.html')

# Route pour l'inscription
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    # Si le formulaire est soumis
    if request.method == 'POST':
        # Récupération des données du formulaire
        nom = request.form.get('nom')
        post_nom = request.form.get('post_nom')
        prenom = request.form.get('prenom')
        email = request.form.get('email')
        phone = request.form.get('phone')
        password = request.form.get('password')
        role = request.form.get('role', 'client')
        
        # Vérification si l'email existe déjà
        if User.query.filter_by(email=email).first():
            # Message d'erreur
            flash("Cet email est déjà utilisé.")
            # Rechargement de la page
            return redirect(url_for('auth.register'))
            
        # Génération automatique du nom d'utilisateur unique
        username = generate_username(prenom, nom, post_nom)
        # Hachage du mot de passe pour la sécurité
        hashed_pw = generate_password_hash(password)
        
        # Création de l'instance utilisateur
        new_user = User(
            username=username, nom=nom, post_nom=post_nom, prenom=prenom,
            email=email, phone=phone, password=hashed_pw, role=role
        )
        # Ajout à la base de données
        db.session.add(new_user)
        # Enregistrement pour obtenir l'ID
        db.session.commit()
        
        # Création d'un panier pour le nouvel utilisateur
        new_cart = Cart(user_id=new_user.id)
        # Ajout du panier
        db.session.add(new_cart)
        # Enregistrement final
        db.session.commit()
        
        # Notification système du nom d'utilisateur généré
        flash(f"Compte créé ! Votre nom d'utilisateur est : {username}")
        # Redirection vers la page de connexion
        return redirect(url_for('auth.login'))
    # Affichage de la page d'inscription
    return render_template('Création de compte.html')

# Route de déconnexion
@auth_bp.route('/logout')
def logout():
    # Déconnexion de la session utilisateur
    logout_user()
    # Redirection vers l'accueil
    return redirect(url_for('index'))

# Route : Mot de passe oublié
@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    # Si formulaire soumis
    if request.method == 'POST':
        # Email de l'utilisateur
        email = request.form.get('email')
        # Vérifie si l'utilisateur existe
        user = User.query.filter_by(email=email).first()
        # Si trouvé
        if user:
            # Supprime les anciens codes pour cet email avant d'en créer un nouveau
            PasswordReset.query.filter_by(email=email).delete()
            db.session.commit()

            # Génère un code à 6 chiffres
            code = str(random.randint(100000, 999999))
            # Définit l'expiration à 30 minutes
            expires = datetime.utcnow() + timedelta(minutes=30)
            # Enregistre le code en base
            reset = PasswordReset(email=email, code=code, expires_at=expires)
            db.session.add(reset)
            db.session.commit()
            
            # Envoi réel de l'email
            try:
                msg = Message(f"Code de récupération - Global Corp", recipients=[email])
                msg.body = f"Votre code de réinitialisation est : {code}. Il expirera dans 30 minutes."
                mail.send(msg)
                flash(_('code_sent'))
            except Exception as e:
                print(f"Erreur d'envoi d'email: {e}")
                flash("Erreur lors de l'envoi de l'email. Veuillez réessayer.")

            # Redirige vers la vérification
            return redirect(url_for('auth.verify_code', email=email))
        # Si email inconnu
        flash("Email non trouvé.")
    # Affiche le formulaire
    return render_template('Forgot_password.html')

# Route pour renvoyer le code de réinitialisation
@auth_bp.route('/resend-code/<email>')
def resend_reset_code(email):
    # Vérifie si l'utilisateur existe
    user = User.query.filter_by(email=email).first()
    # Si trouvé
    if user:
        # Génère un nouveau code à 6 chiffres
        code = str(random.randint(100000, 999999))
        # Définit l'expiration à 30 minutes
        expires = datetime.utcnow() + timedelta(minutes=30)

        # Supprime les anciens codes de réinitialisation pour cet email
        PasswordReset.query.filter_by(email=email).delete()
        db.session.commit()

        # Enregistre le nouveau code en base
        reset = PasswordReset(email=email, code=code, expires_at=expires)
        db.session.add(reset)
        db.session.commit()

        # Envoi réel de l'email
        try:
            msg = Message(f"Nouveau code de récupération - Global Corp", recipients=[email])
            msg.body = f"Votre nouveau code de réinitialisation est : {code}. Il expirera dans 30 minutes."
            mail.send(msg)
            flash(_('code_sent'))
        except Exception as e:
            print(f"Erreur d'envoi d'email: {e}")
            flash("Erreur lors de l'envoi du nouvel email. Veuillez réessayer.")
    else:
        flash("Email non trouvé.")
    return redirect(url_for('auth.verify_code', email=email))

# Route : Vérification du code de réinitialisation
@auth_bp.route('/verify-code', methods=['GET', 'POST'])
def verify_code():
    # Récupère l'email depuis les paramètres d'URL
    email = request.args.get('email') or request.form.get('email')
    # Si formulaire soumis
    if request.method == 'POST':
        # Code saisi par l'utilisateur
        code = request.form.get('code')
        # Recherche le code valide dans la base
        reset = PasswordReset.query.filter_by(email=email, code=code).first()
        # Si code valide et non expiré
        if reset and reset.expires_at > datetime.utcnow():
            # Redirige vers la définition du nouveau mot de passe
            return redirect(url_for('auth.reset_password', email=email, code=code))
        # Message d'erreur
        flash("Code invalide ou expiré.")
    # Affiche la page de saisie du code
    return render_template('Verify_code.html', email=email)

# Route : Réinitialisation finale du mot de passe
@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    # Email et code transmis
    email = request.args.get('email') or request.form.get('email')
    code = request.args.get('code') or request.form.get('code')
    # Si formulaire soumis
    if request.method == 'POST':
        # Nouveau mot de passe
        new_pw = request.form.get('password')
        # Vérifie à nouveau la validité du code
        reset = PasswordReset.query.filter_by(email=email, code=code).first()
        # Si OK
        if reset:
            # Trouve l'utilisateur
            user = User.query.filter_by(email=email).first()
            # Met à jour le mot de passe haché
            user.password = generate_password_hash(new_pw)
            # Supprime le code de réinitialisation utilisé
            db.session.delete(reset)
            # Valide les changements
            db.session.commit()
            # Succès
            flash("Mot de passe réinitialisé avec succès.")
            # Redirection vers la connexion
            return redirect(url_for('auth.login'))
    # Affiche le formulaire de changement de mot de passe
    return render_template('Reset_password.html')
