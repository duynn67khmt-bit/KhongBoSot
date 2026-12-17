"""Trên Windows, khi đầu ra bị chuyển vào tệp hay ống dẫn (ví dụ: lệnh ... > ket_qua.txt, hoặc máy CI),
Python ghi bằng mã cp1252/cp1258 và không in được chữ như "ộ". Các lệnh in tiếng Việt phải tự chuyển
sang UTF-8. Ở đây mô phỏng đúng tình huống đó bằng biến môi trường PYTHONIOENCODING=cp1252."""
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

GOC = Path(__file__).resolve().parent.parent


def chay(*lenh):
    with mock.patch.dict(os.environ, PYTHONIOENCODING='cp1252'):
        return subprocess.run((sys.executable,) + lenh, cwd=str(GOC), stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE)


class TestInTiengVietKhiDauRaKieuWindows(unittest.TestCase):
    def test_do_ti_le_dung(self):
        kq = chay('-m', 'kiem_thu.do_ti_le_dung')
        self.assertEqual(kq.returncode, 0, kq.stderr.decode('utf-8', 'replace')[-300:])
        self.assertIn('Bộ tin:', kq.stdout.decode('utf-8'))

    def test_quet_quy_tac(self):
        kq = chay('quet_quy_tac.py')
        self.assertEqual(kq.returncode, 0, kq.stderr.decode('utf-8', 'replace')[-300:])
        self.assertIn('Số vi phạm: 0', kq.stdout.decode('utf-8'))
