import unittest
from itertools import compress

from loi import nhan_tin, trong_so, xep_hang
from loi import trang_thai as tt
from loi import csdl
from kiem_thu.mau import csdl_mau

T10 = '2026-12-14 10:00:00'


def dong_cua(bang, ma_ho):
    return next(compress(bang, [d.ma_ho == ma_ho for d in bang]))


class TestBangUuTien(unittest.TestCase):
    def setUp(self):
        self.cn = csdl_mau(self)

    def test_chua_co_tin_xep_theo_diem_de_ton_thuong(self):
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual([d.ma_ho for d in bang], ['H001', 'H004', 'H002', 'H003', 'H005'])
        self.assertEqual([d.thu_hang for d in bang], [1, 2, 3, 4, 5])
        self.assertEqual(bang[0].gio, 2.0)

    def test_can_cuu_luon_dung_dau(self):
        nhan_tin.ghi_nhan_tin(self.cn, 'cứu, 0120000105', tt.CAN_CUU, '2026-12-14 09:00:00')
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual(bang[0].ma_ho, 'H005')
        self.assertEqual(bang[0].ten_trang_thai, 'Cần cứu')
        self.assertEqual(bang[0].gio, 1.0)

    def test_cung_diem_thi_ai_im_lang_lau_hon_len_truoc(self):
        # H001 sửa cho bằng điểm H004 (6 điểm) nhưng mới có tin lúc 09:00, còn H004 im lặng từ 08:00
        self.cn.execute("UPDATE ho SET lan_cuoi = '2026-12-14 09:00:00', muc_vung = 2, "
                        "liet_giuong = 1, song_mot_minh = 0 WHERE ma_ho = 'H001'")
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual([(d.ma_ho, d.diem) for d in bang][:2], [('H004', 6), ('H001', 6)])

    def test_hoa_hoan_toan_thi_xep_theo_ma_ho_de_luon_co_mot_thu_tu(self):
        self.cn.execute("UPDATE ho SET nguoi_gia=0, tre_nho=0, ba_bau=0, liet_giuong=0, song_mot_minh=0, muc_vung=1")
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual([d.ma_ho for d in bang], ['H001', 'H002', 'H003', 'H004', 'H005'])

    def test_an_toan_va_da_cuu_khong_hien_tren_bang_uu_tien(self):
        tt.chuyen(self.cn, 'H001', tt.AN_TOAN, '2026-12-14 09:00:00', 'thử')
        tt.chuyen(self.cn, 'H002', tt.DA_CUU, '2026-12-14 09:00:00', 'thử')
        ma = [d.ma_ho for d in xep_hang.bang_uu_tien(self.cn, T10, 1)]
        self.assertEqual(ma, ['H004', 'H003', 'H005'])

    def test_che_do_hien_tat_ca(self):
        tt.chuyen(self.cn, 'H001', tt.AN_TOAN, '2026-12-14 09:00:00', 'thử')
        self.assertEqual(len(xep_hang.bang_uu_tien(self.cn, T10, 0)), 5)

    def test_bao_an_toan_qua_lau_thi_hien_lai_de_hoi_lai(self):
        tt.chuyen(self.cn, 'H005', tt.AN_TOAN, '2026-12-14 08:30:00', 'thử')
        som = [d.ma_ho for d in xep_hang.bang_uu_tien(self.cn, '2026-12-14 12:00:00', 1)]
        muon = xep_hang.bang_uu_tien(self.cn, '2026-12-14 15:00:00', 1)
        self.assertNotIn('H005', som)
        self.assertEqual(muon[-1].ma_ho, 'H005')
        self.assertIn('cần hỏi lại', muon[-1].ly_do)

    def test_so_gio_tinh_bang_so_nguyen_nen_lam_tron_nhu_nhau_tren_moi_may(self):
        # 15 phút = 0,25 giờ -> 0,3 ; 14 phút 59 giây -> 0,2 (trước đây tính bằng số thực ra 0,2 cho cả hai)
        tt.chuyen(self.cn, 'H001', tt.CAN_CUU, '2026-12-14 09:45:00', 'thử')
        tt.chuyen(self.cn, 'H002', tt.CAN_CUU, '2026-12-14 09:45:01', 'thử')
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual([(d.ma_ho, d.gio) for d in bang[:2]], [('H001', 0.3), ('H002', 0.2)])

    def test_dong_co_dia_chi_va_thon(self):
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual((bang[0].dia_chi, bang[0].thon, bang[0].phuong_xa),
                         ('Số 5 hẻm 2', 'Thôn Bến Cũ', 'Phường Bắc Nha Trang'))
        self.assertEqual(xep_hang.dia_chi_day_du(bang[0]), 'Số 5 hẻm 2, Thôn Bến Cũ, Phường Bắc Nha Trang')
        self.assertEqual(xep_hang.dia_chi_day_du(bang[4]), 'Tổ 7')

    def test_tim_theo_vung_khong_can_go_dau_va_danh_so_lai(self):
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1, 'to 7')
        self.assertEqual([(d.thu_hang, d.ma_ho) for d in bang], [(1, 'H004'), (2, 'H005')])
        self.assertEqual([d.ma_ho for d in xep_hang.bang_uu_tien(self.cn, T10, 1, 'BẾN CŨ')], ['H001'])
        self.assertEqual([d.ma_ho for d in xep_hang.bang_uu_tien(self.cn, T10, 1, 'vung trung')], ['H001', 'H004'])
        self.assertEqual([d.ma_ho for d in xep_hang.bang_uu_tien(self.cn, T10, 1, 'tay nha trang')], ['H002', 'H003'])
        # "nha trang" khớp cả 4 hộ có phường, còn "phuong nha trang" chỉ khớp Phường Nha Trang (ở đây không có hộ nào)
        self.assertEqual(len(xep_hang.bang_uu_tien(self.cn, T10, 1, 'nha trang')), 4)
        self.assertEqual(xep_hang.bang_uu_tien(self.cn, T10, 1, 'phuong nha trang'), [])
        self.assertEqual(len(xep_hang.bang_uu_tien(self.cn, T10, 1, '  ')), 5)

    def test_ly_do_doc_duoc(self):
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual(bang[0].ly_do, 'người già ở một mình · vùng trũng')
        self.assertEqual(bang[1].ly_do, 'liệt/bệnh nặng · người già · vùng trũng')


