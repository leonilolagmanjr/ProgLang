import re
from typing import List

class Token:
    def __init__(self, type: str, value: str, line: int, column: int):
        self.type = type
        self.value = value
        self.line = line
        self.column = column

class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.tokens: List[Token] = []
        self.errors: List[str] = []
        self.line = 1
        self.column = 1
        self.pos = 0

    def tokenize(self) -> List[Token]:
        while self.pos < len(self.source):
            char = self.source[self.pos]
            
            if char.isspace():
                if char == '\\n':
                    self.line += 1
                    self.column = 1
                else:
                    self.column += 1
                self.pos += 1
                continue
            
            if char == '"':
                self._handle_string()
            elif char.isalpha():
                self._handle_identifier_or_keyword()
            elif char.isdigit():
                self._handle_number()
            elif char == ':':
                self._handle_assign()
            elif char == '|':
                self.tokens.append(Token('DELIMITER', '|', self.line, self.column))
                print(f"[LEXER] Found '|' → DELIMITER")
                self.column += 1
                self.pos += 1
            elif self._is_standalone_terminator():
                self._handle_program_terminator()
            else:
                self.errors.append(f"Lexical: Invalid character '{char}' at line {self.line}, column {self.column}")
                return self.tokens  # Stop immediately
        
        return self.tokens

    def _handle_string(self):
        start_line, start_col = self.line, self.column
        self.pos += 1  # Skip opening "
        start_pos = self.pos
        while self.pos < len(self.source) and self.source[self.pos] != '"':
            if self.source[self.pos] == '\\n':
                self.line += 1
                self.column = 1
            else:
                self.column += 1
            self.pos += 1
        
        if self.pos >= len(self.source):
            self.errors.append(f"Lexical: Unclosed string literal starting at line {start_line}, col {start_col}")
            return
        
        value = self.source[start_pos:self.pos]
        self.pos += 1  # Skip closing "
        self.column += 1
        self.tokens.append(Token('STRING_LITERAL', value, start_line, start_col))
        print(f"[LEXER] Found '{value}' → STRING_LITERAL")

    def _handle_identifier_or_keyword(self):
        start_line, start_col = self.line, self.column
        start_pos = self.pos
        while self.pos < len(self.source) and self.source[self.pos].isalpha():
            self.column += 1
            self.pos += 1
        
        value = self.source[start_pos:self.pos]
        if value in ['true', 'false']:
            token_type = 'BOOLEAN_LITERAL'
        elif value in ['num', 'txt', 'flux']:
            token_type = 'DATATYPE'
        elif value == 'display':
            token_type = 'KEYWORD'
        else:
            token_type = 'IDENTIFIER'
        self.tokens.append(Token(token_type, value, start_line, start_col))
        print(f"[LEXER] Found '{value}' → {token_type}")

    def _handle_number(self):
        start_line, start_col = self.line, self.column
        start_pos = self.pos
        while self.pos < len(self.source) and self.source[self.pos].isdigit():
            self.column += 1
            self.pos += 1
        
        value = self.source[start_pos:self.pos]
        if not value.isdigit():
            self.errors.append(f"Lexical: Invalid numeric literal at line {start_line}, col {start_col}")
            return
        
        self.tokens.append(Token('NUMERIC_LITERAL', value, start_line, start_col))
        print(f"[LEXER] Found '{value}' → NUMERIC_LITERAL")

    def _handle_assign(self):
        if self.pos + 1 < len(self.source) and self.source[self.pos+1] == ':':
            self.tokens.append(Token('ASSIGN_OPERATOR', '::', self.line, self.column))
            print(f"[LEXER] Found '::' → ASSIGN_OPERATOR")
            self.pos += 2
            self.column += 2
        else:
            self.errors.append(f"Lexical: Invalid ':' at line {self.line}, column {self.column}")
            self.pos += 1
            self.column += 1

    def _handle_program_terminator(self):
        # Standalone :: after spaces/newlines
        self.tokens.append(Token('PROGRAM_TERMINATOR', '::', self.line, self.column))
        print(f"[LEXER] Found '::' → PROGRAM_TERMINATOR")
        self.pos += 2
        self.column += 2

    def _is_standalone_terminator(self) -> bool:
        if self.pos + 1 >= len(self.source):
            return False
        if self.source[self.pos:self.pos+2] != '::':
            return False
        # Standalone if preceded by space, |, or start
        prev = self.source[self.pos-1] if self.pos > 0 else ' '
        if prev.isspace() or prev == '|' or self.pos == 0:
            return True
        return False

