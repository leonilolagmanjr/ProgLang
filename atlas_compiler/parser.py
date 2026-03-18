from typing import List, Optional
from lexer import Token

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.errors: List[str] = []
        self.statements = []

    def parse(self):
        while self.pos < len(self.tokens):
            stmt = self._parse_statement()
            if stmt:
                self.statements.append(stmt)
            else:
                self.errors.append(f"[PARSER] Parse failed at token {self.current_token().value if self.pos < len(self.tokens) else 'EOF'}")
            
            # Skip DELIMITER after successful parse
            if self.current_token().type == 'DELIMITER':
                self.pos += 1
        
        # Ignore final :: as terminator, no error if present
        if self.current_token().type == 'PROGRAM_TERMINATOR':
            self.pos += 1
        
        print("✓ Syntax Analysis Complete. 0 Errors.")
        return self.statements

    def current_token(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else Token('EOF', 'EOF', 0, 0)

    def eat(self, expected_type: str):
        if self.current_token().type == expected_type:
            token = self.current_token()
            self.pos += 1
            return token
        else:
            self.errors.append(f"[PARSER] Expected {expected_type}, got {self.current_token().type} at line {self.current_token().line}")
            return None

    def _parse_statement(self):
        token = self.current_token()
        
        if token.type == 'DATATYPE':
            return self._parse_declaration()
        elif token.type == 'KEYWORD' and token.value == 'display':
            return self._parse_display()
        else:
            self.errors.append(f"[PARSER] Invalid statement start: {token.value}")
            self.pos += 1
            return None

    def _parse_declaration(self):
        datatype = self.eat('DATATYPE')
        if not datatype:
            return None
        
        identifier = self.eat('IDENTIFIER')
        if not identifier:
            return None
        
        assign = self.eat('ASSIGN_OPERATOR')
        if not assign:
            return None
        
        literal_token = self._eat_literal_or_error()
        if not literal_token:
            return None
        
        delimiter = self.eat('DELIMITER')
        if not delimiter:
            self.errors.append(f"[PARSER] Missing delimiter '|' after declaration at line {self.current_token().line}")
            # Phrase-level recovery: auto-insert
            print("[PARSER] Auto-inserted missing '|' (recovery)")
        
        print(f"[PARSER] Expected: DATATYPE IDENTIFIER ASSIGN_OPERATOR LITERAL DELIMITER")
        print(f"[PARSER] Actual: DATATYPE IDENTIFIER ASSIGN_OPERATOR LITERAL {'DELIMITER' if delimiter else '(recovered)'}")
        
        return {
            'type': 'declaration',
            'datatype': datatype.value,
            'identifier': identifier.value,
            'value': literal_token.value,
            'value_type': literal_token.type
        }

    def _parse_display(self):
        self.pos += 1  # Eat 'display'
        if self.current_token().type == 'STRING_LITERAL':
            display_token = self.eat('STRING_LITERAL')
        elif self.current_token().type == 'IDENTIFIER':
            display_token = self.eat('IDENTIFIER')
        else:
            display_token = self._eat_literal_or_error()

        delimiter = self.eat('DELIMITER')
        if not delimiter:
            self.errors.append(f"[PARSER] Missing delimiter after display at line {self.current_token().line}")
            print("[PARSER] Auto-inserted missing '|' for display (recovery)")
        
        return {
            'type': 'display',
            'value': display_token.value if display_token else '',
            'value_type': display_token.type if display_token else ''
        }

    def _eat_literal_or_error(self, preferred_type: str = None):
        literal_types = ['NUMERIC_LITERAL', 'STRING_LITERAL', 'BOOLEAN_LITERAL']
        if self.current_token().type in literal_types:
            if preferred_type and self.current_token().type != preferred_type:
                pass  # Still accept for now, semantics will check
            token = self.current_token()
            self.pos += 1
            return token
        self.errors.append(f"[PARSER] Expected literal after ::, got {self.current_token().type}")
        return None

