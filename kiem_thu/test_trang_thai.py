import unittest

from loi import csdl
from loi import trang_thai as tt
from kiem_thu.mau import csdl_mau, trang_thai_cua


def so_dong_nhat_ky(cn):
    return cn.execute('SELECT COUNT(*) FROM nhat_ky').fetchone()[0]


class TestChuyenTrangThai(unittest.TestCase):
    def setUp(self):
        self.cn = csdl_mau(self)

    def test_chuyen_duoc_phep_thi_doi_trang_thai_va_ghi_nhat_ky(self):
        truoc = so_dong_nhat_ky(self.cn)
        so = tt.chuyen(self.cn, 'H001', tt.CAN_CUU, '2026-12-14 09:00:00', 'thử')
        self.assertEqual(so, 1)
        self.assertEqual(trang_thai_cua(self.cn, 'H001'), tt.CAN_CUU)
        self.assertEqual(so_dong_nhat_ky(self.cn), truoc + 1)
        dong = self.cn.execute('SELECT tu, den FROM nhat_ky ORDER BY id DESC LIMIT 1').fetchone()
        self.assertEqual(dong, (tt.CHUA_CO_TIN, tt.CAN_CUU))

    def test_chuyen_duoc_phep_thi_cap_nhat_luc_co_tin_cuoi(self):
        tt.chuyen(self.cn, 'H001', tt.AN_TOAN, '2026-12-14 09:30:00', 'thử')
        lan_cuoi = self.cn.execute("SELECT lan_cuoi FROM ho WHERE ma_ho = 'H001'").fetchone()[0]
        self.assertEqual(lan_cuoi, '2026-12-14 09:30:00')

    def test_chuyen_khong_duoc_phep_thi_giu_nguyen_va_khong_ghi_nhat_ky(self):
        tt.chuyen(self.cn, 'H001', tt.AN_TOAN, '2026-12-14 09:00:00', 'thử')
        truoc = so_dong_nhat_ky(self.cn)
        so = tt.chuyen(self.cn, 'H001', tt.DA_CUU, '2026-12-14 09:10:00', 'thử')
        self.assertEqual(so, 0)
        self.assertEqual(trang_thai_cua(self.cn, 'H001'), tt.AN_TOAN)
        self.assertEqual(so_dong_nhat_ky(self.cn), truoc)

    def test_khong_tay_chuyen_ve_chua_co_tin(self):
        tt.chuyen(self.cn, 'H001', tt.CAN_CUU, '2026-12-14 09:00:00', 'thử')
        self.assertEqual(tt.chuyen(self.cn, 'H001', tt.CHUA_CO_TIN, '2026-12-14 09:10:00', 'thử'), 0)

    def test_ma_ho_khong_ton_tai(self):
        self.assertEqual(tt.chuyen(self.cn, 'KHONG_CO', tt.CAN_CUU, '2026-12-14 09:00:00', 'thử'), 0)

    def test_giao_doi_ghi_ten_doi(self):
        so = tt.giao_doi(self.cn, 'H002', 'Đội 1', '2026-12-14 09:00:00')
        self.assertEqual(so, 1)
        dong = self.cn.execute("SELECT trang_thai, doi FROM ho WHERE ma_ho = 'H002'").fetchone()
        self.assertEqual(dong, (tt.DA_GIAO_DOI, 'Đội 1'))

    def test_giao_doi_khong_duoc_phep_thi_khong_doi_ten_doi(self):
        tt.chuyen(self.cn, 'H002', tt.DA_CUU, '2026-12-14 09:00:00', 'thử')
        self.assertEqual(tt.giao_doi(self.cn, 'H002', 'Đội 2', '2026-12-14 09:10:00'), 0)
        dong = self.cn.execute("SELECT trang_thai, doi FROM ho WHERE ma_ho = 'H002'").fetchone()
        self.assertEqual(dong, (tt.DA_CUU, ''))

    def test_roi_da_giao_doi_thi_bo_ten_doi_cu(self):
        # Soát chéo 17/12/2026: tên đội cũ từng còn hiện (cả trong CSV gửi đội) sau khi hộ báo cần cứu lại,
        # người đọc tưởng đội đang tới.
        tt.giao_doi(self.cn, 'H002', 'Đội 1', '2026-12-14 09:00:00')
        tt.chuyen(self.cn, 'H002', tt.CAN_CUU, '2026-12-14 09:30:00', 'tin #9')
        self.assertEqual(self.cn.execute("SELECT doi FROM ho WHERE ma_ho = 'H002'").fetchone(), ('',))

    def test_da_cuu_thi_giu_ten_doi_da_cuu(self):
        tt.giao_doi(self.cn, 'H002', 'Đội 1', '2026-12-14 09:00:00')
        tt.chuyen(self.cn, 'H002', tt.DA_CUU, '2026-12-14 10:00:00', 'đã cứu')
        self.assertEqual(self.cn.execute("SELECT doi FROM ho WHERE ma_ho = 'H002'").fetchone(), ('Đội 1',))


