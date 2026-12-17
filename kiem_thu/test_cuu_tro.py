"""Đồ cứu trợ: ghi từng lần phát cho từng hộ và xếp hộ nào nên được phát trước.

Thứ tự phát (cố định): hộ "Kẹt, tạm an toàn" lên đầu (không tự ra ngoài lấy đồ được), rồi hộ chờ lâu nhất
kể từ lần nhận gần nhất (chưa nhận lần nào thì tính từ lúc bắt đầu đợt lũ), cùng mức thì hộ dễ tổn thương hơn,
rồi theo mã hộ. Danh sách này chỉ để chia đồ cho đều; cứu người vẫn theo danh sách ưu tiên.
"""
import csv
import os
import unittest

from loi import csdl, cuu_tro
from loi import trang_thai as tt
from kiem_thu.mau import csdl_mau, doc_bang, thu_muc_tam

T9 = '2026-12-14 09:00:00'
T10 = '2026-12-14 10:00:00'
NUOC, LUONG_THUC, THUOC, SUA, AO_PHAO, CHAN, DEN_PIN = 1, 2, 3, 4, 5, 6, 7


class TestDanhMuc(unittest.TestCase):
    def test_danh_muc_do_cuu_tro_co_san(self):
        cn = csdl_mau(self)
        self.assertEqual([(ma, ten) for ma, ten, _ in cuu_tro.danh_muc(cn)],
                         [(NUOC, 'Nước uống'), (LUONG_THUC, 'Lương thực'), (THUOC, 'Thuốc'),
                          (SUA, 'Sữa, đồ trẻ em'), (AO_PHAO, 'Áo phao'), (CHAN, 'Chăn'), (DEN_PIN, 'Đèn, pin')])


class TestGhiCuuTro(unittest.TestCase):
    def setUp(self):
        self.cn = csdl_mau(self)

    def test_ghi_va_xem_lai_cac_lan_phat_cua_mot_ho(self):
        cuu_tro.ghi(self.cn, 'H001', NUOC, 2, 'Đội Tây 1', '2026-12-14 09:00:00')
        cuu_tro.ghi(self.cn, 'H001', LUONG_THUC, 4, 'Đội Tây 1', '2026-12-14 09:30:00')
        cuu_tro.ghi(self.cn, 'H001', NUOC, 1, '', '2026-12-14 09:45:00')
        self.assertEqual(cuu_tro.lich_su(self.cn, 'H001'), [
            ('2026-12-14 09:45:00', 'Nước uống', 1, 'thùng', ''),
            ('2026-12-14 09:30:00', 'Lương thực', 4, 'suất', 'Đội Tây 1'),
            ('2026-12-14 09:00:00', 'Nước uống', 2, 'thùng', 'Đội Tây 1')])
        self.assertEqual(cuu_tro.da_nhan(self.cn, 'H001'), 'Nước uống 3 thùng · Lương thực 4 suất')
        self.assertEqual(cuu_tro.da_nhan(self.cn, 'H002'), '')

    def test_so_luong_phai_tu_1_tro_len(self):
        with self.assertRaises(Exception):
            cuu_tro.ghi(self.cn, 'H001', NUOC, 0, '', T9)
        self.assertEqual(cuu_tro.lich_su(self.cn, 'H001'), [])

    def test_lan_phat_cua_dot_lu_truoc_khong_tinh(self):
        cuu_tro.ghi(self.cn, 'H001', NUOC, 2, '', T9)
        csdl.bat_dau_dot_lu(self.cn, '2026-12-20 06:00:00')
        self.assertEqual(cuu_tro.lich_su(self.cn, 'H001'), [])
        self.assertEqual(cuu_tro.da_nhan(self.cn, 'H001'), '')


class TestThuTuPhat(unittest.TestCase):
    def setUp(self):
        self.cn = csdl_mau(self)

    def thu_tu(self, luc=T10, tim=''):
        return [d.ma_ho for d in cuu_tro.bang(self.cn, luc, tim)]

    def test_chua_ai_nhan_thi_xep_theo_diem_de_ton_thuong(self):
        self.assertEqual(self.thu_tu(), ['H001', 'H004', 'H002', 'H003', 'H005'])

    def test_ho_ket_len_dau_du_vua_nhan_do(self):
        tt.chuyen(self.cn, 'H005', tt.KET, T9, 'kẹt trên gác')
        cuu_tro.ghi(self.cn, 'H005', NUOC, 1, '', '2026-12-14 09:50:00')
        bang = cuu_tro.bang(self.cn, T10)
        self.assertEqual([d.ma_ho for d in bang][:2], ['H005', 'H001'])
        self.assertEqual((bang[0].ket, bang[0].ten_trang_thai), (1, 'Kẹt, tạm an toàn'))

    def test_vua_nhan_do_thi_xuong_cuoi_cho_ho_cho_lau_hon_len(self):
        cuu_tro.ghi(self.cn, 'H001', NUOC, 1, '', '2026-12-14 09:30:00')
        cuu_tro.ghi(self.cn, 'H004', NUOC, 1, '', '2026-12-14 09:00:00')
        bang = cuu_tro.bang(self.cn, T10)
        self.assertEqual([d.ma_ho for d in bang], ['H002', 'H003', 'H005', 'H004', 'H001'])
        self.assertEqual([(d.gio, d.so_lan, d.lan_cuoi) for d in bang][-2:], [(1.0, 1, '09:00 14/12'), (0.5, 1, '09:30 14/12')])
        self.assertEqual((bang[0].gio, bang[0].so_lan, bang[0].lan_cuoi), (2.0, 0, ''))   # chờ từ 08:00

    def test_ho_da_cuu_khong_can_phat_tai_nha(self):
        tt.chuyen(self.cn, 'H001', tt.DA_CUU, T9, 'đã đưa đi sơ tán')
        self.assertNotIn('H001', self.thu_tu())

    def test_tim_theo_vung_va_danh_so_lai(self):
        bang = cuu_tro.bang(self.cn, T10, 'tay nha trang')
        self.assertEqual([(d.thu_hang, d.ma_ho) for d in bang], [(1, 'H002'), (2, 'H003')])
        self.assertEqual(bang[0].dia_chi, '12 Lê Lợi, Thôn Đồng Cát, Phường Tây Nha Trang')
        self.assertEqual((bang[0].thon, bang[0].phuong_xa), ('Thôn Đồng Cát', 'Phường Tây Nha Trang'))


