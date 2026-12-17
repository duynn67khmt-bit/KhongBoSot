import unittest

from loi import csdl, nhan_tin
from loi import trang_thai as tt
from kiem_thu.mau import csdl_mau, trang_thai_cua

T = '2026-12-14 09:00:00'


class TestGhiNhanTin(unittest.TestCase):
    def setUp(self):
        self.cn = csdl_mau(self)

    def test_tin_khop_so_chinh_thi_cap_nhat_ho(self):
        ma_tin, khop, kq = nhan_tin.ghi_nhan_tin(
            self.cn, 'Cứu! có bé 3 tuổi, nước tới mái, 0120 000 102', tt.CAN_CUU, T)
        self.assertEqual(khop, ('H002',))
        self.assertEqual(trang_thai_cua(self.cn, 'H002'), tt.CAN_CUU)
        self.assertEqual(kq.nguy_cap, 1)
        self.assertEqual(nhan_tin.tin_chua_khop(self.cn), [])

    def test_tin_khop_so_phu(self):
        _, khop, _ = nhan_tin.ghi_nhan_tin(self.cn, 'gọi 0120000199', tt.CAN_CUU, T)
        self.assertEqual(khop, ('H003',))

    def test_tin_bao_an_toan(self):
        nhan_tin.ghi_nhan_tin(self.cn, 'Nhà 0120000101 đã an toàn', tt.AN_TOAN, T)
        self.assertEqual(trang_thai_cua(self.cn, 'H001'), tt.AN_TOAN)

    def test_tin_khong_khop_nam_trong_danh_sach_chua_khop(self):
        ma_tin, khop, _ = nhan_tin.ghi_nhan_tin(
            self.cn, 'SOS 5 người mắc kẹt, gọi 0129888001', tt.CAN_CUU, T)
        self.assertEqual(khop, ())
        chua_khop = nhan_tin.tin_chua_khop(self.cn)
        self.assertEqual([m.ma_tin for m in chua_khop], [ma_tin])
        self.assertEqual(chua_khop[0].sdt, '0129888001')
        self.assertEqual(chua_khop[0].so_nguoi, 5)

    def test_tin_chua_khop_xep_theo_diem_giam_dan(self):
        thap, _, _ = nhan_tin.ghi_nhan_tin(self.cn, 'cần nước uống, 0129888001', tt.CAN_CUU, T)
        cao, _, _ = nhan_tin.ghi_nhan_tin(self.cn, 'nước tới mái, có cụ già, 0129888002', tt.CAN_CUU, T)
        self.assertEqual([m.ma_tin for m in nhan_tin.tin_chua_khop(self.cn)], [cao, thap])

    def test_gan_tin_vao_ho(self):
        ma_tin, _, _ = nhan_tin.ghi_nhan_tin(self.cn, 'cứu nhà ông E, 0129888001', tt.CAN_CUU, T)
        nhan_tin.gan_tin_vao_ho(self.cn, ma_tin, 'H005', '2026-12-14 09:05:00')
        self.assertEqual(trang_thai_cua(self.cn, 'H005'), tt.CAN_CUU)
        self.assertEqual(nhan_tin.tin_chua_khop(self.cn), [])

    def test_tao_ho_moi_tu_tin(self):
        ma_tin, _, _ = nhan_tin.ghi_nhan_tin(self.cn, 'khách du lịch 3 người kẹt, 0129888003', tt.CAN_CUU, T)
        ma_ho = nhan_tin.tao_ho_tu_tin(self.cn, ma_tin, '2026-12-14 09:05:00')
        dong = self.cn.execute(
            'SELECT chu_ho, sdt, so_nguoi, trang_thai FROM ho WHERE ma_ho = ?', (ma_ho,)).fetchone()
        self.assertEqual(dong, ('(ngoài danh sách)', '0129888003', 3, tt.CAN_CUU))
        self.assertEqual(nhan_tin.tin_chua_khop(self.cn), [])

    def test_danh_dau_da_xu_ly(self):
        ma_tin, _, _ = nhan_tin.ghi_nhan_tin(self.cn, 'tin trùng, 0129888001', tt.CAN_CUU, T)
        nhan_tin.danh_dau_da_xu_ly(self.cn, ma_tin, 'trùng')
        self.assertEqual(nhan_tin.tin_chua_khop(self.cn), [])


