from semantics import SymbolTableEntry

class Executor:
    def __init__(self, symbol_table: list):
        self.symbol_table = symbol_table

    def execute(self, ast: list):
        for stmt in ast:
            if stmt['type'] == 'display':
                self._execute_display(stmt)

    def _execute_display(self, stmt: dict):
        value = stmt['value']
        vtype = stmt['value_type']
        
        if vtype == 'IDENTIFIER':
            entry = next((e for e in self.symbol_table if e.name == value), None)
            if entry:
                print(entry.value)
            else:
                print(f"[EXEC] Undefined: {value}")
        else:
            # Literal
            print(value)

