from app.schemas.shared import Form


class Login(Form):
    account: str
    password: str
