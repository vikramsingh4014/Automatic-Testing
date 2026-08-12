import pytest
from sqlalchemy.orm import Session

from apps.demo_app.database import User


@pytest.mark.integration
def test_create_user_in_db(db_session: Session):
    user = User(
        email="db_integration@example.com",
        hashed_password="some_hashed_password_string",
        full_name="Database Integration Tester"
    )
    db_session.add(user)
    db_session.commit()

    # Query database to confirm it exists
    queried_user = db_session.query(User).filter_by(email="db_integration@example.com").first()

    assert queried_user is not None
    assert queried_user.id is not None
    assert queried_user.full_name == "Database Integration Tester"
    assert queried_user.hashed_password == "some_hashed_password_string"


@pytest.mark.integration
def test_query_nonexistent_user(db_session: Session):
    user = db_session.query(User).filter_by(email="nonexistent@example.com").first()
    assert user is None


@pytest.mark.integration
def test_unique_email_constraint(db_session: Session):
    from sqlalchemy.exc import IntegrityError

    user1 = User(email="duplicate@example.com", hashed_password="pass1")
    user2 = User(email="duplicate@example.com", hashed_password="pass2")

    db_session.add(user1)
    db_session.commit()

    db_session.add(user2)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()