class TestDemTrangThai(unittest.TestCase):
    def test_dem_du_6_trang_thai_ke_ca_bang_0(self):
        cn = csdl_mau(self)
        tt.chuyen(cn, 'H001', tt.CAN_CUU, '2026-12-14 09:00:00', 'thử')
        tt.chuyen(cn, 'H002', tt.KET, '2026-12-14 09:00:00', 'thử')
        self.assertEqual(xep_hang.dem_trang_thai(cn), [
            (tt.CAN_CUU, 'Cần cứu', 1), (tt.CHUA_CO_TIN, 'Chưa có tin', 3), (tt.KET, 'Kẹt, tạm an toàn', 1),
            (tt.DA_GIAO_DOI, 'Đã giao đội', 0), (tt.AN_TOAN, 'An toàn', 0), (tt.DA_CUU, 'Đã cứu', 0)])


class TestTinNguyCapLenTruoc(unittest.TestCase):
    """Lỗi D (tìm ra 16/12/2026): trong cùng nhóm, hộ có tin cầu cứu báo nguy cấp phải lên trước,
    dù điểm dễ tổn thương của hộ thấp hơn."""

    def setUp(self):
        self.cn = csdl_mau(self)

    def thu_tu_can_cuu(self, luc=T10):
        bang = xep_hang.bang_uu_tien(self.cn, luc, 1)
        return list(compress([d.ma_ho for d in bang], [d.trang_thai == tt.CAN_CUU for d in bang]))

    def test_tin_nguy_cap_dung_truoc_ho_diem_cao_hon(self):
        nhan_tin.ghi_nhan_tin(self.cn, 'cứu với, nước vào sân rồi, 0120000101', tt.CAN_CUU, '2026-12-14 09:00:00')
        nhan_tin.ghi_nhan_tin(self.cn, 'CỨU, nước tới mái, 0120000105', tt.CAN_CUU, '2026-12-14 09:00:00')
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual([d.ma_ho for d in bang[:2]], ['H005', 'H001'])   # điểm hộ: H005 = 1, H001 = 7
        self.assertEqual(bang[0].ly_do, 'tin báo NGUY CẤP')
        self.assertNotIn('NGUY CẤP', bang[1].ly_do)

    def test_tin_nguy_cap_cua_dot_lu_truoc_khong_con_tinh(self):
        nhan_tin.ghi_nhan_tin(self.cn, 'CỨU, nước tới mái, 0120000105', tt.CAN_CUU, '2026-12-14 09:00:00')
        csdl.bat_dau_dot_lu(self.cn, '2026-12-14 09:30:00')
        nhan_tin.ghi_nhan_tin(self.cn, 'cứu, 0120000105', tt.CAN_CUU, '2026-12-14 09:40:00')
        nhan_tin.ghi_nhan_tin(self.cn, 'cứu, 0120000101', tt.CAN_CUU, '2026-12-14 09:40:00')
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual([d.ma_ho for d in bang[:2]], ['H001', 'H005'])

    def test_tin_bao_an_toan_khong_lam_ho_thanh_nguy_cap(self):
        nhan_tin.ghi_nhan_tin(self.cn, 'nhà ổn, chỉ hết pin, 0120000105', tt.AN_TOAN, '2026-12-14 09:00:00')
        nhan_tin.ghi_nhan_tin(self.cn, 'cứu, 0120000105', tt.CAN_CUU, '2026-12-14 09:30:00')
        nhan_tin.ghi_nhan_tin(self.cn, 'cứu, 0120000101', tt.CAN_CUU, '2026-12-14 09:30:00')
        self.assertEqual(self.thu_tu_can_cuu(), ['H001', 'H005'])


