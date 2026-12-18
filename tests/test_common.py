import sys, unittest
sys.path.insert(0,'src')
from common import *

class T(unittest.TestCase):
    def test_variants(self):
        self.assertIn('hunxa', chat_variants('hunchha'))
        self.assertIn('ramro', chat_variants('raamro'))
    def test_rule(self):
        self.assertEqual(rule_transliterate('namaste'), 'नमस्ते')
        self.assertTrue(rule_transliterate('kathmandu'))
    def test_tokenize(self):
        toks = tokenize_sentence('mero meeting bholi chha, https://x.com 123')
        self.assertIn('meeting', toks); self.assertIn('https://x.com', toks); self.assertIn('123', toks)
    def test_english_keep(self):
        self.assertTrue(is_english_keep('meeting')); self.assertTrue(is_english_keep('NASA'))
        self.assertFalse(is_english_keep('hunxa')); self.assertFalse(is_english_keep('meeting', False))
    def test_cer(self):
        self.assertEqual(cer('abc','abc'),0); self.assertAlmostEqual(cer('ab','abc'),1/3)
    def test_common(self):
        self.assertEqual(COMMON['hunxa'],'हुन्छ'); self.assertEqual(COMMON['k'],'के')
if __name__=='__main__': unittest.main()
