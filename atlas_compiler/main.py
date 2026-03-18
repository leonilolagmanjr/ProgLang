import sys
import os
from lexer import Lexer
from parser import Parser
from semantics import SemanticAnalyzer
from executor import Executor


def run_compiler(source):
    print("--- STARTING LEXICAL ANALYSIS ---")
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    if lexer.errors:
        for err in lexer.errors:
            print(f"[ERROR] {err}")
        return
    print("✓ Lexical Analysis Complete. 0 Unknown Tokens.\\n")

    print("--- STARTING SYNTAX ANALYSIS ---")
    parser = Parser(tokens)
    ast = parser.parse()
    if parser.errors:
        for err in parser.errors:
            print(err)
        return
    print("✓ Syntax Analysis Complete. 0 Errors.\\n")

    print("--- STARTING SEMANTIC ANALYSIS ---")
    semantics = SemanticAnalyzer()
    semantics.analyze(ast)
    if semantics.errors:
        for err in semantics.errors:
            print(f"[ERROR] {err}")
        return
    print("✓ Semantic Analysis Complete. 0 Errors.\\n")

    print("--- EXECUTION OUTPUT ---")
    executor = Executor(semantics.symbol_table)
    executor.execute(ast)
    print()

def main():
    if len(sys.argv) != 2:
        print("Usage: python main.py <file.atlas>")
        sys.exit(1)
    
    filepath = sys.argv[1]
    if not os.path.exists(filepath):
        print(f"[ERROR] File not found: {filepath}")
        sys.exit(1)
    
    with open(filepath, 'r') as f:
        source = f.read()
    
    run_compiler(source)

if __name__ == "__main__":
    main()

