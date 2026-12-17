"""Bộ đo tốc độ (python -m kiem_thu.do_toc_do) chạy được và đạt giới hạn.
Ở đây chạy bản nhỏ (--nho: 300 hộ, 75 tin) để bộ kiểm thử vẫn nhanh; bản đầy đủ là 3.000 hộ, 750 tin."""
import subprocess
import sys
import unittest
from itertools import compress
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
VIEC = ('Tách một tin', 'Nhập', 'Ghi nhận', 'Ghi 100 lần phát cứu trợ', 'Làm mới danh sách ưu tiên',
        'Tìm theo vùng', 'Làm mới danh sách cứu trợ', 'Gợi ý đội cho 50 hộ', 'Báo cáo dán Zalo', 'Xuất CSV')


class TestDoTocDo(unittest.TestCase):
    def test_ban_nho_chay_het_moi_viec_va_dat(self):
        kq = subprocess.run((sys.executable, '-W', 'error', '-m', 'kiem_thu.do_toc_do', '--nho'), cwd=str(GOC),
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        ra = kq.stdout.decode('utf-8')
        self.assertEqual(kq.returncode, 0, ra + kq.stderr.decode('utf-8', 'replace')[-500:])
        self.assertIn('300 hộ, 75 tin', ra)
        self.assertEqual(list(compress(VIEC, (v not in ra for v in VIEC))), [])
        self.assertNotIn('VƯỢT', ra)