class TestXuatVaTomTat(unittest.TestCase):
    def setUp(self):
        self.cn = csdl_mau(self)
        tt.chuyen(self.cn, 'H004', tt.KET, T9, 'kẹt')
        tt.chuyen(self.cn, 'H005', tt.KET, T9, 'kẹt')
        cuu_tro.ghi(self.cn, 'H001', NUOC, 2, 'Đội Tây 1', '2026-12-14 09:10:00')
        cuu_tro.ghi(self.cn, 'H005', THUOC, 1, 'Đội Nam 1', '2026-12-14 09:20:00')

    def test_tom_tat_cho_bao_cao(self):
        self.assertEqual(cuu_tro.tom_tat(self.cn, T10),
                         'Cứu trợ: 2/5 hộ đã nhận đồ trong đợt lũ này. Hộ kẹt chưa nhận: H004')
        self.assertEqual(cuu_tro.tom_tat(self.cn, T10, 'tay nha trang'),
                         'Cứu trợ: 0/2 hộ đã nhận đồ trong đợt lũ này. Hộ kẹt chưa nhận: không có')

    def test_xuat_nhat_ky_phat_ra_csv(self):
        duong_dan = os.path.join(thu_muc_tam(self), 'cuu_tro.csv')
        self.assertEqual(cuu_tro.ghi_csv(self.cn, duong_dan), 2)
        hang = doc_bang(duong_dan)
        self.assertEqual(hang[0], ['Lúc', 'Mã hộ', 'Chủ hộ', 'Địa chỉ', 'Món', 'Số lượng', 'Đơn vị', 'Đội'])
        self.assertEqual(hang[1], ['2026-12-14 09:10:00', 'H001', 'Bà A', 'Số 5 hẻm 2, Thôn Bến Cũ, Phường Bắc Nha Trang',
                                   'Nước uống', '2', 'thùng', 'Đội Tây 1'])


class TestDocSoLuong(unittest.TestCase):
    def test_chi_nhan_so_nguyen_duong_viet_bang_chu_so(self):
        self.assertEqual([cuu_tro.doc_so_luong(o) for o in ('2', ' 12 ', '9999')], [2, 12, 9999])
        for o in ('0', '', 'abc', '2.5', '1,5', '-3', '1e3', 'x', '10000', '٣'):
            self.assertEqual(cuu_tro.doc_so_luong(o), 0, o)


class TestXuatCsvAnToan(unittest.TestCase):
    def test_ten_bat_dau_bang_dau_bang_khong_thanh_cong_thuc(self):
        cn = csdl_mau(self)
        cn.execute("UPDATE ho SET chu_ho = '=1+1' WHERE ma_ho = 'H001'")
        cuu_tro.ghi(cn, 'H001', NUOC, 1, '@doi', '2026-12-14 09:10:00')
        duong_dan = os.path.join(thu_muc_tam(self), 'ct.csv')
        cuu_tro.ghi_csv(cn, duong_dan)
        hang = doc_bang(duong_dan)
        self.assertEqual((hang[1][2], hang[1][7]), ("'=1+1", "'@doi"))


class TestNhatKyMoThangBangExcel(unittest.TestCase):
    def test_utf16_co_bom_ngan_bang_tab(self):
        cn = csdl_mau(self)
        cuu_tro.ghi(cn, 'H001', NUOC, 1, 'Đội Tây 1', '2026-12-14 09:10:00')
        duong_dan = os.path.join(thu_muc_tam(self), 'ct.csv')
        cuu_tro.ghi_csv(cn, duong_dan)
        with open(duong_dan, 'rb') as tep:
            du_lieu = tep.read()
        self.assertEqual(du_lieu[:2], b'\xff\xfe')
        self.assertEqual(du_lieu[2:].decode('utf-16-le').split('\r\n')[0].split('\t')[:3], ['Lúc', 'Mã hộ', 'Chủ hộ'])


class TestCuuTroTimVaGio(unittest.TestCase):
    """Soát chéo 17/12/2026."""

    def setUp(self):
        self.cn = csdl_mau(self)

    def test_tim_so_to_khop_nguyen_so(self):
        csdl.nhap_ho(self.cn, (('H006', 'Chị F', '0120000106', '', '', 'Tổ 70', 2, 0, 0, 0, 0, 0, '', 1, ''),))
        self.assertEqual([d.ma_ho for d in cuu_tro.bang(self.cn, T10, 'to 7')], ['H004', 'H005'])

    def test_lan_nhan_gan_nhat_co_ca_ngay(self):
        cuu_tro.ghi(self.cn, 'H001', NUOC, 1, '', '2026-12-14 09:10:00')
        d = cuu_tro.bang(self.cn, '2026-12-15 08:00:00')
        self.assertEqual(d[[x.ma_ho for x in d].index('H001')].lan_cuoi, '09:10 14/12')
