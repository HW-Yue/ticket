"""旅客证件校验与摘要。领域内只保留摘要和尾号，不保存证件明文。"""

from datetime import datetime, timedelta, timezone
from hashlib import pbkdf2_hmac, sha256
from secrets import compare_digest, token_bytes

WEIGHTS = (7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2)
CHECKSUM = "10X98765432"
PASSWORD_ITERATIONS = 60_000


class InvalidIdentity(ValueError):
    """证件号长度、出生日期或校验码无效。"""


def normalize_number(number: str) -> str:
    value = number.strip().upper()
    if len(value) == 18 and value.isascii() and value[:17].isdigit():
        try:
            born = datetime.strptime(value[6:14], "%Y%m%d").date()
        except ValueError:
            born = None
        if born is not None:
            today = datetime.now(timezone(timedelta(hours=8))).date()
            checksum = sum(int(n) * w for n, w in zip(value[:17], WEIGHTS))
            if born <= today and value[-1] == CHECKSUM[checksum % 11]:
                return value
    raise InvalidIdentity("证件日期或校验码错误")


def identity_of(number: str) -> tuple[str, str]:
    """返回证件摘要和末四位，用于档案去重与展示。"""
    value = normalize_number(number)
    return sha256(value.encode()).hexdigest(), value[-4:]


def hash_password(password: str) -> str:
    """使用随机盐的 PBKDF2 摘要，禁止保存明文口令。"""
    salt = token_bytes(16)
    digest = pbkdf2_hmac("sha256", password.encode(), salt, PASSWORD_ITERATIONS)
    return f"pbkdf2_sha256${PASSWORD_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        scheme, iterations, salt, expected = encoded.split("$")
        if scheme != "pbkdf2_sha256":
            return False
        digest = pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt), int(iterations)
        )
    except (ValueError, TypeError):
        return False
    return compare_digest(digest.hex(), expected)
