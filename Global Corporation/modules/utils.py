# Importation de la session Flask
from flask import session
# Importation des modèles de données
from models import db, Notification, User
# Importation de random pour la génération aléatoire
import random
# Importation des traductions
from translations import TRANSLATIONS

# Fonction pour obtenir le texte traduit
def get_text(key):
    # Récupération de la langue depuis la session (français par défaut)
    lang = session.get('lang', 'fr')
    # Retourne la traduction ou la clé si introuvable
    return TRANSLATIONS.get(lang, {}).get(key, key)

# Alias pour get_text pour faciliter l'utilisation
def _(key):
    # Appelle la fonction de traduction
    return get_text(key)

# Fonction pour générer un nom d'utilisateur automatique
def generate_username(prenom, nom, post_nom):
    # Formate le nom de base en minuscules
    base = f"{prenom.lower()}.{nom.lower()}"
    # Ajoute le post-nom s'il existe
    if post_nom:
        # Ajoute le post-nom à la suite
        base += f"{post_nom.lower()}"
    # Définit le nom d'utilisateur final
    username = base
    # Compteur pour l'unicité
    counter = 1
    # Vérifie si le nom existe déjà dans la base
    while User.query.filter_by(username=username).first():
        # Ajoute un numéro si déjà utilisé
        username = f"{base}{counter}"
        # Incrémente le compteur
        counter += 1
    # Retourne le nom d'utilisateur final unique
    return username

# Fonction pour ajouter une notification à un utilisateur
def add_notification(user_id, message, msg_type='admin'):
    # Crée une nouvelle instance de Notification
    new_notif = Notification(user_id=user_id, message=message, type=msg_type)
    # Ajoute la notification à la session de la base de données
    db.session.add(new_notif)
    # Enregistre les modifications
    db.session.commit()

# Décorateur pour vérifier si l'utilisateur est administrateur
def admin_required(f):
    # Importation de wraps pour préserver les métadonnées de la fonction
    from functools import wraps
    # Importation de redirect, url_for, flash
    from flask import redirect, url_for, flash, render_template
    # Wrappe la fonction cible
    @wraps(f)
    # Fonction décorée
    def decorated_function(*args, **kwargs):
        # Vérification des privilèges admin
        from flask_login import current_user
        # Si non connecté ou pas admin/superadmin
        if not current_user.is_authenticated or current_user.role not in ['admin', 'superadmin']:
            # Message d'erreur
            flash(_('access_denied'))
            # Redirection vers la page de rôle
            return redirect(url_for('choose_role'))
        # Retourne la fonction originale
        return f(*args, **kwargs)
    # Retourne le décorateur
    return decorated_function

# Décorateur pour vérifier si l'utilisateur est superadministrateur
def superadmin_required(f):
    # Importation de wraps
    from functools import wraps
    # Importation d'utilitaires Flask
    from flask import redirect, url_for, flash
    # Wrappe la fonction
    @wraps(f)
    # Fonction décorée
    def decorated_function(*args, **kwargs):
        # Vérification des privilèges
        from flask_login import current_user
        # Si pas superadmin
        if not current_user.is_authenticated or current_user.role != 'superadmin':
            # Message d'erreur
            flash(_('access_denied'))
            # Redirection
            return redirect(url_for('choose_role'))
        # Retourne la fonction
        return f(*args, **kwargs)
    # Retourne le décorateur
    return decorated_function
