from app.schemas.shared import Form


class Cancellation(Form):
    affected: dict[int, str] | None = None
