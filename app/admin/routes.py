from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required
from . import bp
from app import db
from app.models import PriceReport
from app.auth.decorators import admin_required

@bp.route('/')
@login_required
@admin_required
def admin_home():
    # Show only pending or flagged reports that need attention
    pending_reports = PriceReport.query.filter(PriceReport.status != 'verified').order_by(PriceReport.timestamp.desc()).all()
    return render_template('admin/home.html', reports=pending_reports)

@bp.route('/verify/<int:report_id>')
@login_required
@admin_required
def verify_report(report_id):
    report = PriceReport.query.get_or_404(report_id)
    report.status = 'verified'
    db.session.commit()
    flash(f'Report {report_id} verified successfully!', 'success')
    return redirect(url_for('admin.admin_home'))

@bp.route('/reject/<int:report_id>')
@login_required
@admin_required
def reject_report(report_id):
    report = PriceReport.query.get_or_404(report_id)
    report.status = 'flagged'
    db.session.commit()
    flash(f'Report {report_id} rejected/flagged!', 'warning')
    return redirect(url_for('admin.admin_home'))
