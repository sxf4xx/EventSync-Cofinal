from datetime import datetime
from app import db

class ChatSession(db.Model):
    __tablename__ = 'chat_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationship to messages
    messages = db.relationship('ChatMessage', backref='session', lazy='dynamic', cascade='all, delete-orphan')


class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('chat_sessions.id'), nullable=False)
    sender_type = db.Column(db.String(10), nullable=False)  # 'user' or 'assistant'
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # For tracking message context
    parent_message_id = db.Column(db.Integer, db.ForeignKey('chat_messages.id'), nullable=True)
    
    # For storing any additional metadata
    metadata = db.Column(db.JSON, nullable=True)
    
    # Self-referential relationship for message threading
    replies = db.relationship('ChatMessage', backref=db.backref('parent', remote_side=[id]))


class ChatSettings(db.Model):
    __tablename__ = 'chat_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    personality = db.Column(db.String(20), default='friendly')  # friendly, professional, concise, detailed
    enable_voice = db.Column(db.Boolean, default=True)
    save_history = db.Column(db.Boolean, default=True)
    show_typing = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


def get_or_create_chat_settings(user_id):
    settings = ChatSettings.query.filter_by(user_id=user_id).first()
    if not settings:
        settings = ChatSettings(user_id=user_id)
        db.session.add(settings)
        db.session.commit()
    return settings
