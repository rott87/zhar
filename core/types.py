# Минимален типов модел за ЖАР (0.1.8)
_PRIMS = {
    "число": "Number",
    "number": "Number",
    "низ": "String",
    "string": "String",
    "булев": "Bool",
    "bool": "Bool",
    "нищо": "Nothing",
    "nothing": "Nothing",
}


def canonical(name: str) -> str:
    if not name:
        return "Unknown"
    return _PRIMS.get(str(name).strip().lower(), "Unknown")


def is_numeric(t):
    return t == "Number"


def is_string(t):
    return t == "String"


def is_bool(t):
    return t == "Bool"


def is_nothing(t):
    return t == "Nothing"


def is_unknown(t):
    return t == "Unknown"


def join_add(a, b):
    # + : Number+Number -> Number; String+String -> String; иначе грешка (None)
    if a == "Number" and b == "Number":
        return "Number"
    if a == "String" and b == "String":
        return "String"
    return None


def join_arith(a, b, op):
    # -,*,/,%,^ : само Number
    return "Number" if a == "Number" and b == "Number" else None


def join_cmp(a, b, op):
    # ==, != : позволяваме сравнение само при еднакви типове
    # <, <=, >, >= : само Number
    if op in ("==", "!="):
        return "Bool" if a == b and a != "Unknown" else None
    else:
        return "Bool" if a == "Number" and b == "Number" else None
