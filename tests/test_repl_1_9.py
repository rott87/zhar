#!/usr/bin/env python3
"""
Тестове за REPL функционалност в ЖАР 1.9
"""
import unittest
import sys
import os
import argparse
from unittest.mock import patch, MagicMock

# Добавяме пътя към core модула  
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from cli.zhar import _cmd_repl

class TestREPLFeatures(unittest.TestCase):
    """Тестове за REPL команди в ЖАР 1.9"""
    
    @patch('builtins.input')
    @patch('builtins.print')
    def test_repl_help_command(self, mock_print, mock_input):
        """Тест за :help команда"""
        # Симулираме въвеждане на :help и след това излизане
        mock_input.side_effect = [':help', ':exit']
        
        args = argparse.Namespace(engine='vm')
        
        # Тестваме че не се хвърля изключение
        try:
            _cmd_repl(args)
        except SystemExit:
            pass  # Очакван изход
        
        # Проверяваме че print е извикан с помощната информация
        calls = [str(call) for call in mock_print.call_args_list]
        help_found = any('ЖАР 1.9 REPL Команди' in call for call in calls)
        assert help_found, f"Help информацията не е показана. Calls: {calls}"
    
    @patch('builtins.input')
    @patch('builtins.print')
    def test_repl_vars_command(self, mock_print, mock_input):
        """Тест за :vars команда"""
        mock_input.side_effect = [':vars', ':exit']
        
        args = argparse.Namespace(engine='vm')
        
        try:
            _cmd_repl(args)
        except SystemExit:
            pass
        
        # Проверяваме че е показано съобщение за липса на променливи
        calls = [str(call) for call in mock_print.call_args_list]
        vars_found = any('Няма дефинирани променливи' in call for call in calls)
        assert vars_found, "Vars информацията не е показана"
    
    @patch('builtins.input')
    @patch('builtins.print') 
    def test_repl_time_command(self, mock_print, mock_input):
        """Тест за :time команда"""
        mock_input.side_effect = [':time', ':exit']
        
        args = argparse.Namespace(engine='vm')
        
        try:
            _cmd_repl(args)
        except SystemExit:
            pass
        
        # Проверяваме че е показано време
        calls = [str(call) for call in mock_print.call_args_list]
        time_found = any('REPL активен' in call for call in calls)
        assert time_found, "Time информацията не е показана"
    
    @patch('builtins.input')
    @patch('builtins.print')
    def test_repl_trace_commands(self, mock_print, mock_input):
        """Тест за :trace команди"""
        mock_input.side_effect = [':trace on', ':trace off', ':exit']
        
        args = argparse.Namespace(engine='vm')
        
        try:
            _cmd_repl(args)
        except SystemExit:
            pass
        
        # Проверяваме че trace командите са обработени
        calls = [str(call) for call in mock_print.call_args_list]
        trace_on_found = any('включен' in call for call in calls)
        trace_off_found = any('изключен' in call for call in calls)
        
        assert trace_on_found, "Trace on не е показано"
        assert trace_off_found, "Trace off не е показано"
    
    @patch('builtins.input')
    @patch('builtins.print')
    def test_repl_clear_command(self, mock_print, mock_input):
        """Тест за :clear команда"""
        mock_input.side_effect = [':clear', ':exit']
        
        args = argparse.Namespace(engine='vm')
        
        try:
            _cmd_repl(args)
        except SystemExit:
            pass
        
        # Проверяваме че clear е изпълнено
        calls = [str(call) for call in mock_print.call_args_list]
        clear_found = any('изчистени' in call for call in calls)
        assert clear_found, "Clear информацията не е показана"
    
    @patch('builtins.input')
    @patch('builtins.print')
    def test_repl_unknown_command(self, mock_print, mock_input):
        """Тест за неизвестна команда"""
        mock_input.side_effect = [':unknown', ':exit']
        
        args = argparse.Namespace(engine='vm')
        
        try:
            _cmd_repl(args)
        except SystemExit:
            pass
        
        # Проверяваме че се показва грешка за неизвестна команда
        calls = [str(call) for call in mock_print.call_args_list]
        error_found = any('Неизвестна команда' in call for call in calls)
        assert error_found, "Грешката за неизвестна команда не е показана"

if __name__ == '__main__':
    unittest.main()