class TestTinHaMucChiTuApKhiChacChan(unittest.TestCase):
    """Soát chéo 17/12/2026: tin "An toàn"/"Kẹt" từng được áp cho mọi hộ có số trong tin, kể cả số phụ (người
    thân) và số hàng xóm được nhắc tới, làm ẩn hộ chưa ai liên lạc được. Nay chỉ tự áp khi khớp đúng một hộ qua
    số chính (tin "An toàn" còn phải không có dấu hiệu kẹt / mất liên lạc); còn lại người trực xác nhận từng hộ.
    Tin "Cần cứu" vẫn áp cho mọi hộ khớp: báo thừa còn hơn sót."""

    def setUp(self):
        self.cn = csdl_mau(self)

    def test_tin_an_toan_chi_khop_so_phu_thi_chua_doi_va_cho_xac_nhan(self):
        ma_tin, khop, _ = nhan_tin.ghi_nhan_tin(self.cn, 'nhà tôi an toàn rồi, 0120000199', tt.AN_TOAN, T)
        self.assertEqual(khop, ())
        self.assertEqual(trang_thai_cua(self.cn, 'H003'), tt.CHUA_CO_TIN)
        self.assertEqual([h[0] for h in nhan_tin.ho_can_xac_nhan(self.cn, ma_tin)], ['H003'])
        self.assertEqual([m.ma_tin for m in nhan_tin.tin_chua_khop(self.cn)], [ma_tin])

    def test_tin_an_toan_nhac_so_hang_xom_thi_khong_tu_ap_ho_nao(self):
        ma_tin, khop, _ = nhan_tin.ghi_nhan_tin(
            self.cn, 'Nhà tôi an toàn. Nhà bên cạnh 0120000102 không gọi được. Số tôi 0120000101', tt.AN_TOAN, T)
        self.assertEqual(khop, ())
        self.assertEqual((trang_thai_cua(self.cn, 'H001'), trang_thai_cua(self.cn, 'H002')),
                         (tt.CHUA_CO_TIN, tt.CHUA_CO_TIN))
        self.assertEqual([h[0] for h in nhan_tin.ho_can_xac_nhan(self.cn, ma_tin)], ['H001', 'H002'])

    def test_tin_an_toan_chi_co_so_hang_xom_mat_lien_lac_thi_cho_xac_nhan(self):
        # Tin chỉ có số của hàng xóm: số khớp đúng một hộ qua số chính, nhưng chính tin nói hộ đó không gọi được.
        # Tin "an toàn" mà có dấu hiệu kẹt / mất liên lạc thì chưa chắc là tin của hộ có số trong tin.
        for noi_dung in ('Nhà tôi an toàn, nhà bên cạnh 0120000102 không gọi được',
                         'nha toi an toan, nha ben canh 0120000102 ko lien lac dc'):
            with self.subTest(noi_dung=noi_dung):
                cn = csdl_mau(self)
                ma_tin, khop, _ = nhan_tin.ghi_nhan_tin(cn, noi_dung, tt.AN_TOAN, T)
                self.assertEqual(khop, ())
                self.assertEqual(trang_thai_cua(cn, 'H002'), tt.CHUA_CO_TIN)
                self.assertEqual([h[0] for h in nhan_tin.ho_can_xac_nhan(cn, ma_tin)], ['H002'])

    def test_so_chinh_cua_ho_nay_la_so_phu_cua_ho_kia_thi_chi_tu_ap_ho_so_chinh(self):
        # Dữ liệu thật hay gặp: hộ ghi số của người thân ở hộ khác làm SĐT phụ.
        csdl.nhap_ho(self.cn, (('H006', 'Cụ F', '', '0120000102', '', 'Tổ 1', 1, 1, 0, 0, 1, 1, '', 3, ''),))
        ma_tin, khop, _ = nhan_tin.ghi_nhan_tin(self.cn, 'Nhà 0120000102 an toàn', tt.AN_TOAN, T)
        self.assertEqual(khop, ('H002',))
        self.assertEqual(trang_thai_cua(self.cn, 'H006'), tt.CHUA_CO_TIN)
        self.assertEqual([h[0] for h in nhan_tin.ho_can_xac_nhan(self.cn, ma_tin)], ['H006'])

    def test_tin_ket_khop_dung_mot_so_chinh_thi_tu_ap(self):
        ma_tin, khop, _ = nhan_tin.ghi_nhan_tin(self.cn, 'kẹt trên gác, 0120000102', tt.KET, T)
        self.assertEqual(khop, ('H002',))
        self.assertEqual(nhan_tin.ho_can_xac_nhan(self.cn, ma_tin), [])

    def test_tin_can_cuu_khop_nhieu_ho_va_so_phu_van_ap_het(self):
        _, khop, _ = nhan_tin.ghi_nhan_tin(self.cn, 'cứu, 0120000101 và 0120000199', tt.CAN_CUU, T)
        self.assertEqual(khop, ('H001', 'H003'))

    def test_xac_nhan_xong_thi_gan_tin_va_doi_trang_thai(self):
        ma_tin, _, _ = nhan_tin.ghi_nhan_tin(self.cn, 'nhà tôi an toàn rồi, 0120000199', tt.AN_TOAN, T)
        nhan_tin.gan_tin_vao_ho(self.cn, ma_tin, 'H003', T)
        self.assertEqual(trang_thai_cua(self.cn, 'H003'), tt.AN_TOAN)
        self.assertEqual(nhan_tin.ho_can_xac_nhan(self.cn, ma_tin), [])


