"""在内存中构造错误，核对约束。运行测试不会触碰正文或实际分工。"""
import unittest
from unittest.mock import patch
import baseline as b


class Baseline(unittest.TestCase):
    def test_current(self):
        b.check()

    def bad(self, record, **change):
        with patch.dict(record, change), self.assertRaises(ValueError):
            b.check()

    def test_invalid_schedule(self):
        self.bad(b.C['C01'], app='1.1')
        self.bad(b.C['C03'], first='3.4')
        self.bad(b.C['C03'], mentions=['3.3'])
        self.bad(b.T['T03'], main='17.1')
        self.bad(b.T['T24'], lead=True)

    def test_roles_and_order(self):
        self.bad(b.C['C32'],app='3.3')
        self.bad(b.C['C53'],role='独立')
        self.bad(b.T['T32'],main='1.1')
        self.bad(b.chapters[8],page=38)
        self.assertEqual(b.related('7.1','app'),['C32'])
        self.assertIn('C32',b.related('14.4','main'))
        self.assertIn('C53',b.related('9.1','paired'))
        self.assertIn('C54',b.related('15.1','main'))

    def test_evidence(self):
        self.bad(b.E['E01'], source='missing')
        self.bad(b.E['E01'], status='已复核', reviewer='')
        self.bad(b.E['E03'], sections=['0.0'])
        self.bad(b.S['S30'], url='')

    def test_round_one(self):
        self.bad(b.E['E04'], literature=['L76'])
        self.bad(b.E['E05'], sections=['2.3'])
        self.bad(b.E['E06'], term='T12')

    def test_manuscript_is_not_generated(self):
        b.matrices()
        b.work()
        b.catalog()
        self.assertEqual(len(b.outputs),24)
        self.assertFalse(any('manuscript' in p or 'front/' in p for p in b.outputs))


if __name__=='__main__':
    unittest.main()
