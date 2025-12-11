from app.lox_callable import LoxCallable
from app.lox_instance import LoxInstance

class LoxClass(LoxCallable):
    def __init__(self, name: str, superclass, methods):
        self.name = name
        self.superclass = superclass
        self.methods = methods

    def __repr__(self):
        return self.name

    def arity(self):
        initializer = self.find_method("init")
        if initializer is not None:
            return initializer.arity()
        return 0

    def call(self, interpreter, arguments):
        instance = LoxInstance(self)
        initializer = self.find_method("init")
        if initializer is not None:
            initializer.bind(instance).call(interpreter, arguments)
        return instance

    def find_method(self, name):
        if name in self.methods:
            return self.methods[name]
        elif self.superclass is not None:
            return self.superclass.find_method(name)
        return None