class TestHoKet(unittest.TestCase):
    """Thứ tự cứu: Cần cứu -> Chưa có tin -> Kẹt, tạm an toàn -> Đã giao đội -> (An toàn đã lâu).
    Hộ kẹt chỉ được coi là an toàn trong 1,5 giờ kể từ lần xác nhận. Quá hạn mà chưa hỏi lại thì
    không còn gì bảo đảm hộ đó an toàn: hộ lên đầu nhóm "Chưa có tin" (chỉ sau hộ đang cần cứu)."""

    def setUp(self):
        self.cn = csdl_mau(self)

    def test_ket_dung_sau_ho_im_lang_va_truoc_ho_da_giao_doi(self):
        tt.chuyen(self.cn, 'H001', tt.CAN_CUU, '2026-12-14 09:30:00', 'thử')
        tt.chuyen(self.cn, 'H002', tt.KET, '2026-12-14 09:30:00', 'thử')
        tt.giao_doi(self.cn, 'H003', 'Đội 1', '2026-12-14 09:30:00')
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual([(d.ma_ho, d.trang_thai) for d in bang],
                         [('H001', tt.CAN_CUU), ('H004', tt.CHUA_CO_TIN), ('H005', tt.CHUA_CO_TIN),
                          ('H002', tt.KET), ('H003', tt.DA_GIAO_DOI)])

    def test_ket_con_han_thi_ghi_gio_phai_hoi_lai(self):
        tt.chuyen(self.cn, 'H002', tt.KET, '2026-12-14 09:30:00', 'thử')
        d = dong_cua(xep_hang.bang_uu_tien(self.cn, T10, 1), 'H002')
        self.assertEqual(d.ten_trang_thai, 'Kẹt, tạm an toàn')
        self.assertTrue(d.ly_do.startswith('kẹt, hỏi lại trước 11:00'), d.ly_do)

    def test_ket_qua_1_5_gio_chua_hoi_lai_thi_len_dau_nhom_chua_co_tin(self):
        tt.chuyen(self.cn, 'H001', tt.CAN_CUU, '2026-12-14 09:50:00', 'thử')
        tt.chuyen(self.cn, 'H005', tt.KET, '2026-12-14 08:30:00', 'thử')     # đến 10:00 là tròn 1,5 giờ
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual([d.ma_ho for d in bang], ['H001', 'H005', 'H004', 'H002', 'H003'])
        self.assertEqual(bang[1].ten_trang_thai, 'Kẹt, tạm an toàn')
        self.assertTrue(bang[1].ly_do.startswith('kẹt, quá 1,5 giờ chưa hỏi lại'), bang[1].ly_do)
        self.assertNotIn('hỏi lại trước', bang[1].ly_do)

    def test_ket_chua_toi_han_thi_chua_len(self):
        tt.chuyen(self.cn, 'H005', tt.KET, '2026-12-14 08:31:00', 'thử')     # đến 10:00 mới 1 giờ 29 phút
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual(bang[-1].ma_ho, 'H005')

    def test_ho_ket_gui_tin_cau_cuu_thi_len_dau_ngay(self):
        tt.chuyen(self.cn, 'H005', tt.KET, '2026-12-14 09:30:00', 'thử')
        nhan_tin.ghi_nhan_tin(self.cn, 'nước lên nữa rồi, cứu, 0120000105', tt.CAN_CUU, '2026-12-14 09:40:00')
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual((bang[0].ma_ho, bang[0].trang_thai), ('H005', tt.CAN_CUU))

    def test_ghi_tin_loai_ket_thi_ho_thanh_ket(self):
        nhan_tin.ghi_nhan_tin(self.cn, 'kẹt trên gác, tạm ổn, 0120000102', tt.KET, '2026-12-14 09:30:00')
        d = dong_cua(xep_hang.bang_uu_tien(self.cn, T10, 1), 'H002')
        self.assertEqual(d.trang_thai, tt.KET)
        self.assertNotIn('NGUY CẤP', d.ly_do)      # chỉ tin CẦN CỨU mới đẩy hộ lên vì nguy cấp


