import statistics
from app.models import PriceReport

def calculate_z_score(price, prices):
    if len(prices) < 3:
        return 0 # Not enough data to determine an anomaly
        
    mean = statistics.mean(prices)
    std_dev = statistics.stdev(prices)
    
    if std_dev == 0:
        return 0
        
    return (price - mean) / std_dev

def detect_anomalies(commodity_id, market_id):
    """
    Analyzes recent price reports for a commodity in a specific region
    and flags reports that deviate significantly from the mean.
    """
    # Fetch last 30 days of verified reports for this commodity in the same market/LGA
    reports = PriceReport.query.filter(
        PriceReport.commodity_id == commodity_id,
        PriceReport.status == 'verified'
    ).all()
    
    if not reports:
        return
        
    prices = [r.price for r in reports]
    
    for report in reports:
        z_score = calculate_z_score(report.price, prices)
        if abs(z_score) > 3: # Standard threshold for outliers
            report.status = 'flagged'
            
    return reports
