"""kiem_tra.py chạy được từng bước riêng, giống "cargo test" hay "cargo bench":
    python kiem_tra.py              tất cả
    python kiem_tra.py quy_tac      chỉ một bước
Ở đây không gọi bước "test" để bộ kiểm thử không tự gọi lại chính nó."""
import subprocess
import sys
import unittest
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent


def chay(*tham_so):
    kq = subprocess.run((sys.executable, 'kiem_tra.py') + tham_so, cwd=str(GOC),
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return kq.returncode, kq.stdout.decode('utf-8')


class TestChonBuoc(unittest.TestCase):
    def test_chi_chay_buoc_duoc_chon(self):
        ma, ra = chay('quy_tac')
        self.assertEqual(ma, 0, ra)
        self.assertIn('ĐẠT  Quét quy tắc', ra)
        self.assertNotIn('Bài kiểm thử', ra)

    def test_ten_buoc_sai_thi_in_cach_dung_va_ma_thoat_2(self):
        ma, ra = chay('khong_co_buoc_nay')
        self.assertEqual(ma, 2, ra)
        self.assertIn('khong_co_buoc_nay', ra)
        self.assertIn('test, dau_ra, bench, quy_tac, giao_dien', ra)
