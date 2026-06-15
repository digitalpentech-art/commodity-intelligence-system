from sqlalchemy import func
from app.models import PriceReport, Market, Ward, LGA, State

def get_average_price(commodity_id, location_type='state', location_id=None):
    """
    Calculates the average price for a commodity based on the location level.
    location_type can be: 'ward', 'lga', 'state'
    """
    query = db.session.query(func.avg(PriceReport.price)).filter(
        PriceReport.commodity_id == commodity_id,
        PriceReport.status == 'verified'
    )
    
    if location_type == 'ward':
        query = query.filter(PriceReport.market.has(ward_id=location_id))
    elif location_type == 'lga':
        query = query.join(Market).join(Ward).filter(Ward.lga_id == location_id)
    elif location_type == 'state':
        query = query.join(Market).join(Ward).join(LGA).filter(LGA.state_id == location_id)
        
    result = query.scalar()
    return float(result) if result else 0.0

def get_price_trends(commodity_id, days=30):
    """
    Returns a list of (date, average_price) tuples for the last X days.
    """
    from datetime import datetime, timedelta
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Group by date and calculate average
    results = db.session.query(
        func.date(PriceReport.timestamp).label('date'),
        func.avg(PriceReport.price).label('avg_price')
    ).filter(
        PriceReport.commodity_id == commodity_id,
        PriceReport.status == 'verified',
        PriceReport.timestamp >= start_date
    ).group_by('date').order_by('date').all()
    
    return [{'date': str(r.date), 'price': float(r.avg_price)} for r in results]
