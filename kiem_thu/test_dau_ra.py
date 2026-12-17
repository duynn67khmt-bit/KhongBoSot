"""Kiểm tra đầu ra: phần mềm tất định, nên cùng dữ liệu, cùng giờ thì đầu ra phải giống hệt bản mẫu
đã duyệt trong kiem_thu/dau_ra_mau/, từng byte, trên mọi máy và mọi bản Python.

Khi cố ý đổi cách phần mềm chạy:  python -m kiem_thu.so_dau_ra --ghi   rồi đọc lại từng tệp mẫu mới."""
import unittest
from itertools import compress

from kiem_thu import kich_ban
from loi.nhap_ds import giai_ma


class TestDauRaKhopBanMau(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls.dau_ra = kich_ban.tao_dau_ra()

    def kiem(self, ten):
        moi = next(compress((nd for _, nd in self.dau_ra), (t == ten for t, _ in self.dau_ra)))
        mau = (kich_ban.MAU / ten).read_bytes()
        # So từng dòng trước để khi khác thì thấy ngay dòng nào, rồi so từng byte (dấu BOM, xuống dòng CRLF).
        self.assertEqual(giai_ma(moi).splitlines(), giai_ma(mau).splitlines())
        self.assertEqual(moi, mau)

    def test_tach_36_tin_mau(self):
        self.kiem('tach_tin.txt')

    def test_nhap_40_ho_mau(self):
        self.kiem('nhap_ho.txt')

    def test_danh_sach_uu_tien_luc_10h(self):
        self.kiem('uu_tien_10h.txt')

    def test_tin_chua_khop_luc_10h(self):
        self.kiem('tin_chua_khop_10h.txt')

    def test_bao_cao_zalo_luc_10h(self):
        self.kiem('bao_cao_zalo_10h.txt')

    def test_tep_csv_xuat_luc_10h(self):
        self.kiem('danh_sach_10h.csv')

    def test_danh_sach_day_du_luc_16h(self):
        self.kiem('uu_tien_16h.txt')

    def test_tim_vung_ben_cu_luc_16h(self):
        self.kiem('tim_ben_cu_16h.txt')

    def test_nhat_ky_trang_thai(self):
        self.kiem('nhat_ky.txt')

    def test_goi_y_doi_cho_ho_h005(self):
        self.kiem('goi_y_doi_h005.txt')

    def test_danh_sach_cuu_tro_luc_16h(self):
        self.kiem('cuu_tro_16h.txt')

    def test_nhat_ky_phat_do_cuu_tro(self):
        self.kiem('nhat_ky_cuu_tro.csv')

    def test_moi_tep_mau_deu_duoc_kiem_tra(self):
        tep_mau = list(kich_ban.MAU.glob('*.txt')) + list(kich_ban.MAU.glob('*.csv'))
        self.assertEqual(sorted(p.name for p in tep_mau), sorted(t for t, _ in self.dau_ra))
