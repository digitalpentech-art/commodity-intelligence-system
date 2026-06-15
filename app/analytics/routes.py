from flask import render_template, jsonify, request
from . import bp
from app import db
from app.services.aggregator import get_price_trends, get_average_price
from app.models import Commodity, Market, PriceReport
from sqlalchemy import func

@bp.route('/')
def dashboard():
    commodities = Commodity.query.all()
    return render_template('analytics/dashboard.html', commodities=commodities)

@bp.route('/api/trends/<int:commodity_id>')
def trend_data(commodity_id):
    trends = get_price_trends(commodity_id)
    return jsonify(trends)

@bp.route('/api/average/<int:commodity_id>')
def average_data(commodity_id):
    state_id = request.args.get('state_id')
    avg = get_average_price(commodity_id, location_type='state', location_id=state_id) if state_id else 0.0
    return jsonify({'average': avg})

@bp.route('/api/map/<int:commodity_id>')
def map_data(commodity_id):
    """
    Returns coordinates and average prices for all markets that have
    verified reports for the given commodity.
    """
    # Query for markets and their average verified price for the commodity
    results = db.session.query(
        Market.id,
        Market.name,
        Market.location_coords,
        func.avg(PriceReport.price).label('avg_price')
    ).join(PriceReport).filter(
        PriceReport.commodity_id == commodity_id,
        PriceReport.status == 'verified'
    ).group_by(Market.id).all()
    
    markets = []
    for r in results:
        coords = r.location_coords.split(',') if r.location_coords else None
        if coords and len(coords) == 2:
            markets.append({
                'id': r.id,
                'name': r.name,
                'lat': float(coords[0]),
                'lng': float(coords[1]),
                'avg_price': float(r.avg_price)
            })
            
    return jsonify(markets)
