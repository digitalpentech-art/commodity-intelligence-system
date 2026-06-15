from datetime import datetime
from app import db, login
from flask_login import UserMixin

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user') # 'user', 'analyst', 'admin'
    created_at = db.Column(db.DateTime, index=True, default=datetime.utcnow)

    price_reports = db.relationship('PriceReport', backref='user', lazy='dynamic')

class State(db.Model):
    __tablename__ = 'states'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    lgas = db.relationship('LGA', backref='state', lazy='dynamic')

class LGA(db.Model):
    __tablename__ = 'lgas'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    state_id = db.Column(db.Integer, db.ForeignKey('states.id'), nullable=False)
    wards = db.relationship('Ward', backref='lga', lazy='dynamic')

class Ward(db.Model):
    __tablename__ = 'wards'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    lga_id = db.Column(db.Integer, db.ForeignKey('lgas.id'), nullable=False)
    markets = db.relationship('Market', backref='ward', lazy='dynamic')

class Market(db.Model):
    __tablename__ = 'markets'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    ward_id = db.Column(db.Integer, db.ForeignKey('wards.id'), nullable=False)
    location_coords = db.Column(db.String(100)) # Format: "lat,lng"

    price_reports = db.relationship('PriceReport', backref='market', lazy='dynamic')

class Commodity(db.Model):
    __tablename__ = 'commodities'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    category = db.Column(db.String(64))
    unit = db.Column(db.String(32), nullable=False) # e.g., "kg", "bag", "liter"

    price_reports = db.relationship('PriceReport', backref='commodity', lazy='dynamic')

class PriceReport(db.Model):
    __tablename__ = 'price_reports'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    commodity_id = db.Column(db.Integer, db.ForeignKey('commodities.id'), nullable=False)
    market_id = db.Column(db.Integer, db.ForeignKey('markets.id'), nullable=False)
    price = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    status = db.Column(db.String(20), default='pending') # 'pending', 'verified', 'flagged'

    # Indexed columns for performance on common queries
    __table_args__ = (
        db.Index('idx_report_commodity_time', 'commodity_id', 'timestamp'),
        db.Index('idx_report_market_time', 'market_id', 'timestamp'),
    )
