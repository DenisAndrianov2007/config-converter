import unittest
import tempfile
import os
from io import StringIO
import subprocess
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config_converter import Lexer, Parser, ParseError

class TestConfigLanguage(unittest.TestCase):
    
    def test_hex_numbers(self):
        """Тест парсинга шестнадцатеричных чисел"""
        input_text = "dict(value = 0x1A, another = 0xFF)"
        lexer = Lexer(input_text)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        result = parser.parse()
        
        self.assertEqual(result['value'], 0x1A)
        self.assertEqual(result['another'], 0xFF)
    
    def test_nested_dict(self):
        """Тест вложенных словарей"""
        input_text = """
        dict(
            server = dict(
                host = 0xC0A80001,
                port = 0x50
            ),
            timeout = 0x3E8
        )
        """
        lexer = Lexer(input_text)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        result = parser.parse()
        
        self.assertEqual(result['server']['host'], 0xC0A80001)
        self.assertEqual(result['server']['port'], 0x50)
        self.assertEqual(result['timeout'], 0x3E8)
    
    def test_constants(self):
        """Тест объявления и использования констант"""
        input_text = """
        max_connections = 0x64;
        timeout = 0x3E8;
        
        dict(
            server = dict(
                max_clients = $[max_connections],
                timeout_ms = $[timeout]
            )
        )
        """
        lexer = Lexer(input_text)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        result = parser.parse()
        
        self.assertEqual(result['server']['max_clients'], 0x64)
        self.assertEqual(result['server']['timeout_ms'], 0x3E8)
    
    def test_multiple_constants(self):
        """Тест нескольких констант"""
        input_text = """
        base_port = 0x1388;
        offset = 0x64;
        
        dict(
            service_a_port = $[base_port],
            service_b_port = dict(
                value = $[base_port],
                offset = $[offset]
            )
        )
        """
        lexer = Lexer(input_text)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        result = parser.parse()
        
        self.assertEqual(result['service_a_port'], 0x1388)
        self.assertEqual(result['service_b_port']['value'], 0x1388)
        self.assertEqual(result['service_b_port']['offset'], 0x64)
    
    def test_complex_nesting(self):
        """Тест сложной вложенности"""
        input_text = """
        dict(
            network = dict(
                interfaces = dict(
                    eth0 = dict(
                        ip = 0xC0A80101,
                        mask = 0xFFFFFF00
                    ),
                    wlan0 = dict(
                        ip = 0xC0A80102,
                        mask = 0xFFFFFF00
                    )
                ),
                dns = dict(
                    primary = 0x08080808,
                    secondary = 0x08080404
                )
            )
        )
        """
        lexer = Lexer(input_text)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        result = parser.parse()
        
        self.assertEqual(result['network']['interfaces']['eth0']['ip'], 0xC0A80101)
        self.assertEqual(result['network']['dns']['primary'], 0x08080808)
    
    def test_syntax_error(self):
        """Тест обнаружения синтаксической ошибки"""
        input_text = "dict(value = 0x1A, another = )"
        lexer = Lexer(input_text)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        
        with self.assertRaises(ParseError):
            parser.parse()
    
    def test_undefined_constant(self):
        """Тест ошибки неопределенной константы"""
        input_text = "dict(value = $[undefined_const])"
        lexer = Lexer(input_text)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        
        with self.assertRaises(ParseError):
            parser.parse()
    
    def test_cli_tool(self):
        """Тест работы инструмента командной строки"""
        test_input = """
        port = 0x1388;
        timeout = 0x3E8;
        
        dict(
            server = dict(
                port = $[port],
                timeout = $[timeout]
            )
        )
        """
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.config') as input_file:
            input_file.write(test_input)
            input_file.flush()
            
        output_path = tempfile.mktemp(suffix='.yaml')
        
        try:
            # Запуск инструмента
            with open(input_file.name, 'r') as infile:
                result = subprocess.run(
                    [sys.executable, 'config_converter.py', '-o', output_path],
                    stdin=infile,
                    capture_output=True,
                    text=True
                )
            
            # Проверка успешного выполнения
            if result.returncode != 0:
                print(f"Error: {result.stderr}")
            self.assertEqual(result.returncode, 0)
            
            # Проверка содержимого выходного файла
            with open(output_path, 'r') as f:
                yaml_content = f.read()
            
            # Проверка наличия ожидаемых значений в YAML
            self.assertIn('server:', yaml_content)
            self.assertIn('port: 5000', yaml_content)
            self.assertIn('timeout: 1000', yaml_content)
            
        finally:
            # Очистка временных файлов
            if os.path.exists(input_file.name):
                os.unlink(input_file.name)
            if os.path.exists(output_path):
                os.unlink(output_path)

if __name__ == '__main__':
    unittest.main()