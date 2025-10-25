class Node: ...
class Program(Node):
    def __init__(self, stmts): self.stmts = stmts
class Print(Node):
    def __init__(self, expr): self.expr = expr
class String(Node):
    def __init__(self, value): self.value = value
class Number(Node):
    def __init__(self, value): self.value = value
class Name(Node):
    def __init__(self, id): self.id = id
