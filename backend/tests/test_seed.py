from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import Categorie, Service
from app.seed import ensure_categories, ensure_services


def test_seed_associates_services_with_categories() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    test_session = sessionmaker(bind=engine)
    db = test_session()
    try:
        ensure_services(db)
        ensure_categories(db)

        categories = {category.code: category for category in db.query(Categorie).all()}
        for code in ("C1", "C2", "C3", "C4", "C5"):
            assert categories[code].service_id is not None
            assert db.get(Service, categories[code].service_id) is not None
        assert categories["C6"].service_id is None
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()
