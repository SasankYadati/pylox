import sys
from app.scanner import Scanner
from app.parser import Parser
from app.resolver import Resolver
from app.interpreter import Interpreter
from app.utils import get_str_for_lox_value
from app.AstPrinter import AstPrinter
from enum import Enum

class Command(Enum):
    tokenize="tokenize"
    parse="parse"
    evaluate="evaluate"
    run="run"

def main():
    if len(sys.argv) < 3:
        print("Invalid Usage", file=sys.stderr)
        exit(1)

    command = sys.argv[1]
    filename = sys.argv[2]

    if command not in Command.__members__:
        print(f"Unknown command: {command}", file=sys.stderr)
        exit(1)

    command = Command.__members__[command]

    # Scanning
    with open(filename) as file:
        file_contents = file.read()

    scanner = Scanner(file_contents)
    scanner.scan()

    match command:
        case Command.tokenize:
            for token in scanner.tokens:
                print(token)
            if not scanner.had_error:
                exit(0)
            else:
                exit(65)
        case Command.parse:
            if scanner.had_error:
                exit(65)
            parser = Parser(scanner.tokens)
            try:
                expr = parser.expression()
                if expr:
                    print(AstPrinter().print(expr))
                exit(0)
            except Exception:
                exit(65)
        case Command.evaluate:
            if scanner.had_error:
                exit(65)
            parser = Parser(scanner.tokens)
            try:
                expr = parser.expression()
                if expr and not parser.had_error:
                    interpreter = Interpreter()
                    value = interpreter.interpret_expression(expr)
                    if not interpreter.had_runtime_error:
                        print(get_str_for_lox_value(value))
                        exit(0)
                    else:
                        exit(70)
                exit(0)
            except Exception:
                exit(65)
        case Command.run:
            if scanner.had_error:
                exit(65)
            parser = Parser(scanner.tokens)
            try:
                statements = parser.parse()
                if statements and not parser.had_error:
                    interpreter = Interpreter()
                    resolver = Resolver(interpreter)
                    resolver.resolve(statements)
                    if resolver.had_error:
                        exit(65)
                    value = interpreter.interpret(statements)
                    if not interpreter.had_runtime_error:
                        exit(0)
                    else:
                        exit(70)
                elif parser.had_error:
                    exit(65)
                exit(0)
            except Exception as e:
                print(e)
                exit(65)


if __name__ == "__main__":
    main()
