from app.models.user import User
from app.models.school import School, subscriptions
from app.models.event import Event

# This makes the models available when importing from app.models
__all__ = ['User', 'School', 'Event', 'subscriptions']
