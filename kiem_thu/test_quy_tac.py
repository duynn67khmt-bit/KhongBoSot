import sys
import unittest
from pathlib import Path

from cong_cu import kiem_tra_quy_tac as qt
from kiem_thu.mau import thu_muc_tam

GOC_DU_AN = Path(__file__).resolve().parent.parent


def thong_bao(ma_nguon):
    return [vp[2] for vp in qt.quet_ma(ma_nguon, 'thu.py')]


class TestPhatHienViPham(unittest.TestCase):
    def test_cach_lach_quy_tac_kho_thay_cung_bi_bat(self):
        # Soát chéo 17/12/2026: bộ quét từng bỏ sót các cách này (mã dự án không dùng cách nào).
        ma = ('import hashlib\nfrom urllib import request\nfrom http import client\nimport importlib\n'
              'j = __import__("json")\nd = builtins.dict(a=1)\nk = x.fromkeys("ab")\nt = str.maketrans("a", "b")\n'
              'e = eval("1")\nexec("x = 1")\n')
        so_dong = [vp[1] for vp in qt.quet_ma(ma, 'thu.py')]
        self.assertEqual([n in so_dong for n in range(1, 11)], [True] * 10, so_dong)

    def test_bien_tkinter_goi_set_khong_bi_bat_nham(self):
        self.assertEqual(thong_bao('bien.set(1)\n'), [])

    def test_if_elif_else(self):
        self.assertEqual(thong_bao('if a:\n    b = 1\nelif c:\n    b = 2\nelse:\n    b = 3\n'),
                         ['dùng if/elif/else', 'dùng if/elif/else'])

    def test_bieu_thuc_if_else(self):
        self.assertEqual(thong_bao('x = 1 if a else 2\n'), ['dùng biểu thức ... if ... else ...'])

    def test_if_trong_bieu_thuc_lap(self):
        self.assertEqual(thong_bao('x = [i for i in y if i]\n'), ['dùng if trong biểu thức lặp'])

    def test_if_trong_bieu_thuc_lap_bao_dung_so_dong(self):
        # Lỗi C (tìm ra 16/12/2026): nút comprehension không có lineno nên từng bị báo ở dòng 0.
        self.assertEqual(qt.quet_ma('a = 1\nb = 2\nz = [x for x in b if x]\n', 'thu.py'),
                         [('thu.py', 3, 'dùng if trong biểu thức lặp')])

    # Python 3.8 và 3.9 không đọc được cú pháp match/case, nên không có gì để quét.
    @unittest.skipIf(sys.version_info < (3, 10), 'match/case chỉ có từ Python 3.10')
    def test_match(self):
        self.assertEqual(thong_bao('match a:\n    case 1:\n        pass\n'), ['dùng match/case'])

    def test_dict_va_set(self):
        self.assertEqual(thong_bao('a = {1: 2}\nb = {1, 2}\nc = dict()\nd = set()\n'),
                         ['dùng dict (bảng băm)', 'dùng set (bảng băm)',
                          'gọi dict() (bảng băm)', 'gọi set() (bảng băm)'])

    def test_else_cua_vong_lap(self):
        self.assertEqual(thong_bao('for i in a:\n    pass\nelse:\n    pass\n'), ['dùng else sau vòng lặp/try'])

    def test_import_json_mang_va_collections(self):
        self.assertEqual(thong_bao('import json\nimport urllib.request\nfrom collections import Counter\n'),
                         ['import json', 'import urllib.request', 'import collections'])

    def test_ma_sach_khong_vi_pham(self):
        self.assertEqual(thong_bao('import re\nx = (1, 2)[a > b]\nfor i in range(3):\n    y = [i]\n'), [])


class TestToanDuAn(unittest.TestCase):
    def test_quet_thu_muc_thuc_su_doc_tep(self):
        # Chặn trường hợp "0 vi phạm" chỉ vì công cụ không đọc tệp nào.
        thu_muc = thu_muc_tam(self)
        (Path(thu_muc) / 'con').mkdir()
        (Path(thu_muc) / 'con' / 'sai.py').write_text('if a:\n    pass\n', encoding='utf-8')
        self.assertEqual(qt.quet_thu_muc(thu_muc), [('con/sai.py', 1, 'dùng if/elif/else')])

    def test_toan_bo_du_an_khong_vi_pham(self):
        self.assertEqual(qt.quet_thu_muc(GOC_DU_AN), [])