class TestBatDauDotLu(unittest.TestCase):
    def test_dat_lai_moi_ho_ve_chua_co_tin(self):
        cn = csdl_mau(self)
        tt.giao_doi(cn, 'H002', 'Đội 1', '2026-12-14 09:00:00')
        tt.chuyen(cn, 'H001', tt.AN_TOAN, '2026-12-14 09:00:00', 'thử')
        csdl.bat_dau_dot_lu(cn, '2026-12-20 07:00:00')
        dong = cn.execute('SELECT DISTINCT trang_thai, lan_cuoi, doi FROM ho').fetchall()
        self.assertEqual(dong, [(tt.CHUA_CO_TIN, '2026-12-20 07:00:00', '')])
        self.assertEqual(csdl.luc_bat_dau(cn), '2026-12-20 07:00:00')

    def test_nhat_ky_doc_duoc_ten_trang_thai(self):
        cn = csdl_mau(self)
        tt.chuyen(cn, 'H003', tt.CAN_CUU, '2026-12-14 09:00:00', 'tin #1')
        moi_nhat = csdl.nhat_ky(cn, 1)[0]
        self.assertEqual(moi_nhat, ('2026-12-14 09:00:00', 'H003', 'Chưa có tin', 'Cần cứu', 'tin #1'))


class TestKetTamAnToan(unittest.TestCase):
    """Hộ kẹt, tạm an toàn: người trực đã xác nhận hộ an toàn TẠI LÚC HỎI nhưng chưa cứu ra được.
    Ai cũng có thể rơi vào cảnh này, và từ đó đi tiếp sang mọi trạng thái khác (trừ "Chưa có tin")."""

    def setUp(self):
        self.cn = csdl_mau(self)

    def dat(self, ma_ho, trang_thai):
        self.cn.execute('UPDATE ho SET trang_thai = ? WHERE ma_ho = ?', (trang_thai, ma_ho))

    def test_moi_trang_thai_deu_chuyen_sang_ket_duoc(self):
        # chưa có tin, an toàn rồi nước lên, đang cần cứu, đội chưa vào được, đã cứu nhưng quay về nhà
        for tu in (tt.CHUA_CO_TIN, tt.AN_TOAN, tt.CAN_CUU, tt.DA_GIAO_DOI, tt.DA_CUU, tt.KET):
            with self.subTest(tu=tu):
                self.dat('H001', tu)
                self.assertEqual(tt.chuyen(self.cn, 'H001', tt.KET, '2026-12-14 09:00:00', 'thử'), 1)
                self.assertEqual(trang_thai_cua(self.cn, 'H001'), tt.KET)

    def test_tu_ket_di_tiep_duoc_nhung_khong_ve_chua_co_tin(self):
        for den in (tt.CAN_CUU, tt.DA_GIAO_DOI, tt.AN_TOAN, tt.DA_CUU):
            with self.subTest(den=den):
                self.dat('H001', tt.KET)
                self.assertEqual(tt.chuyen(self.cn, 'H001', den, '2026-12-14 09:00:00', 'thử'), 1)
        self.dat('H001', tt.KET)
        self.assertEqual(tt.chuyen(self.cn, 'H001', tt.CHUA_CO_TIN, '2026-12-14 09:00:00', 'thử'), 0)

    def test_xac_nhan_lai_thi_tinh_lai_gio_hoi_lai(self):
        tt.chuyen(self.cn, 'H001', tt.KET, '2026-12-14 09:00:00', 'gọi lại: ở gác, tạm an toàn')
        tt.chuyen(self.cn, 'H001', tt.KET, '2026-12-14 10:15:00', 'gọi lại lần 2')
        lan_cuoi = self.cn.execute("SELECT lan_cuoi FROM ho WHERE ma_ho = 'H001'").fetchone()[0]
        self.assertEqual(lan_cuoi, '2026-12-14 10:15:00')

    def test_nhat_ky_ghi_ten_trang_thai_ket(self):
        tt.chuyen(self.cn, 'H002', tt.KET, '2026-12-14 09:00:00', 'tin #3')
        self.assertEqual(csdl.nhat_ky(self.cn, 1)[0],
                         ('2026-12-14 09:00:00', 'H002', 'Chưa có tin', 'Kẹt, tạm an toàn', 'tin #3'))

    def test_ten_trang_thai_de_hien(self):
        self.assertEqual([tt.ten(m) for m in (tt.KET, tt.CAN_CUU, tt.AN_TOAN)],
                         ['Kẹt, tạm an toàn', 'Cần cứu', 'An toàn'])
