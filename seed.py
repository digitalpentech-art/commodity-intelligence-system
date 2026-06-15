import json
from app import create_app, db
from app.models import State, LGA, Ward, Market, Commodity

def seed_data():
    app = create_app()
    with app.app_context():
        # Clear existing data if necessary
        db.drop_all()
        db.create_all()

        # Sample Nigerian Location Data
        locations = {
            "Lagos": {
                "Alimosho": ["Ward 1", "Ward 2"],
                "Ikeja": ["Ward A", "Ward B"],
            },
            "Kano": {
                "Dala": ["Ward X", "Ward Y"],
                "Fagge": ["Ward Z", "Ward W"],
            },
            "Rivers": {
                "Obio-Akpor": ["Ward 1", "Ward 2"],
                "Port Harcourt": ["Ward A", "Ward B"],
            }
        }

        for state_name, lgas in locations.items():
            state = State(name=state_name)
            db.session.add(state)
            db.session.flush()

            for lga_name, wards in lgas.items():
                lga = LGA(name=lga_name, state_id=state.id)
                db.session.add(lga)
                db.session.flush()

                for ward_name in wards:
                    ward = Ward(name=ward_name, lga_id=lga.id)
                    db.session.add(ward)
                    db.session.flush()

                    # Add a sample market for each ward
                    market = Market(name=f"{ward_name} Market", ward_id=ward.id)
                    db.session.add(market)

        # Sample Commodities
        commodities = [
            Commodity(name="Rice", category="Grains", unit="kg"),
            Commodity(name="Beans", category="Legumes", unit="kg"),
            Commodity(name="Maize", category="Grains", unit="kg"),
            Commodity(name="Yam", category="Tubers", unit="tuber"),
            Commodity(name="Cassava", category="Tubers", unit="kg"),
        ]
        db.session.add_all(commodities)

        db.session.commit()
        print("Database seeded successfully!")

if __name__ == '__main__':
    seed_data()