class TestCacTinCuaHo(unittest.TestCase):
    """Bấm đúp vào hộ để đọc đủ mọi tin đã gắn: ô "Hộ đang chọn" chỉ có chỗ cho tin mới nhất, rút gọn."""

    def setUp(self):
        self.cn = csdl_mau(self)

    def test_moi_tin_da_gan_moi_nhat_truoc(self):
        nhan_tin.ghi_nhan_tin(self.cn, 'cứu, 0120000102', tt.CAN_CUU, '2026-12-14 08:00:00')
        nhan_tin.ghi_nhan_tin(self.cn, 'đã lên gác, 0120000102', tt.KET, '2026-12-14 09:00:00')
        nhan_tin.ghi_nhan_tin(self.cn, 'cứu, 0120000101', tt.CAN_CUU, '2026-12-14 09:30:00')
        self.assertEqual(nhan_tin.cac_tin_cua_ho(self.cn, 'H002'),
                         [('2026-12-14 09:00:00', tt.KET, 'đã lên gác, 0120000102'),
                          ('2026-12-14 08:00:00', tt.CAN_CUU, 'cứu, 0120000102')])
        self.assertEqual(nhan_tin.cac_tin_cua_ho(self.cn, 'H003'), [])


class TestTaoHoTuTin(unittest.TestCase):
    """Soát chéo 17/12/2026: mã 'N' + số tin có thể trùng mã xã đã đặt (N0001); trước đây tin người lạ bị gắn vào
    hộ có sẵn. Nhiều tin cùng một số thì chỉ tạo một hộ."""

    def setUp(self):
        self.cn = csdl_mau(self)

    def test_ma_ho_moi_khong_de_len_ho_co_san(self):
        csdl.nhap_ho(self.cn, (('N0001', 'Cụ Lựu', '0120000301', '', '', 'Tổ 1', 1, 1, 0, 0, 1, 1, '', 3, ''),))
        ma_tin, _, _ = nhan_tin.ghi_nhan_tin(self.cn, 'khách du lịch kẹt, 0129888003', tt.CAN_CUU, T)
        self.assertEqual(ma_tin, 1)
        ma_ho = nhan_tin.tao_ho_tu_tin(self.cn, ma_tin, T)
        self.assertNotEqual(ma_ho, 'N0001')
        self.assertEqual(self.cn.execute('SELECT chu_ho, sdt, trang_thai FROM ho WHERE ma_ho = ?',
                                         ('N0001',)).fetchone(), ('Cụ Lựu', '0120000301', tt.CHUA_CO_TIN))
        self.assertEqual(self.cn.execute('SELECT sdt, trang_thai FROM ho WHERE ma_ho = ?', (ma_ho,)).fetchone(),
                         ('0129888003', tt.CAN_CUU))

    def test_nhieu_tin_cung_so_chi_tao_mot_ho(self):
        a, _, _ = nhan_tin.ghi_nhan_tin(self.cn, 'khách kẹt, 0129888004', tt.CAN_CUU, T)
        b, _, _ = nhan_tin.ghi_nhan_tin(self.cn, 'vẫn chưa ai tới, 0129888004', tt.CAN_CUU, '2026-12-14 09:30:00')
        c, _, _ = nhan_tin.ghi_nhan_tin(self.cn, 'nhà ai đó kẹt, không có số', tt.CAN_CUU, T)
        tao = nhan_tin.tao_ho_tu_cac_tin(self.cn, [a, b, c], '2026-12-14 09:40:00')
        self.assertEqual(len(tao), 2)
        self.assertEqual(nhan_tin.tin_chua_khop(self.cn), [])
        self.assertEqual(self.cn.execute("SELECT COUNT(*) FROM ho WHERE sdt = '0129888004'").fetchone(), (1,))
