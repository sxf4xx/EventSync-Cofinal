from flask import jsonify, request, render_template, flash, redirect, url_for
from flask_login import current_user, login_required
from app import db
from app.chat import bp
from app.models.chat import ChatSession, ChatMessage, ChatSettings, get_or_create_chat_settings
from datetime import datetime
import json

@bp.route('/chat', methods=['GET'])
@login_required
def chat():
    # Get or create chat settings for the user
    settings = get_or_create_chat_settings(current_user.id)
    
    # Get active chat session or create a new one
    active_session = ChatSession.query.filter_by(
        user_id=current_user.id, 
        is_active=True
    ).order_by(ChatSession.updated_at.desc()).first()
    
    if not active_session:
        active_session = ChatSession(
            user_id=current_user.id,
            title=f"Chat {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}",
            is_active=True
        )
        db.session.add(active_session)
        
        # Add welcome message
        welcome_msg = ChatMessage(
            session_id=active_session.id,
            sender_type='assistant',
            content="Hello! I'm your AI assistant. How can I help you today?"
        )
        db.session.add(welcome_msg)
        db.session.commit()
    
    # Get chat history
    messages = ChatMessage.query.filter_by(session_id=active_session.id)\
                              .order_by(ChatMessage.created_at.asc()).all()
    
    return render_template('chat/chat.html', 
                         messages=messages,
                         settings=settings,
                         active_session=active_session)

@bp.route('/api/chat/send', methods=['POST'])
@login_required
def send_message():
    data = request.get_json()
    message = data.get('message', '').strip()
    session_id = data.get('session_id')
    
    if not message or not session_id:
        return jsonify({'error': 'Message and session_id are required'}), 400
    
    # Verify session belongs to user
    session = ChatSession.query.filter_by(
        id=session_id,
        user_id=current_user.id
    ).first()
    
    if not session:
        return jsonify({'error': 'Invalid session'}), 404
    
    # Save user message
    user_msg = ChatMessage(
        session_id=session_id,
        sender_type='user',
        content=message
    )
    db.session.add(user_msg)
    
    # Generate AI response (simplified - replace with actual AI integration)
    ai_response = generate_ai_response(message, current_user)
    
    # Save AI response
    ai_msg = ChatMessage(
        session_id=session_id,
        sender_type='assistant',
        content=ai_response,
        parent_message_id=user_msg.id
    )
    db.session.add(ai_msg)
    
    # Update session timestamp
    session.updated_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'user_message': {
            'id': user_msg.id,
            'content': user_msg.content,
            'created_at': user_msg.created_at.isoformat(),
            'sender_type': user_msg.sender_type
        },
        'ai_message': {
            'id': ai_msg.id,
            'content': ai_msg.content,
            'created_at': ai_msg.created_at.isoformat(),
            'sender_type': ai_msg.sender_type
        }
    })

def generate_ai_response(message, user):
    """Generate a response from the AI.
    This is a simplified version - replace with actual AI integration.
    """
    message = message.lower()
    
    # Simple response patterns
    if any(word in message for word in ['hello', 'hi', 'hey', 'greetings']):
        return "Hello! How can I assist you today?"
    
    elif any(word in message for word in ['event', 'events']):
        return "I can help you with events. What would you like to know?"
    
    elif any(word in message for word in ['contact', 'email', 'phone']):
        return "You can contact the school office at (123) 456-7890 or email info@school.edu"
    
    elif any(word in message for word in ['hours', 'open', 'time']):
        return "The school office is open Monday to Friday from 8:00 AM to 4:00 PM."
    
    elif any(word in message for word in ['help', 'support']):
        return "I can help you with events, school information, and more. Just ask!"
    
    else:
        return "I'm not sure I understand. Could you please rephrase your question?"

@bp.route('/api/chat/sessions', methods=['GET'])
@login_required
def get_chat_sessions():
    sessions = ChatSession.query.filter_by(user_id=current_user.id)\
                              .order_by(ChatSession.updated_at.desc())\
                              .all()
    
    return jsonify([{
        'id': s.id,
        'title': s.title,
        'created_at': s.created_at.isoformat(),
        'updated_at': s.updated_at.isoformat(),
        'is_active': s.is_active
    } for s in sessions])

@bp.route('/api/chat/sessions', methods=['POST'])
@login_required
def create_chat_session():
    session = ChatSession(
        user_id=current_user.id,
        title=f"Chat {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}",
        is_active=True
    )
    db.session.add(session)
    
    # Add welcome message
    welcome_msg = ChatMessage(
        session_id=session.id,
        sender_type='assistant',
        content="Hello! I'm your AI assistant. How can I help you today?"
    )
    db.session.add(welcome_msg)
    
    # Deactivate other sessions
    ChatSession.query.filter_by(user_id=current_user.id)\
                    .filter(ChatSession.id != session.id)\
                    .update({'is_active': False})
    
    db.session.commit()
    
    return jsonify({
        'id': session.id,
        'title': session.title,
        'created_at': session.created_at.isoformat(),
        'updated_at': session.updated_at.isoformat(),
        'is_active': session.is_active
    }), 201

@bp.route('/api/chat/sessions/<int:session_id>', methods=['GET'])
@login_required
def get_chat_session(session_id):
    session = ChatSession.query.filter_by(
        id=session_id,
        user_id=current_user.id
    ).first_or_404()
    
    messages = ChatMessage.query.filter_by(session_id=session_id)\
                              .order_by(ChatMessage.created_at.asc())\
                              .all()
    
    return jsonify({
        'session': {
            'id': session.id,
            'title': session.title,
            'created_at': session.created_at.isoformat(),
            'updated_at': session.updated_at.isoformat(),
            'is_active': session.is_active
        },
        'messages': [{
            'id': m.id,
            'content': m.content,
            'sender_type': m.sender_type,
            'created_at': m.created_at.isoformat(),
            'parent_message_id': m.parent_message_id
        } for m in messages]
    })

@bp.route('/api/chat/settings', methods=['GET', 'PUT'])
@login_required
def chat_settings():
    settings = get_or_create_chat_settings(current_user.id)
    
    if request.method == 'PUT':
        data = request.get_json()
        
        if 'personality' in data:
            settings.personality = data['personality']
        if 'enable_voice' in data:
            settings.enable_voice = bool(data['enable_voice'])
        if 'save_history' in data:
            settings.save_history = bool(data['save_history'])
        if 'show_typing' in data:
            settings.show_typing = bool(data['show_typing'])
        
        db.session.commit()
    
    return jsonify({
        'personality': settings.personality,
        'enable_voice': settings.enable_voice,
        'save_history': settings.save_history,
        'show_typing': settings.show_typing
    })
