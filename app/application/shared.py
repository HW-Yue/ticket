class PendingUseCase(Exception):
    """接口已约定，应用用例尚未实现。"""


class MissingRecord(Exception):
    """在当前访问范围内找不到记录。"""
