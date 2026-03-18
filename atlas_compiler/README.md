# ATLAS Compiler

A complete compiler for the ATLAS programming language with lexical, syntax, semantic analysis, execution, and full explainability layer.

## Structure
- `main.py`: CLI entrypoint
- `lexer.py`: Tokenization with error handling
- `parser.py`: Grammar validation with recovery
- `semantics.py`: Type checking, symbol table, memory allocation
- `executor.py`: Runtime execution
- `ast.py`: AST utilities

## Usage
```bash
cd atlas_compiler
python main.py test_atlas/tc1_happy.atlas
```

## Test Cases
Run the provided test cases in `test_atlas/` to validate all phases and error handling.

Expected outputs match the specification exactly.
python main.py test_atlas/[file name]

