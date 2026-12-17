"""Kiểm thử bộ tách tin cầu cứu. Chạy: python -m unittest discover -s kiem_thu -t ."""
import time
import unicodedata
import unittest

from loi import tach_tin, trong_so


class TestBoDau(unittest.TestCase):
    def test_bo_dau_doi_d_va_chu_thuong(self):
        self.assertEqual(tach_tin.bo_dau('Cứu Với ĐI'), 'cuu voi di')


class TestSoDienThoai(unittest.TestCase):
    def test_so_viet_lien(self):
        self.assertEqual(tach_tin.tim_sdt('gọi 0120000101 nhé'), ('0120000101',))

    def test_so_co_dau_cach_cham_gach(self):
        self.assertEqual(
            tach_tin.tim_sdt('0120 000 101, 0120.000.102 hoặc 0120-000-103'),
            ('0120000101', '0120000102', '0120000103'))

    def test_dau_so_84(self):
        self.assertEqual(tach_tin.tim_sdt('SĐT +84 120 000 105'), ('0120000105',))

    def test_bo_so_trung_va_sap_xep(self):
        self.assertEqual(
            tach_tin.tim_sdt('0120000109, gọi 0120000101 hoặc lại 0120 000 109'),
            ('0120000101', '0120000109'))

    def test_khong_lay_day_so_dai_hon_10_chu_so(self):
        self.assertEqual(tach_tin.tim_sdt('mã đơn 012000010199'), ())

    def test_chuan_hoa_sdt(self):
        self.assertEqual(tach_tin.chuan_hoa_sdt(' +84 120-000-101 '), '0120000101')
        self.assertEqual(tach_tin.chuan_hoa_sdt(''), '')


class TestSoNguoi(unittest.TestCase):
    def test_tong_so_nguoi_neu_ro_thi_lay_tong(self):
        self.assertEqual(tach_tin.phan_tich('nhà có 5 người, trong đó 2 cháu nhỏ').so_nguoi, 5)

    def test_khong_neu_tong_thi_cong_cac_nhom(self):
        self.assertEqual(tach_tin.phan_tich('có 2 cụ già và 1 em bé').so_nguoi, 3)

    def test_viet_tat_khong_dau(self):
        self.assertEqual(tach_tin.phan_tich('nha co 3 ng').so_nguoi, 3)

    def test_khong_dem_nham_so_dien_thoai_va_so_ngay(self):
        self.assertEqual(tach_tin.phan_tich('gọi 0120000101 người nhà, mất điện 2 ngày').so_nguoi, 0)

    def test_vo_chong_la_hai_nguoi(self):
        self.assertEqual(tach_tin.phan_tich('2 vợ chồng già trên nóc nhà').so_nguoi, 2)


