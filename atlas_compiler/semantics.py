from typing import List, Dict

class SymbolTableEntry:
    def __init__(self, name: str, type: str, value: str, offset: int):
        self.name = name
        self.type = type
        self.value = value
        self.offset = offset

class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table: List[SymbolTableEntry] = []
        self.errors: List[str] = []
        self.next_offset = 0
        self.sizes = {'num': 4, 'flux': 1, 'txt': 8}  # bytes

    def analyze(self, ast: List[Dict]):
        print("[SEMANTICS] Checking Type Compatibility...")
        print("Name\\tType\\tValue\\tOffset")
        print("-" * 35)
        
        for stmt in ast:
            if stmt['type'] == 'declaration':
                self._analyze_declaration(stmt)
            elif stmt['type'] == 'display':
                self._analyze_display(stmt)
        
        if self.errors:
            return
        
        print("[SEMANTICS] Symbol Table Summary:")
        for entry in self.symbol_table:
            print(f"{entry.name}\\t{entry.type}\\t{entry.value}\\t{entry.offset}")
        print(f"[SEMANTICS] Total memory allocated: {self.next_offset} bytes")

    def _analyze_declaration(self, stmt: Dict):
        name = stmt['identifier']
        dtype = stmt['datatype']
        value = stmt['value']
        vtype = stmt['value_type']
        
        # Check duplicate
        if any(e.name == name for e in self.symbol_table):
            self.errors.append(f"[ERROR] Semantic: Duplicate declaration '{name}'")
            return
        
        # Type compatibility
        expected_literal = {'num': 'NUMERIC_LITERAL', 'txt': 'STRING_LITERAL', 'flux': 'BOOLEAN_LITERAL'}
        if vtype != expected_literal[dtype]:
            self.errors.append(f"[ERROR] Semantic: Type mismatch - '{name}' ({dtype}) cannot be assigned '{value}' ({vtype})")
            return
        
        # Bind and allocate
        print(f"[SEMANTICS] Binding variable '{name}' into Symbol Table")
        print(f"[SEMANTICS] '{name}' ({dtype}) = {value} ({vtype}) ✓")
        entry = SymbolTableEntry(name, dtype, value, self.next_offset)
        self.symbol_table.append(entry)
        print(f"[SEMANTICS] Allocating memory for '{name}' ({self.sizes[dtype]} bytes on {'heap' if dtype == 'txt' else 'stack'})")
        print(f"[SEMANTICS] Assigned offset: {self.next_offset}")
        self.next_offset += self.sizes[dtype]

    def _analyze_display(self, stmt: Dict):
        value = stmt['value']
        vtype = stmt['value_type']
        
        if vtype == 'IDENTIFIER':
            if not any(e.name == value for e in self.symbol_table):
                self.errors.append(f"[ERROR] Semantic: Undeclared variable '{value}' in display")
        # Literals always ok

    def get_symbol(self, name: str):
        for entry in self.symbol_table:
            if entry.name == name:
                return entry
        return None

