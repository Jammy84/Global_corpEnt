# Importation des modules Flask
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
# Importation de Flask-Login
from flask_login import login_required, current_user
# Importation des modèles de données
from models import db, Message, Notification, User
# Importation des outils de traduction
from modules.utils import _

# Création du Blueprint pour les aspects sociaux (Chat/Notifs)
social_bp = Blueprint('social', __name__)

# Route pour la boîte de réception (Chat)
@social_bp.route('/chat', methods=['GET', 'POST'])
@login_required # Utilisateur connecté requis
def chat():
    # Liste de tous les utilisateurs pour choisir un destinataire
    users = User.query.filter(User.id != current_user.id).all()
    # Si envoi d'un message
    if request.method == 'POST':
        # ID du destinataire
        receiver_id = request.form.get('receiver_id')
        # Texte du message
        content = request.form.get('content')
        # Création et sauvegarde
        new_msg = Message(sender_id=current_user.id, receiver_id=receiver_id, content=content)
        db.session.add(new_msg)
        db.session.commit()
        # Message de confirmation
        flash("Message envoyé.")
        
    # Affiche la page de chat
    return render_template('Chat.html', users=users)

# Route pour récupérer les messages d'une conversation (API)
@social_bp.route('/chat/history/<int:other_id>')
@login_required
def chat_history(other_id):
    # Récupère les messages échangés entre les deux parties
    messages = Message.query.filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == other_id)) |
        ((Message.sender_id == other_id) & (Message.receiver_id == current_user.id))
    ).order_by(Message.timestamp.asc()).all()
    
    # Formate en JSON pour le frontend
    return jsonify([{
        'sender': msg.sender_id,
        'content': msg.content,
        'time': msg.timestamp.strftime('%H:%M')
    } for msg in messages])

# Route pour voir les notifications
@social_bp.route('/notifications')
@login_required
def notifications():
    # Récupère les notifications non lues de l'utilisateur
    notifs = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).all()
    # Affiche la page des notifications
    return render_template('Notifications.html', notifications=notifs)

# Route pour marquer une notification comme lue
@social_bp.route('/notification/read/<int:notif_id>')
@login_required
def mark_read(notif_id):
    # Trouve la notification
    notif = Notification.query.get_or_404(notif_id)
    # Vérifie que c'est bien celle de l'utilisateur
    if notif.user_id == current_user.id:
        # Marque comme lue
        notif.is_read = True
        db.session.commit()
    # Redirige vers la liste des notifications
    return redirect(url_for('social.notifications'))