class TestDauHieu(unittest.TestCase):
    def test_nguoi_gia_theo_tuoi(self):
        self.assertEqual(tach_tin.phan_tich('mẹ tôi 85 tuổi').gia, 1)

    def test_tre_nho_theo_tuoi_khi_viet_khong_dau(self):
        self.assertEqual(tach_tin.phan_tich('co be 3 tuoi').tre, 1)

    def test_dia_danh_bau_duc_khong_phai_ba_bau(self):
        self.assertEqual(tach_tin.phan_tich('mắc kẹt ở đập tràn Bầu Đục').bau, 0)

    def test_sap_sinh_la_ba_bau_nhung_khong_phai_nguy_cap(self):
        kq = tach_tin.phan_tich('vợ em sắp sinh')
        self.assertEqual((kq.bau, kq.nguy_cap), (1, 0))

    def test_toi_co_khong_bi_hieu_nham_la_nuoc_toi_co(self):
        self.assertEqual(tach_tin.phan_tich('toi co 2 con nho').nguy_cap, 0)

    def test_thon_ben_cu_khong_bi_hieu_nham_la_cu_gia(self):
        self.assertEqual(tach_tin.phan_tich('nha o thon ben cu').gia, 0)

    def test_ngap_mai_la_nguy_cap(self):
        self.assertEqual(tach_tin.phan_tich('nuoc ngap mai roi').nguy_cap, 1)

    def test_do_sau_tu_1m5_la_nguy_cap(self):
        # Soát chéo 17/12/2026: ngưỡng hạ từ 2 m xuống 1,6 m (nước ngang đầu người lớn, quá đầu trẻ em);
        # đọc thêm cách viết "180cm", "80 phân" và khoảng "2-3m" (lấy số lớn).
        for tin in ('nhà ngập 2,5m', 'nuoc ngap 1m8', 'nước ngập 180cm', 'ngập khoảng 2-3m', 'nước ngập 1,6m'):
            self.assertEqual(tach_tin.phan_tich(tin).nguy_cap, 1, tin)
        for tin in ('ngập khoảng 1m5, đã lên gác', 'nhà ngập 80 phân', 'nhà cách sông 500m'):
            self.assertEqual(tach_tin.phan_tich(tin).nguy_cap, 0, tin)

    def test_sau_sinh_tinh_la_ba_bau_san_phu(self):
        self.assertEqual(tach_tin.phan_tich('có bà đẻ cần đưa đi viện').bau, 1)
        self.assertEqual(tach_tin.phan_tich('vo em vua sinh hom qua').bau, 1)

    def test_cap_cuu_y_te_la_nguy_cap(self):
        self.assertEqual(tach_tin.phan_tich('ông bị ngã chảy máu nhiều').nguy_cap, 1)
        self.assertEqual(tach_tin.phan_tich('be sot cao co giat').nguy_cap, 1)

    def test_o_mot_minh(self):
        self.assertEqual(tach_tin.phan_tich('bà sống một mình').mot_minh, 1)

    def test_liet_benh(self):
        self.assertEqual(tach_tin.phan_tich('bố bị tai biến nằm một chỗ').liet, 1)


class TestDiem(unittest.TestCase):
    def test_diem_la_tong_trong_so(self):
        kq = tach_tin.phan_tich('cụ 80 tuổi sống một mình, nước tới mái, gọi 0120000101')
        self.assertEqual(kq.diem, trong_so.GIA + trong_so.MOT_MINH + trong_so.NGUY_CAP)

    def test_tu_5_nguoi_tro_len_duoc_cong_diem(self):
        kq = tach_tin.phan_tich('nhà có 6 người')
        self.assertEqual(kq.diem, trong_so.DONG_NGUOI)

    def test_tat_dinh_cung_dau_vao_cung_ket_qua(self):
        tin = 'Cứu! 2 cụ già, 1 em bé, nước tới mái, 0120 000 101'
        self.assertEqual(tach_tin.phan_tich(tin), tach_tin.phan_tich(tin))


class TestDoSauPhaiDiVoiChuNuoc(unittest.TestCase):
    """Lỗi A (tìm ra 16/12/2026): mọi "số + m" từng bị coi là độ sâu ngập, kể cả khoảng cách."""

    def test_khoang_cach_khong_phai_do_sau(self):
        for tin in ('nhà cách bờ sông 5m, 0120000101', 'nước sông cách nhà 5m', 'sau nhà 3m có cây đổ'):
            self.assertEqual(tach_tin.phan_tich(tin).nguy_cap, 0, tin)

    def test_do_sau_sau_chu_ngap_hoac_nuoc(self):
        for tin in ('nước ngập 2,5m', 'nước lên tới 2 mét', 'ngập sâu 2m5', 'nuoc ngap khoang 3m'):
            self.assertEqual(tach_tin.phan_tich(tin).nguy_cap, 1, tin)


