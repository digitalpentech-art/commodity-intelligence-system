from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from . import bp
from app import db
from app.models import PriceReport, Commodity, State, LGA, Ward, Market
from app.services.anomaly_detector import detect_anomalies

@bp.route('/submit', methods=['GET', 'POST'])
@login_required
def submit():
    if request.method == 'POST':
        try:
            commodity_id = request.form.get('commodity_id')
            market_id = request.form.get('market_id')
            price = request.form.get('price')

            if not all([commodity_id, market_id, price]):
                flash('All fields are required', 'danger')
                return redirect(url_for('prices.submit'))

            report = PriceReport(
                user_id=current_user.id,
                commodity_id=int(commodity_id),
                market_id=int(market_id),
                price=float(price),
                status='pending'
            )
            db.session.add(report)
            db.session.commit()
            
            # Trigger anomaly detection for this commodity/market
            detect_anomalies(int(commodity_id), int(market_id))
            db.session.commit()
            
            flash('Price report submitted successfully!', 'success')
            return redirect(url_for('main.index'))
        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred: {str(e)}', 'danger')
            return redirect(url_for('prices.submit'))

    # Fetch data for dropdowns
    commodities = Commodity.query.all()
    states = State.query.all()
    
    return render_template('prices/submit.html', commodities=commodities, states=states)

@bp.route('/api/locations/<type>/<parent_id>')
def get_locations(type, parent_id):
    if type == 'lgas':
        locations = LGA.query.filter_by(state_id=parent_id).all()
        return jsonify([{'id': l.id, 'name': l.name} for l in locations])
    elif type == 'wards':
        locations = Ward.query.filter_by(lga_id=parent_id).all()
        return jsonify([{'id': w.id, 'name': w.name} for w in locations])
    elif type == 'markets':
        locations = Market.query.filter_by(ward_id=parent_id).all()
        return jsonify([{'id': m.id, 'name': m.name} for m in locations])
    
    return jsonify([]), 404

@bp.route('/list')
@login_required
def list_prices():
    # Only show verified reports or user's own reports
    reports = PriceReport.query.filter(
        (PriceReport.status == 'verified') | (PriceReport.user_id == current_user.id)
    ).order_by(PriceReport.timestamp.desc()).all()
    return render_template('prices/list.html', reports=reports)
