from app.schemas.identity.contracts import Passenger


class ProfileUpdate(Passenger):
    # 不要求门店为了改单位而再次收集证件。
    number: str | None = None