class TestNguyHiemTucThoi(unittest.TestCase):
    """"Nguy cấp" gồm hai phần: nguy hiểm tức thời (nước tới cổ, bất tỉnh, sạt lở...) và bị kẹt / cô lập /
    mất liên lạc. Phần đầu dùng để hỏi lại người trực khi tin như vậy sắp được ghi là "An toàn" hoặc
    "Kẹt, tạm an toàn" (bấm nhầm nút là hộ bị xếp xuống thấp)."""

    def test_ket_co_lap_mat_lien_lac_la_nguy_cap_nhung_khong_nguy_hiem_tuc_thoi(self):
        for tin in ('nhà bị kẹt, cả nhà ở trên gác tạm ổn', 'mất sóng, gọi không được', 'bi co lap 2 ngay',
                    'chỉ hết pin thôi'):
            kq = tach_tin.phan_tich(tin)
            self.assertEqual((kq.nguy_cap, kq.nguy_hiem), (1, 0), tin)

    def test_nuoc_toi_co_bat_tinh_ngap_sau_la_nguy_hiem_tuc_thoi(self):
        for tin in ('nước tới cổ rồi', 'ông bị bất tỉnh', 'nha ngap 2,5m', 'đang ngồi trên mái tôn',
                    'co nguoi bi thuong'):
            kq = tach_tin.phan_tich(tin)
            self.assertEqual((kq.nguy_cap, kq.nguy_hiem), (1, 1), tin)

    def test_tin_binh_thuong_khong_nguy_hiem(self):
        kq = tach_tin.phan_tich('nhà ổn, cần nước uống')
        self.assertEqual((kq.nguy_cap, kq.nguy_hiem), (0, 0))


class TestSoatCheo17_12(unittest.TestCase):
    """Soát chéo 17/12/2026: tin nguy hiểm gõ không dấu, hoặc dán từ nơi lưu chữ ở dạng tổ hợp (NFD), từng bị
    bỏ sót, nên không hiện hộp hỏi lại khi lỡ ghi "An toàn"; vài câu hẹn giờ bình thường lại bị báo nguy hiểm."""

    def test_tin_dan_o_dang_to_hop_nfd_van_nhan_ra(self):
        tin = unicodedata.normalize('NFD', 'nước tới cổ rồi')
        self.assertEqual(tach_tin.phan_tich(tin).nguy_hiem, 1)

    def test_muc_nuoc_toi_co_nguc_dau_mai_khi_go_khong_dau(self):
        for tin in ('nuoc toi co roi cuu voi', 'nuoc len toi nguc', 'nuoc ngang nguc', 'nuoc den co',
                    'nuoc toi dau', 'ngap toi mai', 'ca nha len toi mai roi', 'ngập tới đầu'):
            self.assertEqual(tach_tin.phan_tich(tin).nguy_hiem, 1, tin)

    def test_ngat_hon_me_khong_tho_sap_nha(self):
        for tin in ('hôn mê', 'không thở được', 'tắt thở', 'bé bị ngạt nước', 'ba bi ngat', 'con ngat xiu roi',
                    'khong tho duoc', 'nha toi bi sap', 'hon me roi', 'chết đuối', 'nuoc len toi tang 2'):
            self.assertEqual(tach_tin.phan_tich(tin).nguy_hiem, 1, tin)

    def test_khong_ra_duoc_viet_tat_la_bi_co_lap(self):
        for tin in ('ngap ko ra dc', 'khong ra dc', 'goi ko duoc'):
            self.assertEqual(tach_tin.phan_tich(tin).nguy_cap, 1, tin)

    def test_hen_gio_binh_thuong_khong_bi_bao_nguy_hiem(self):
        for tin in ('hẹn tối mai gọi lại', 'đủ thức ăn đến mai', 'hen toi mai goi lai',
                    'đi qua đâu cũng ngập nhẹ', 'mất điện, ngắt điện từ sáng', 'toi co 2 con nho'):
            self.assertEqual(tach_tin.phan_tich(tin).nguy_hiem, 0, tin)

    def test_tin_rat_dai_van_tach_nhanh(self):
        bat_dau = time.perf_counter()
        tach_tin.phan_tich('nuoc ' * 20000)
        self.assertLess(time.perf_counter() - bat_dau, 1.0)
