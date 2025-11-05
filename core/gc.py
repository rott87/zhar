# Минимален "референтен брояч" интерфейс (демо).
# В Python реална нужда няма, но оставяме куки за бъдещ колектор.
class RC:
    __slots__ = ("obj", "rc")

    def __init__(self, obj):
        self.obj = obj
        self.rc = 1


def inc(x):
    if isinstance(x, RC):
        x.rc += 1
    return x


def dec(x):
    if isinstance(x, RC):
        x.rc -= 1
        if x.rc <= 0:
            # hook: освобождаване
            x.obj = None
    return None