def _dong(cn, bay_gio, ma_ho, hien=1, tim=''):
    cac = xep_hang.bang_uu_tien(cn, bay_gio, hien, tim)
    return next(compress(cac, [d.ma_ho == ma_ho for d in cac]), None)


class TestMocSauGioHoiLaiAnToan(unittest.TestCase):
    """Soát chéo 17/12/2026: mốc 6 giờ của hộ "An toàn" chưa được bài nào chặn đúng giây (đổi >= thành > vẫn qua)."""

    def test_dung_6_gio_thi_hien_lai_con_thieu_1_giay_thi_chua(self):
        cn = csdl_mau(self)
        tt.chuyen(cn, 'H001', tt.AN_TOAN, '2026-12-14 08:30:00', 'ổn')
        self.assertIsNone(_dong(cn, '2026-12-14 14:29:59', 'H001'))
        self.assertIsNotNone(_dong(cn, '2026-12-14 14:30:00', 'H001'))


class TestTimVungTheoTungTu(unittest.TestCase):
    """Soát chéo 17/12/2026: ô tìm từng so cả cụm như một chuỗi con: "tổ 7" ra cả "Tổ 70", còn "Nam Nha Trang,
    Tổ 7" không ra hộ nào. Nay số tổ khớp nguyên số, các điều kiện ngăn bằng dấu phẩy."""

    def setUp(self):
        self.cn = csdl_mau(self)
        csdl.nhap_ho(self.cn, (('H006', 'Chị F', '0120000106', '', '', 'Tổ 70', 2, 0, 0, 0, 0, 0, '', 1,
                                'Phường Nam Nha Trang'),))

    def ma(self, tim):
        return [d.ma_ho for d in xep_hang.bang_uu_tien(self.cn, '2026-12-14 10:00:00', 1, tim)]

    def test_so_to_khop_nguyen_so(self):
        self.assertEqual(self.ma('to 7'), ['H004', 'H005'])
        self.assertEqual(self.ma('tổ 70'), ['H006'])

    def test_nhieu_tu_o_cac_cot_khac_nhau(self):
        self.assertEqual(self.ma('tổ 7, nam'), ['H004'])
        self.assertEqual(self.ma('Nam Nha Trang, Tổ 7'), ['H004'])

    def test_ten_phuong_khong_lan_sang_phuong_co_cung_chu(self):
        self.assertEqual(self.ma('phường nam nha trang'), ['H004', 'H006'])
        self.assertEqual(self.ma('phuong nha trang'), [])

    def test_dang_go_do_tu_cuoi_van_hien(self):
        self.assertEqual(self.ma('thon ben c'), ['H001'])

    def test_mot_phan_so_dien_thoai_van_tim_duoc(self):
        self.assertEqual(self.ma('0120000106'), ['H006'])
        self.assertEqual(len(self.ma('01200001')), 6)


class TestGioLechVaQuaNuaDem(unittest.TestCase):
    """Soát chéo 17/12/2026."""

    def setUp(self):
        self.cn = csdl_mau(self)

    def test_gio_ghi_sau_gio_may_thi_khong_ra_so_am_va_ket_coi_nhu_qua_han(self):
        # Đồng hồ máy bị chỉnh lùi: không biết đã chờ bao lâu, nên coi như phải hỏi lại ngay.
        tt.chuyen(self.cn, 'H001', tt.KET, '2026-12-14 12:00:00', 'kẹt')
        d = _dong(self.cn, '2026-12-14 10:00:00', 'H001')
        self.assertEqual(d.gio, 0.0)
        self.assertIn('quá 1,5 giờ chưa hỏi lại', d.ly_do)

    def test_an_toan_ghi_sau_gio_may_thi_hien_lai_de_hoi(self):
        tt.chuyen(self.cn, 'H001', tt.AN_TOAN, '2026-12-14 12:00:00', 'ổn')
        self.assertIsNotNone(_dong(self.cn, '2026-12-14 10:00:00', 'H001'))

    def test_han_hoi_lai_sang_ngay_hom_sau_thi_ghi_ca_ngay(self):
        tt.chuyen(self.cn, 'H001', tt.KET, '2026-12-14 23:30:00', 'kẹt')
        self.assertIn('hỏi lại trước 01:00 15/12', _dong(self.cn, '2026-12-14 23:40:00', 'H001').ly_do)
        self.assertIn('hỏi lại trước 01:00 ·', _dong(self.cn, '2026-12-15 00:10:00', 'H001').ly_do)


