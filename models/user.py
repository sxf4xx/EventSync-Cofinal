from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20))  # 'admin', 'teacher', or 'student'
    school_id = db.Column(db.Integer, db.ForeignKey('schools.id'))
    events_created = db.relationship('Event', backref='creator', lazy='dynamic')
    subscribed_schools = db.relationship('School', secondary='subscriptions', back_populates='subscribers')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
        
    def is_admin(self):
        return self.role == 'admin'

@login_manager.user_loader
def load_user(id):
    return User.query.get(int(id))
