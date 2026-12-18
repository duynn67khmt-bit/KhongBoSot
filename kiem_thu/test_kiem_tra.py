"""kiem_tra.py chạy được từng bước riêng, giống "cargo test" hay "cargo bench":
    python kiem_tra.py              tất cả
    python kiem_tra.py quy_tac      chỉ một bước
Ở đây không gọi bước "test" để bộ kiểm thử không tự gọi lại chính nó."""
import os
import signal
import subprocess
import sys
import unittest
from pathlib import Path

from cong_cu.ly_do_thoat import ly_do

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


class TestLyDoThoat(unittest.TestCase):
    def test_ma_thoat_thuong(self):
        self.assertEqual(ly_do(1), 'mã thoát 1')

    def test_ma_am_la_tin_hieu_giet_tien_trinh(self):
        self.assertIn('SIGSEGV', ly_do(-int(signal.SIGSEGV)))
        self.assertIn('SIGABRT', ly_do(-int(signal.SIGABRT)))

    def test_tin_hieu_la_khong_co_trong_he_dieu_hanh_thi_van_in_duoc(self):
        self.assertIn('tín hiệu 9999', ly_do(-9999))

    @unittest.skipIf(os.name == 'nt', 'Windows không trả mã âm khi tiến trình bị giết')
    def test_tien_trinh_con_that_su_bi_tin_hieu_giet(self):
        kq = subprocess.run((sys.executable, '-c', 'import os, signal; os.kill(os.getpid(), signal.SIGABRT)'),
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(kq.returncode, -int(signal.SIGABRT))
        self.assertIn('SIGABRT', ly_do(kq.returncode))
