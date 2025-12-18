#!/usr/bin/env python3
"""
Конвертер учебного конфигурационного языка в YAML
"""

import sys
import re
import argparse
from typing import Dict, Any, List
import yaml

class ParseError(Exception):
    """Исключение при синтаксической ошибке"""
    def __init__(self, message: str, position: int = None):
        super().__init__(message)
        self.position = position

class Token:
    """Токен лексического анализа"""
    def __init__(self, type: str, value: str, position: int):
        self.type = type
        self.value = value
        self.position = position
    
    def __repr__(self):
        return f"Token({self.type}, '{self.value}', {self.position})"

class Lexer:
    """Лексический анализатор"""
    
    TOKEN_PATTERNS = [
        ('HEX_NUMBER', r'0[xX][0-9a-fA-F]+'),
        ('IDENTIFIER', r'[a-zA-Z][_a-zA-Z0-9]*'),
        ('CONSTANT_REF', r'\$\[[a-zA-Z][_a-zA-Z0-9]*\]'),
        ('ASSIGN', r'='),
        ('COMMA', r','),
        ('SEMICOLON', r';'),
        ('LPAREN', r'\('),
        ('RPAREN', r'\)'),
        ('SKIP', r'[ \t\n]+'),
        ('COMMENT', r'//.*'),
    ]
    
    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.tokens: List[Token] = []
        self.patterns = []
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Компиляция regex-паттернов"""
        self.patterns = []
        for token_type, pattern in self.TOKEN_PATTERNS:
            self.patterns.append((token_type, re.compile(pattern)))
    
    def tokenize(self) -> List[Token]:
        """Разбивка текста на токены"""
        while self.pos < len(self.text):
            match = None
            for token_type, pattern in self.patterns:
                match = pattern.match(self.text, self.pos)
                if match:
                    value = match.group(0)
                    if token_type != 'SKIP' and token_type != 'COMMENT':
                        self.tokens.append(Token(token_type, value, self.pos))
                    self.pos = match.end()
                    break
            
            if not match:
                raise ParseError(f"Неизвестный символ: {self.text[self.pos]}", self.pos)
        
        return self.tokens

class Parser:
    """Синтаксический анализатор"""
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.constants: Dict[str, Any] = {}
        self.current_token = None
        self.advance()
    
    def advance(self):
        """Переход к следующему токену"""
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
            self.pos += 1
        else:
            self.current_token = None
    
    def expect(self, token_type: str, value: str = None) -> Token:
        """Проверка текущего токена"""
        if not self.current_token:
            raise ParseError(f"Ожидался токен {token_type}, но достигнут конец файла")
        
        if self.current_token.type != token_type:
            raise ParseError(
                f"Ожидался токен {token_type}, но получен {self.current_token.type}",
                self.current_token.position
            )
        
        if value and self.current_token.value != value:
            raise ParseError(
                f"Ожидался '{value}', но получен '{self.current_token.value}'",
                self.current_token.position
            )
        
        token = self.current_token
        self.advance()
        return token
    
    def parse_number(self) -> int:
        """Парсинг числа"""
        token = self.expect('HEX_NUMBER')
        return int(token.value, 16)
    
    def parse_value(self) -> Any:
        """Парсинг значения"""
        if self.current_token and self.current_token.type == 'HEX_NUMBER':
            return self.parse_number()
        elif self.current_token and self.current_token.value == 'dict':
            return self.parse_dict()
        elif self.current_token and self.current_token.type == 'CONSTANT_REF':
            return self.parse_constant_ref()
        else:
            raise ParseError(
                f"Ожидалось число, словарь или ссылка на константу, получен {self.current_token}",
                self.current_token.position if self.current_token else None
            )
    
    def parse_dict(self) -> Dict[str, Any]:
        """Парсинг словаря"""
        self.expect('IDENTIFIER', 'dict')
        self.expect('LPAREN', '(')
        
        result = {}
        
        while True:
            # Чтение пары имя=значение
            name_token = self.expect('IDENTIFIER')
            self.expect('ASSIGN', '=')
            value = self.parse_value()
            
            result[name_token.value] = value
            
            # Проверка на конец словаря или продолжение
            if self.current_token and self.current_token.type == 'COMMA':
                self.advance()  # пропускаем запятую
                continue
            elif self.current_token and self.current_token.type == 'RPAREN':
                break
            else:
                raise ParseError(
                    "Ожидалась ',' или ')'",
                    self.current_token.position if self.current_token else None
                )
        
        self.expect('RPAREN', ')')
        return result
    
    def parse_constant_ref(self) -> Any:
        """Парсинг ссылки на константу"""
        token = self.expect('CONSTANT_REF')
        const_name = token.value[2:-1]  # Убираем $[ и ]
        
        if const_name not in self.constants:
            raise ParseError(
                f"Неопределенная константа: {const_name}",
                token.position
            )
        
        return self.constants[const_name]
    
    def parse_constant_declaration(self) -> None:
        """Парсинг объявления константы"""
        name_token = self.expect('IDENTIFIER')
        self.expect('ASSIGN', '=')
        value = self.parse_value()
        self.expect('SEMICOLON', ';')
        
        self.constants[name_token.value] = value
    
    def parse(self) -> Dict[str, Any]:
        """Основной метод парсинга"""
        result = {}
        
        while self.current_token:
            # Может быть объявление константы
            if self.current_token.type == 'IDENTIFIER' and self.current_token.value != 'dict':
                # Сохраняем позицию для отката
                save_pos = self.pos - 1
                save_token = self.current_token
                
                try:
                    # Пытаемся разобрать как объявление константы
                    self.parse_constant_declaration()
                    continue
                except ParseError:
                    # Откатываемся и разбираем как словарь
                    self.pos = save_pos
                    self.current_token = save_token
                    # Продолжаем для разбора как словаря
            
            # Разбор как словаря
            if self.current_token and self.current_token.value == 'dict':
                dict_value = self.parse_dict()
                # Если у словаря нет имени, используем корневой уровень
                result.update(dict_value)
            elif self.current_token and self.current_token.type == 'IDENTIFIER':
                # Словарь с именем: name = dict(...)
                name = self.current_token.value
                self.advance()
                self.expect('ASSIGN', '=')
                dict_value = self.parse_dict()
                result[name] = dict_value
            else:
                raise ParseError(
                    f"Ожидалось объявление константы или словарь, получен {self.current_token}",
                    self.current_token.position if self.current_token else None
                )
        
        return result

def convert_to_yaml(data: Dict[str, Any]) -> str:
    """Конвертация в YAML с правильным форматированием"""
    return yaml.dump(data, default_flow_style=False, allow_unicode=True, sort_keys=False)

def main():
    """Основная функция"""
    parser = argparse.ArgumentParser(
        description='Конвертер учебного конфигурационного языка в YAML'
    )
    parser.add_argument(
        '-o', '--output',
        required=True,
        help='Путь к выходному YAML файлу'
    )
    
    args = parser.parse_args()
    
    try:
        # Чтение из стандартного ввода
        input_text = sys.stdin.read()
        
        # Лексический анализ
        lexer = Lexer(input_text)
        tokens = lexer.tokenize()
        
        # Синтаксический анализ
        parser = Parser(tokens)
        result = parser.parse()
        
        # Конвертация в YAML
        yaml_output = convert_to_yaml(result)
        
        # Запись в файл
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(yaml_output)
        
        print(f"Конвертация успешно завершена. Результат сохранен в {args.output}")
        
    except ParseError as e:
        print(f"Ошибка синтаксиса (позиция {e.position}): {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()