
class LoxRuntimeError(RuntimeError):
    def __init__(self, token, message):
        self.message = message
        self.token = token