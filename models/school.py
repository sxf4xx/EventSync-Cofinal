from app import db

# Association table for many-to-many relationship between students and schools
subscriptions = db.Table('subscriptions',
    db.Column('user_id', db.Integer, db.ForeignKey('users.id')),
    db.Column('school_id', db.Integer, db.ForeignKey('schools.id'))
)

class School(db.Model):
    __tablename__ = 'schools'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), index=True, unique=True)
    location = db.Column(db.String(200))
    teachers = db.relationship('User', backref='school', lazy='dynamic')
    events = db.relationship('Event', backref='school', lazy='dynamic')
    subscribers = db.relationship('User', secondary=subscriptions, back_populates='subscribed_schools')