class TestDauHieuTrongTinVaTrongSo(unittest.TestCase):
    """Tác giả quyết định (17/12/2026): bà bầu, người liệt hay có bệnh được ưu tiên ngang người già và trẻ em;
    dấu hiệu trong tin đã gắn vào hộ (đợt lũ này) được tính như cột tương ứng trong danh sách hộ."""

    def test_bon_nhom_de_ton_thuong_cung_trong_so(self):
        self.assertEqual((trong_so.GIA, trong_so.TRE, trong_so.BAU), (trong_so.LIET,) * 3)

    def test_tin_bao_ba_bau_hay_nguoi_liet_cong_diem_nhu_cot_trong_danh_sach(self):
        cn = csdl_mau(self)
        truoc = _dong(cn, T10, 'H005').diem
        nhan_tin.ghi_nhan_tin(cn, 'nhà có bà bầu sắp sinh và ông nằm liệt, nước vào nhà, 0120000105', tt.CAN_CUU,
                              '2026-12-14 09:00:00')
        d = _dong(cn, T10, 'H005')
        self.assertEqual(d.diem, truoc + trong_so.BAU + trong_so.LIET)
        self.assertIn('bà bầu', d.ly_do)
        self.assertIn('liệt/bệnh nặng', d.ly_do)

    def test_da_co_trong_danh_sach_thi_khong_cong_hai_lan(self):
        cn = csdl_mau(self)
        truoc = _dong(cn, T10, 'H003').diem                   # H003 đã có cột bà bầu
        nhan_tin.ghi_nhan_tin(cn, 'nhà có bà bầu, 0120000103', tt.CAN_CUU, '2026-12-14 09:00:00')
        self.assertEqual(_dong(cn, T10, 'H003').diem, truoc)

    def test_tin_cua_dot_lu_truoc_khong_tinh(self):
        cn = csdl_mau(self)
        nhan_tin.ghi_nhan_tin(cn, 'nhà có bà bầu, 0120000105', tt.CAN_CUU, '2026-12-14 09:00:00')
        csdl.bat_dau_dot_lu(cn, '2026-12-14 09:30:00')
        self.assertNotIn('bà bầu', _dong(cn, T10, 'H005').ly_do)


class TestDaGiaoDoiLauKhongCoTin(unittest.TestCase):
    """Tác giả quyết định (17/12/2026): hộ đã giao đội lâu không có tin thì vẫn phải hỏi lại. Quá
    GIO_HOI_LAI_GIAO_DOI giờ chưa có tin thì hộ lên đầu nhóm "Chưa có tin", như hộ kẹt quá hạn."""

    def setUp(self):
        self.cn = csdl_mau(self)

    def test_qua_1_5_gio_thi_len_dau_nhom_chua_co_tin(self):
        tt.chuyen(self.cn, 'H001', tt.CAN_CUU, '2026-12-14 09:50:00', 'thử')
        tt.giao_doi(self.cn, 'H005', 'Đội 1', '2026-12-14 08:30:00')     # đến 10:00 là tròn 1,5 giờ
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual([d.ma_ho for d in bang], ['H001', 'H005', 'H004', 'H002', 'H003'])
        self.assertEqual((bang[1].ten_trang_thai, bang[1].doi), ('Đã giao đội', 'Đội 1'))
        self.assertTrue(bang[1].ly_do.startswith('đã giao đội, quá 1,5 giờ chưa có tin: hỏi lại đội'), bang[1].ly_do)

    def test_chua_toi_han_thi_o_nhom_da_giao_doi_va_ghi_gio_hoi_lai(self):
        tt.giao_doi(self.cn, 'H005', 'Đội 1', '2026-12-14 08:31:00')     # đến 10:00 mới 1 giờ 29 phút
        bang = xep_hang.bang_uu_tien(self.cn, T10, 1)
        self.assertEqual(bang[-1].ma_ho, 'H005')
        self.assertTrue(bang[-1].ly_do.startswith('đã giao đội, hỏi lại trước 10:01'), bang[-1].ly_do)

    def test_hoi_lai_xong_giao_lai_doi_thi_tinh_lai_gio(self):
        tt.giao_doi(self.cn, 'H005', 'Đội 1', '2026-12-14 08:00:00')
        tt.giao_doi(self.cn, 'H005', 'Đội 1', '2026-12-14 09:45:00')
        self.assertEqual(xep_hang.bang_uu_tien(self.cn, T10, 1)[-1].ma_ho, 'H005')
