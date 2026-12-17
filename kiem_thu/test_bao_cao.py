import csv
import os
import unittest

from loi import bao_cao, nhan_tin
from loi import trang_thai as tt
from kiem_thu.mau import csdl_mau, doc_bang, thu_muc_tam

T10 = '2026-12-14 10:00:00'


class TestBaoCao(unittest.TestCase):
    def setUp(self):
        self.cn = csdl_mau(self)
        nhan_tin.ghi_nhan_tin(self.cn, 'cứu, 0120000102', tt.CAN_CUU, '2026-12-14 09:00:00')
        nhan_tin.ghi_nhan_tin(self.cn, 'không rõ nhà ai, 0129888001', tt.CAN_CUU, '2026-12-14 09:10:00')

    def test_ho_ngoai_danh_sach_khong_bi_hai_lop_ngoac(self):
        # Tin số lạ (0129888001) được tạo thành hộ mới; thôn chưa biết không được thành "((chưa rõ))".
        nhan_tin.tao_ho_tu_tin(self.cn, 2, '2026-12-14 09:20:00')
        van_ban = bao_cao.van_ban(self.cn, T10)
        self.assertIn('N0002 (ngoài danh sách) (chưa rõ thôn) – Cần cứu', van_ban)
        self.assertNotIn('((', van_ban)

    def test_van_ban_co_tieu_de_so_dem_va_thu_tu(self):
        dong = bao_cao.van_ban(self.cn, T10).split('\n')
        self.assertEqual(dong[0], '[KHÔNG BỎ SÓT] báo cáo lúc 10:00 14/12 – đợt lũ từ 08:00 14/12')
        self.assertEqual(dong[1], 'Cần cứu: 1 | Chưa có tin: 4 | Kẹt, tạm an toàn: 0 | Đã giao đội: 0 | An toàn: 0 | Đã cứu: 0 | '
                                   'Tin chưa khớp hộ: 1')
        self.assertEqual(dong[2], 'ƯU TIÊN KIỂM TRA:')
        self.assertEqual(dong[3], '1. H002 Ông B (12 Lê Lợi, Thôn Đồng Cát, Phường Tây Nha Trang) – Cần cứu – trẻ nhỏ · ven sông – SĐT 0120000102 – 1.0 giờ từ tin cuối')
        self.assertTrue(dong[4].startswith('2. H001 Bà A (Số 5 hẻm 2, Thôn Bến Cũ, Phường Bắc Nha Trang) – Chưa có tin'))

    def test_bao_cao_theo_vung_dang_loc(self):
        dong = bao_cao.van_ban(self.cn, T10, 10, 'to 7').split('\n')
        self.assertEqual(dong[0], '[KHÔNG BỎ SÓT] báo cáo lúc 10:00 14/12 – đợt lũ từ 08:00 14/12 – vùng tìm: to 7')
        self.assertEqual([d[:7] for d in dong[3:-1]], ['1. H004', '2. H005'])

    def test_gioi_han_so_dong(self):
        dong = bao_cao.van_ban(self.cn, T10, 2).split('\n')
        self.assertEqual(len(dong), 3 + 2 + 1 + 1)     # thêm dòng "… còn N hộ nữa" (soát chéo 17/12/2026)

    def test_dong_cuoi_la_tinh_hinh_cuu_tro_cua_vung_dang_loc(self):
        self.assertEqual(bao_cao.van_ban(self.cn, T10, 10, 'to 7').split('\n')[-1],
                         'Cứu trợ: 0/2 hộ đã nhận đồ trong đợt lũ này. Hộ kẹt chưa nhận: không có')

    def test_ghi_csv(self):
        duong_dan = os.path.join(thu_muc_tam(self), 'danh_sach.csv')
        so = bao_cao.ghi_csv(self.cn, T10, duong_dan)
        hang = doc_bang(duong_dan)
        self.assertEqual(so, 5)
        self.assertEqual(hang[0][:6], ['Thứ hạng', 'Mã hộ', 'Chủ hộ', 'Địa chỉ', 'Thôn/Tổ', 'Phường/Xã'])
        self.assertEqual(hang[1][3:6], ['12 Lê Lợi', 'Thôn Đồng Cát', 'Phường Tây Nha Trang'])
        self.assertEqual(hang[1][:2], ['1', 'H002'])


class TestTepXuatMoThangBangExcel(unittest.TestCase):
    """Tác giả mở tệp CSV bằng Excel (16/12/2026): chữ có dấu bị lỗi và cả dòng dồn vào một cột. Excel máy để định
    dạng vùng Việt Nam ngăn cột bằng dấu chấm phẩy, nên tệp ngăn bằng dấu phẩy dồn một cột; tệp UTF-8 thiếu BOM thì
    Excel đọc theo bảng mã Windows. Tệp UTF-16 có BOM, ngăn bằng tab thì Excel mở đúng ở mọi máy."""

    def test_utf16_co_bom_ngan_bang_tab(self):
        cn = csdl_mau(self)
        duong_dan = os.path.join(thu_muc_tam(self), 'ds.csv')
        bao_cao.ghi_csv(cn, T10, duong_dan)
        with open(duong_dan, 'rb') as tep:
            du_lieu = tep.read()
        self.assertEqual(du_lieu[:2], b'\xff\xfe')
        self.assertEqual(du_lieu[2:].decode('utf-16-le').split('\r\n')[0].split('\t')[:3],
                         ['Thứ hạng', 'Mã hộ', 'Chủ hộ'])


class TestBaoCaoKhongGiauThongTin(unittest.TestCase):
    """Soát chéo 17/12/2026."""

    def setUp(self):
        self.cn = csdl_mau(self)

    def test_bao_cao_ghi_ro_con_bao_nhieu_ho_ngoai_danh_sach_in(self):
        dong = bao_cao.van_ban(self.cn, T10, 2).split('\n')
        self.assertEqual(dong[5], '… còn 3 hộ nữa cần kiểm tra: xem danh sách đầy đủ trong phần mềm.')

    def test_du_ho_thi_khong_them_dong(self):
        self.assertNotIn('còn', bao_cao.van_ban(self.cn, T10, 10).split('\n')[-2])

    def test_o_csv_bat_dau_bang_dau_cong_thuc_khong_chay_trong_excel(self):
        self.cn.execute("UPDATE ho SET chu_ho = '=HYPERLINK(\"http://x\",\"a\")', dia_chi = '+cmd', "
                        "thon = '-t', phuong_xa = '@P' WHERE ma_ho = 'H001'")
        duong_dan = os.path.join(thu_muc_tam(self), 'ds.csv')
        bao_cao.ghi_csv(self.cn, T10, duong_dan)
        cac_dong = doc_bang(duong_dan)
        dong = cac_dong[[h[1] for h in cac_dong].index('H001')]
        self.assertEqual(dong[2:6], ["'=HYPERLINK(\"http://x\",\"a\")", "'+cmd", "'-t", "'@P"])
