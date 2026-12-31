from datetime import datetime, timedelta, timezone


def now() -> datetime:
    """统一使用北京时间，去掉时区和微秒以匹配接口契约。"""
    return datetime.now(timezone(timedelta(hours=8))).replace(
        tzinfo=None, microsecond=0
    )
