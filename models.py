from app import db
from datetime import datetime

class VerificationCode(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), nullable=False)
    source = db.Column(db.String(100), default='Unknown')
    received_at = db.Column(db.DateTime, default=datetime.utcnow)
    viewed = db.Column(db.Boolean, default=False)
    viewed_at = db.Column(db.DateTime, nullable=True)
    phone_number = db.Column(db.String(20), default='Unknown')
    message = db.Column(db.Text, default='')
    
    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'source': self.source,
            'received_at': self.received_at.strftime('%Y-%m-%d %H:%M:%S UTC'),
            'viewed': self.viewed,
            'viewed_at': self.viewed_at.strftime('%Y-%m-%d %H:%M:%S UTC') if self.viewed_at else None,
            'phone_number': self.phone_number,
            'message': self.message
        }