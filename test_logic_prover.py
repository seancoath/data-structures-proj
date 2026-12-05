import unittest
from logic_prover import *

class TestFunctions(unittest.TestCase):
    
    def test_clean_input(self):
        self.assertEqual(clean_input('P->Q'), 'P@Q')                    # replace -> case
        self.assertEqual(clean_input('P<->Q'), 'P#Q')                   # replace <-> case
        self.assertEqual(clean_input('(P<->Q)->R'), '(P#Q)@R')          # replace -> and <-> case

        self.assertEqual(clean_input('(P&Q)|!R'), '(P&Q)|!R')           # valid statement case
        self.assertEqual(clean_input('p|P<->Q|r'), 'P|P#Q|R')           # capitalization case
        self.assertEqual(clean_input('  P  -> Q & !R     '), 'P@Q&!R')  # whitespace case

        with self.assertRaises(ValueError):  # empty statement case
            clean_input('')
        with self.assertRaises(ValueError):  # empty parentheses case
            clean_input('(P&Q|!R)->()')
        with self.assertRaises(ValueError):  # unsupported operator case
            clean_input('P*Q')
        with self.assertRaises(ValueError):  # begins with binary operator case
            clean_input('&(P&Q|!R)')
        with self.assertRaises(ValueError):  # ends with operator case 1 (binary)
            clean_input('(P&Q|!R)<->')
        with self.assertRaises(ValueError):  # ends with operator case 2 (unary)
            clean_input('(P&Q|!R)!')
        with self.assertRaises(ValueError):  # consecutive binary operators case 1
            clean_input('P<->->Q')
        with self.assertRaises(ValueError):  # consecutive binary operators case 2
            clean_input('!(P|->Q)')
        with self.assertRaises(ValueError):  # consecutive variables case 1 (no parentheses)
            clean_input('P<->Q|RP')
        with self.assertRaises(ValueError):  # consecutive variables case 2 (parentheses)
            clean_input('(P<->Q|R)P')

    def test_infix_to_postfix(self):
        self.assertEqual(infix_to_postfix('P&Q'), ['P', 'Q', '&'])  # basic operators case 1
        self.assertEqual(infix_to_postfix('P|Q'), ['P', 'Q', '|'])  # basic operators case 2
        self.assertEqual(infix_to_postfix('P@Q'), ['P', 'Q', '@'])  # basic operators case 3
        self.assertEqual(infix_to_postfix('P#Q'), ['P', 'Q', '#'])  # basic operators case 4

        self.assertEqual(infix_to_postfix('!P'), ['P', '!'])        # negation case
        self.assertEqual(infix_to_postfix('!!P'), ['P', '!', '!'])  # double negation case

        self.assertEqual(infix_to_postfix('(P&Q)@Q'), ['P', 'Q', '&', 'Q', '@'])                # parentheses case 1
        self.assertEqual(infix_to_postfix('!(P|Q)'), ['P', 'Q', '|', '!'])                      # parentheses case 2
        self.assertEqual(infix_to_postfix('((P@Q)&P)@Q'), ['P', 'Q', '@', 'P', '&', 'Q', '@'])  # parentheses case 3

        # precedence cases ('!' > '&' / '|' > '@' / '#')
        self.assertEqual(infix_to_postfix('!P&Q'), ['P', '!', 'Q', '&'])
        self.assertEqual(infix_to_postfix('P|Q&R'), ['P', 'Q', '|', 'R', '&'])
        self.assertEqual(infix_to_postfix('P&Q@R'), ['P', 'Q', '&', 'R', '@'])
        self.assertEqual(infix_to_postfix('P@Q#R'), ['P', 'Q', '@', 'R', '#'])

        with self.assertRaises(ValueError):  # unclosed ( case
            infix_to_postfix('(P&Q')
        with self.assertRaises(ValueError):  # missing ( case
            infix_to_postfix('P&Q)')
        with self.assertRaises(ValueError):  # invalid parentheses case
            infix_to_postfix(')(P&Q)(')

    def test_get_unique_variables(self):
        self.assertEqual(sorted(get_unique_variables(['P&Q|P'])), ['P', 'Q'])                   # basic case
        self.assertEqual(sorted(get_unique_variables(['P@Q', 'Q@R', 'P@R'])), ['P', 'Q', 'R'])  # multi-statement case
        self.assertEqual(sorted(get_unique_variables(['!(P&Q)#(R|S)'])), ['P', 'Q', 'R', 'S'])  # complex case
        self.assertEqual(sorted(get_unique_variables(['!P', '!!P', 'P'])), ['P'])               # repeated variable case
        self.assertEqual(get_unique_variables([]), [])                                          # empty case
        
    def test_generate_truth_values(self):
        self.assertEqual(generate_truth_values(['P']), [{'P': 'T'}, {'P': 'F'}])    # 1 variable case
        self.assertEqual(generate_truth_values(['P', 'Q']),                         # 2 variables case
           [
                {'P': 'T', 'Q': 'T'},
                {'P': 'T', 'Q': 'F'},
                {'P': 'F', 'Q': 'T'},
                {'P': 'F', 'Q': 'F'}
            ])
        self.assertEqual(len(generate_truth_values(['P', 'Q', 'R'])), 8)            # 3 variables case
        self.assertEqual(len(generate_truth_values(['P', 'Q', 'R', 'S'])), 16)      # 4 variables case
        self.assertEqual(generate_truth_values([]), [{}])                           # empty case

    def test_evaluate_postfix(self):
        self.assertEqual(evaluate_postfix(['P', '!'], {'P': 'T'}), 'F')                             # negation case
        self.assertEqual(evaluate_postfix(['P', 'Q', '&'], {'P': 'T', 'Q': 'F'}), 'F')              # AND case
        self.assertEqual(evaluate_postfix(['P', 'Q', '|'], {'P': 'F', 'Q': 'T'}), 'T')              # OR case
        self.assertEqual(evaluate_postfix(['P', 'Q', '@'], {'P': 'T', 'Q': 'F'}), 'F')              # IF  case
        self.assertEqual(evaluate_postfix(['P', 'Q', '@'], {'P': 'F', 'Q': 'T'}), 'T')              # IF  case
        self.assertEqual(evaluate_postfix(['P', 'Q', '#'], {'P': 'T', 'Q': 'T'}), 'T')              # IFF case 1
        self.assertEqual(evaluate_postfix(['P', 'Q', '#'], {'P': 'T', 'Q': 'F'}), 'F')              # IFF case 2
        self.assertEqual(evaluate_postfix(['P', 'Q', '&', 'Q', '@'], {'P': 'T', 'Q': 'F'}), 'T')    # compound expression case

    def test_evaluate_validity(self):
        self.assertEqual(evaluate_validity(['T', 'T', 'T']), True)      # valid row (all premises T, conclusion T)
        self.assertEqual(evaluate_validity(['F', 'T', 'F']), True)      # valid row (premise F)
        self.assertEqual(evaluate_validity(['T', 'F', 'F']), True)      # valid row (premise F)
        self.assertEqual(evaluate_validity(['T', 'T', 'F']), False)     # invalid row (all premises T, conclusion F)
        self.assertEqual(evaluate_validity(['F']), False)               # single conclusion F
        self.assertEqual(evaluate_validity(['T']), True)                # single conclusion T 

if __name__ == '__main__':
    unittest.main()
