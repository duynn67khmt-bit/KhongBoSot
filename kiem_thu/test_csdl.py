import os
import sqlite3
import unittest

from loi import csdl
from kiem_thu.mau import thu_muc_tam

T = '2026-12-14 08:00:00'


class TestDiTruCsdlCu(unittest.TestCase):
    def test_csdl_tao_tu_ban_truoc_duoc_them_cot_dia_chi_phuong_xa_ma_khong_mat_du_lieu(self):
        thu_muc = thu_muc_tam(self)
        duong_dan = os.path.join(thu_muc, 'cu.db')
        cu = sqlite3.connect(duong_dan)
        cu.execute("CREATE TABLE ho (ma_ho TEXT PRIMARY KEY, chu_ho TEXT NOT NULL DEFAULT '', "
                   "sdt TEXT NOT NULL DEFAULT '', sdt_phu TEXT NOT NULL DEFAULT '', thon TEXT NOT NULL DEFAULT '', "
                   "so_nguoi INTEGER NOT NULL DEFAULT 0, nguoi_gia INTEGER NOT NULL DEFAULT 0, "
                   "tre_nho INTEGER NOT NULL DEFAULT 0, ba_bau INTEGER NOT NULL DEFAULT 0, "
                   "liet_giuong INTEGER NOT NULL DEFAULT 0, song_mot_minh INTEGER NOT NULL DEFAULT 0, "
                   "loai_vung TEXT NOT NULL DEFAULT '', muc_vung INTEGER NOT NULL DEFAULT 1, "
                   "trang_thai INTEGER NOT NULL DEFAULT 0, lan_cuoi TEXT NOT NULL, doi TEXT NOT NULL DEFAULT '')")
        cu.execute("INSERT INTO ho (ma_ho, chu_ho, lan_cuoi) VALUES ('H001', 'Bà A', ?)", (T,))
        cu.commit()
        cu.close()
        cn = csdl.mo(duong_dan, T)
        self.addCleanup(cn.close)
        self.assertEqual(cn.execute("SELECT chu_ho, dia_chi, phuong_xa FROM ho WHERE ma_ho = 'H001'").fetchone(),
                         ('Bà A', '', ''))

    def test_csdl_ban_truoc_con_cot_ten_xa_van_mo_va_bat_dau_dot_lu_duoc(self):
        # Bản 1.0 lưu tên xã/phường trong bảng dot_lu. Bản mới không hỏi, không dùng cột đó nữa, nhưng
        # tệp .db cũ vẫn phải mở được và bắt đầu đợt lũ mới được.
        duong_dan = os.path.join(thu_muc_tam(self), 'cu.db')
        cu = sqlite3.connect(duong_dan)
        cu.execute('CREATE TABLE dot_lu (id INTEGER PRIMARY KEY CHECK (id = 1), ten_xa TEXT NOT NULL, '
                   'bat_dau TEXT NOT NULL)')
        cu.execute("INSERT INTO dot_lu VALUES (1, 'Xã Cũ', '2026-12-10 06:00:00')")
        cu.commit()
        cu.close()
        cn = csdl.mo(duong_dan, T)
        self.addCleanup(cn.close)
        self.assertEqual(csdl.luc_bat_dau(cn), '2026-12-10 06:00:00')
        csdl.bat_dau_dot_lu(cn, '2026-12-20 07:00:00')
        self.assertEqual(csdl.luc_bat_dau(cn), '2026-12-20 07:00:00')

    def test_mo_lai_csdl_moi_nhieu_lan_khong_loi(self):
        thu_muc = thu_muc_tam(self)
        duong_dan = os.path.join(thu_muc, 'moi.db')
        csdl.mo(duong_dan, T).close()
        cn = csdl.mo(duong_dan, T)
        self.addCleanup(cn.close)
        ten_cot = [dong[1] for dong in cn.execute('PRAGMA table_info(ho)')]
        self.assertEqual((ten_cot.count('dia_chi'), ten_cot.count('phuong_xa')), (1, 1))


class TestChiMuc(unittest.TestCase):
    def test_co_chi_muc_tin_ho_theo_ho(self):
        # Bảng ưu tiên hỏi "hộ này có tin nguy cấp không" cho từng hộ; thiếu chỉ mục thì chậm gấp ~3,5 lần.
        cn = csdl.mo(':memory:', '2026-12-14 06:00:00')
        self.addCleanup(cn.close)
        self.assertIn('tin_ho_theo_ho', [dong[1] for dong in cn.execute('PRAGMA index_list(tin_ho)')])
