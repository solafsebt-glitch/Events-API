from models import User


def test_user_password_hashing_behaves_correctly():
    user = User(username="alice")
    raw_password = "MySecretPassword123"

    user.set_password(raw_password)

    assert user.password_hash is not None
    assert user.password_hash != raw_password
    assert user.check_password(raw_password) is True
    assert user.check_password("WrongPassword") is False