"""Bộ đo tốc độ (python -m kiem_thu.do_toc_do) chạy được và đạt giới hạn.
Ở đây chạy bản nhỏ (--nho: 300 hộ, 75 tin) để bộ kiểm thử vẫn nhanh; bản đầy đủ là 3.000 hộ, 750 tin."""
import subprocess
import sys
import unittest
from itertools import compress
from pathlib import Path

from kiem_thu.gioi_han import vuot_gioi_han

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


class TestQuyTacChamTocDo(unittest.TestCase):
    """Quy tắc chấm đạt/trượt là hàm thuần trên danh sách mili giây, nên kiểm thử xác định, không phụ thuộc máy."""

    def test_mot_lan_giat_giua_20_lan_khong_lam_truot(self):
        # Số đo thật của macOS 3.13 trên CI: trung vị 231 ms, một lần 1.334 ms, giới hạn 1.000 ms.
        self.assertFalse(vuot_gioi_han([231.0] * 19 + [1334.0], 1000))

    def test_mot_lan_giat_giua_3_lan_cua_ban_nho_khong_lam_truot(self):
        self.assertFalse(vuot_gioi_han([200.0, 200.0, 5000.0], 1000))

    def test_cham_that_su_thi_truot(self):
        self.assertTrue(vuot_gioi_han([1100.0] * 20, 1000))

    def test_hon_nua_so_lan_vuot_thi_truot(self):
        self.assertTrue(vuot_gioi_han([1100.0] * 11 + [200.0] * 9, 1000))

    def test_dung_bang_gioi_han_van_dat(self):
        self.assertFalse(vuot_gioi_han([1000.0] * 5, 1000))
