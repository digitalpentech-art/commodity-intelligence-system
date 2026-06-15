from app import create_app, db
from app.models import User, State, LGA, Ward, Market, Commodity, PriceReport

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'State': State,
        'LGA': LGA,
        'Ward': Ward,
        'Market': Market,
        'Commodity': Commodity,
        'PriceReport': PriceReport
    }

if __name__ == '__main__':
    app.run(debug=True)
