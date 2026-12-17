import os
import unittest

from loi import csdl, nhap_ds, trang_thai
from kiem_thu.mau import T_BAT_DAU, thu_muc_tam

TIEU_DE = ('ma_ho,chu_ho,sdt,sdt_phu,dia_chi,thon,so_nguoi,nguoi_gia,tre_nho,ba_bau,'
           'liet_giuong,song_mot_minh,loai_vung,muc_vung\n')


def doc(van_ban):
    return nhap_ds.doc_csv(van_ban.encode('utf-8'))


class TestTepExcelKieuAnsi(unittest.TestCase):
    # Excel trên Windows tiếng Việt, chọn "CSV (Comma delimited)" thay vì "CSV UTF-8", lưu bằng mã
    # Windows-1258: dấu thanh là ký tự tách rời. Byte dưới đây là đúng nội dung
    # "Mã hộ,Họ tên,Số điện thoại,Thôn/Tổ" / "H001,Nguyễn Thị Bến,0120000101,Thôn Bến Cũ" ở mã đó.
    TEP = (b'Ma\xde h\xf4\xf2,Ho\xf2 t\xean,S\xf4\xec \xf0i\xea\xf2n thoa\xf2i,Th\xf4n/T\xf4\xd2\r\n'
           b'H001,Nguy\xea\xden Thi\xf2 B\xea\xecn,0120000101,Th\xf4n B\xea\xecn Cu\xde\r\n')

    def test_doc_dung_tieu_de_va_chu_co_dau(self):
        self.assertEqual([(h[0], h[1], h[2], h[5]) for h in nhap_ds.doc_csv(self.TEP)],
                         [('H001', 'Nguyễn Thị Bến', '0120000101', 'Thôn Bến Cũ')])

    def test_tep_utf8_khong_bi_doc_nham_thanh_ma_khac(self):
        self.assertEqual([h[1] for h in doc('Mã hộ,Họ tên\r\nH001,Nguyễn Thị Bến\r\n')], ['Nguyễn Thị Bến'])


class TestDocCsv(unittest.TestCase):
    def test_bo_dong_tieu_de_va_chuan_hoa(self):
        self.assertEqual(doc('﻿' + TIEU_DE +
                             'H001, Bà A ,0120 000 101,,Số 5 hẻm 2,Thôn Bến Cũ,1 người,1,0,0,0,1,vùng trũng,3\n'), [
            ('H001', 'Bà A', '0120000101', '', 'Số 5 hẻm 2', 'Thôn Bến Cũ', 1, 1, 0, 0, 0, 1, 'vùng trũng', 3, '')])

    def test_tieu_de_tieng_viet_co_dau_thu_tu_bat_ky(self):
        self.assertEqual(doc('Số nhân khẩu,Địa chỉ,Họ tên chủ hộ,Mã hộ,Số điện thoại,Thôn/Tổ\n'
                             '4,12 Lê Lợi,Trần Văn B,H002,0120 000 102,Tổ 3\n'), [
            ('H002', 'Trần Văn B', '0120000102', '', '12 Lê Lợi', 'Tổ 3', 4, 0, 0, 0, 0, 0, '', 1, '')])

    def test_cot_khong_dung_den_nhu_cccd_bi_bo_qua(self):
        hang = doc('Mã hộ,Họ tên,Số CCCD,Ngày sinh,Số điện thoại\n'
                   'H003,Lê Thị C,012345678901,01/01/1950,0120000103\n')
        self.assertEqual(hang, [('H003', 'Lê Thị C', '0120000103', '', '', '', 0, 0, 0, 0, 0, 0, '', 1, '')])
        self.assertNotIn('012345678901', str(hang))
        self.assertNotIn('1950', str(hang))

    def test_thieu_ma_ho_thi_tu_danh_ma_theo_so_dien_thoai(self):
        hang = doc('Họ tên,Số điện thoại\nNguyễn A,0120 000 101\nTrần B,0120000102\n')
        self.assertEqual([(h[0], h[1]) for h in hang], [('TU-0120000101', 'Nguyễn A'), ('TU-0120000102', 'Trần B')])

    def test_thieu_ca_ma_lan_so_dien_thoai_thi_tu_danh_theo_ten(self):
        self.assertEqual([h[0] for h in doc('Họ tên,Số điện thoại\nLê Thị B,\n')], ['TU-le_thi_b'])

    def test_ma_trung_thi_moi_dong_co_ma_rieng_theo_so_dien_thoai(self):
        # Soát chéo 17/12/2026: hậu tố "#2" từng đặt theo thứ tự dòng, nhập lại tệp đã sắp xếp khác là trạng thái
        # "Cần cứu" nhảy sang người khác. Nay mã riêng lấy từ số điện thoại (không có số thì từ tên).
        hang = doc('Mã hộ,Họ tên,Số điện thoại\nH002,Trần A,0120000201\nH002,Lê B,0120000202\n'
                   'H001,Đỗ D,0120000204\nH002,Phạm C,\n')
        self.assertEqual([(h[0], h[1]) for h in hang],
                         [('H002#0120000201', 'Trần A'), ('H002#0120000202', 'Lê B'), ('H001', 'Đỗ D'),
                          ('H002#pham_c', 'Phạm C')])

    def test_khong_co_dong_tieu_de_thi_doc_theo_thu_tu_mac_dinh(self):
        self.assertEqual(doc('H009,Ông X,0120000109,,Số 1,Tổ 9,2\n'), [
            ('H009', 'Ông X', '0120000109', '', 'Số 1', 'Tổ 9', 2, 0, 0, 0, 0, 0, '', 1, '')])

    def test_thieu_cot_thi_dien_mac_dinh(self):
        self.assertEqual(doc(TIEU_DE + 'H009,Ông X,0120000109\n'), [
            ('H009', 'Ông X', '0120000109', '', '', '', 0, 0, 0, 0, 0, 0, '', 1, '')])

    def test_muc_vung_bi_kep_trong_1_den_3(self):
        hang = doc('ma_ho,muc_vung\nH1,5\nH2,0\nH3,2\n')
        self.assertEqual([h[13] for h in hang], [3, 1, 2])

    def test_excel_dung_dau_cham_phay(self):
        hang = doc('Mã hộ;Họ tên;Số điện thoại;Thôn/Tổ\nH002;Ông B;0120000102;Tổ 3\n')
        self.assertEqual(hang[0][:6], ('H002', 'Ông B', '0120000102', '', '', 'Tổ 3'))

    def test_excel_cham_phay_ma_dia_chi_co_nhieu_dau_phay(self):
        # Dấu tách chọn theo dòng tiêu đề: địa chỉ có nhiều dấu phẩy không làm cả tệp bị đọc theo dấu phẩy.
        hang = doc('Mã hộ;Họ tên;Địa chỉ\nH1;Bà A;"Số 5, hẻm 2, tổ 3, khu 4, đường 5, gần 6"\n')
        self.assertEqual((hang[0][0], hang[0][1], hang[0][4]), ('H1', 'Bà A', 'Số 5, hẻm 2, tổ 3, khu 4, đường 5, gần 6'))

    def test_bo_dong_trong_va_dong_khong_ten_khong_sdt(self):
        hang = doc('ma_ho,chu_ho,sdt\nH1,a,0120000101\n\n,,\n')
        self.assertEqual([h[0] for h in hang], ['H1'])

    def test_cot_phuong_xa_theo_ban_do_hanh_chinh_moi(self):
        # Từ 1/7/2025 TP Nha Trang cũ thành 4 phường (NQ 1667/NQ-UBTVQH15): Nha Trang, Bắc, Tây, Nam Nha Trang.
        hang = doc('Mã hộ,Họ tên,Thôn/Tổ,Phường/Xã\nH001,Bà A,Tổ Bến Cũ,Phường Bắc Nha Trang\n')
        self.assertEqual((hang[0][5], hang[0][14]), ('Tổ Bến Cũ', 'Phường Bắc Nha Trang'))
        for tieu_de in ('Phường', 'Xã', 'Xã/Phường', 'Phường/Xã mới'):
            self.assertEqual(doc('Mã hộ,%s\nH1,Phường Tây Nha Trang\n' % tieu_de)[0][14], 'Phường Tây Nha Trang',
                             tieu_de)

    def test_tep_cu_khong_co_cot_phuong_xa_thi_de_trong(self):
        self.assertEqual(doc('Mã hộ,Họ tên\nH1,Bà A\n')[0][14], '')

    def test_tep_rong(self):
        self.assertEqual(doc(''), [])


class TestNhapTep(unittest.TestCase):
    def test_nhap_vao_csdl_va_dong_ho_im_lang_tinh_tu_luc_bat_dau(self):
        cn = csdl.mo(':memory:', T_BAT_DAU)
        self.addCleanup(cn.close)
        csdl.bat_dau_dot_lu(cn, T_BAT_DAU)
        duong_dan = os.path.join(thu_muc_tam(self), 'ho.csv')
        with open(duong_dan, 'wb') as tep:
            tep.write((TIEU_DE.replace('\n', ',phuong_xa\n')
                       + 'H001,Bà A,0120000101,,Số 5,Thôn 1,1,1,0,0,0,1,vùng trũng,3,Phường Nam Nha Trang\n'
                       ).encode('utf-8'))
        so = nhap_ds.nhap_tep(cn, duong_dan)
        self.assertEqual(so, 1)
        dong = cn.execute("SELECT trang_thai, lan_cuoi, dia_chi, phuong_xa FROM ho WHERE ma_ho = 'H001'").fetchone()
        self.assertEqual(dong, (0, T_BAT_DAU, 'Số 5', 'Phường Nam Nha Trang'))

    def test_nhap_lai_giua_dot_lu_khong_xoa_trang_thai(self):
        cn = csdl.mo(':memory:', T_BAT_DAU)
        self.addCleanup(cn.close)
        hang = ('H001', 'Bà A', '0120000101', '', 'Số 5', 'Thôn 1', 1, 1, 0, 0, 0, 1, 'vùng trũng', 3,
                'Phường Nha Trang')
        csdl.nhap_ho(cn, [hang])
        cn.execute("UPDATE ho SET trang_thai = 2 WHERE ma_ho = 'H001'")
        csdl.nhap_ho(cn, [hang[:1] + ('Bà A (sửa tên)',) + hang[2:4] + ('Số 7',) + hang[5:]])
        dong = cn.execute("SELECT chu_ho, dia_chi, trang_thai FROM ho WHERE ma_ho = 'H001'").fetchone()
        self.assertEqual(dong, ('Bà A (sửa tên)', 'Số 7', 2))


class TestKhongMatHoKhiNhap(unittest.TestCase):
    """Lỗi B (tìm ra 16/12/2026): dòng thiếu mã từng được đánh 'H' + số dòng, trùng mã có sẵn và ghi đè mất hộ."""

    def setUp(self):
        self.cn = csdl.mo(':memory:', T_BAT_DAU)
        self.addCleanup(self.cn.close)

    def nhap(self, van_ban):
        return csdl.nhap_ho(self.cn, doc(van_ban))

    def cac_ho(self):
        return self.cn.execute('SELECT ma_ho, chu_ho FROM ho ORDER BY ma_ho').fetchall()

    def test_dong_thieu_ma_khong_ghi_de_ho_co_ma_trung_so_dong(self):
        self.nhap('Mã hộ,Họ tên,Số điện thoại\nH002,Trần A,0120000201\n,Lê B,0120000202\n')
        self.assertEqual(self.cac_ho(), [('H002', 'Trần A'), ('TU-0120000202', 'Lê B')])

    def test_hai_dong_cung_ma_deu_duoc_nhap(self):
        so = self.nhap('Mã hộ,Họ tên,Số điện thoại\nH002,Trần A,0120000201\nH002,Lê B,0120000202\n')
        self.assertEqual(so, 2)
        self.assertEqual(self.cac_ho(), [('H002#0120000201', 'Trần A'), ('H002#0120000202', 'Lê B')])

    def test_cung_ma_cung_so_dien_thoai_van_khong_mat_ho(self):
        so = self.nhap('Mã hộ,Họ tên,Số điện thoại\nH002,Trần A,0120000201\nH002,Trần A (con),0120000201\n'
                       'H002#0120000201#2,Phạm C,0120000203\n')
        self.assertEqual(so, 3)
        self.assertEqual(len(self.cac_ho()), 3)

    def test_nhap_lai_doi_thu_tu_dong_ma_trung_trang_thai_khong_nhay_sang_nguoi_khac(self):
        tep = 'Mã hộ,Họ tên,Số điện thoại\n%s\n%s\n'
        mai, xuan = 'H002,Trần Thị Mai,0120000102', 'H002,Lê Văn Xuân,0120000177'
        self.nhap(tep % (mai, xuan))
        ma_mai = self.cn.execute("SELECT ma_ho FROM ho WHERE sdt = '0120000102'").fetchone()[0]
        trang_thai.chuyen(self.cn, ma_mai, trang_thai.CAN_CUU, '2026-12-14 09:00:00', 'tin SOS')
        self.nhap(tep % (xuan, mai))
        self.assertEqual(self.cn.execute("SELECT chu_ho, sdt, trang_thai FROM ho WHERE ma_ho = ?",
                                         (ma_mai,)).fetchone(), ('Trần Thị Mai', '0120000102', trang_thai.CAN_CUU))
        self.assertEqual(len(self.cac_ho()), 2)

    def test_nhap_lai_tep_khong_ma_sau_khi_chen_dong_van_giu_dung_ho(self):
        self.nhap('Họ tên,Số điện thoại\nNguyễn A,0120000101\nTrần B,0120000102\n')
        trang_thai.chuyen(self.cn, 'TU-0120000102', trang_thai.CAN_CUU, '2026-12-14 09:00:00', 'thử')
        self.nhap('Họ tên,Số điện thoại\nHộ mới X,0120000999\nNguyễn A,0120000101\nTrần B,0120000102\n')
        self.assertEqual(self.cn.execute("SELECT chu_ho, trang_thai FROM ho WHERE ma_ho = 'TU-0120000102'").fetchone(),
                         ('Trần B', trang_thai.CAN_CUU))
        self.assertEqual(len(self.cac_ho()), 3)


class TestNhapKhongImLangSai(unittest.TestCase):
    """Soát chéo 17/12/2026: tệp của xã có dòng tên bảng phía trên, ô đánh dấu "x"/"Có", tệp tab hay UTF-16 của
    Excel, số điện thoại mất số 0 đầu... từng bị đọc sai mà chỉ báo "Đã nhập N hộ". Số CCCD còn có thể vào cột SĐT
    và hiện trong báo cáo Zalo."""

    def test_dong_ten_bang_phia_tren_van_tim_ra_dong_tieu_de(self):
        hang = doc('DANH SÁCH HỘ DÂN VÙNG TRŨNG NĂM 2025,,,\n,,,\nMã hộ,Họ tên,Số điện thoại,Thôn/Tổ\n'
                   'H001,Bà A,0120000101,Tổ 3\n')
        self.assertEqual([(h[0], h[1], h[2], h[5]) for h in hang], [('H001', 'Bà A', '0120000101', 'Tổ 3')])

    def test_tieu_de_khong_nhan_ra_thi_tu_choi_ro_rang(self):
        with self.assertRaises(ValueError) as loi:
            doc('Mã số,Tên người,Số CCCD,Điện thoại di động\nA1,Bà A,079123456789,0120000101\n')
        self.assertIn('tiêu đề', str(loi.exception))

    def test_so_cccd_khong_bao_gio_vao_cot_so_dien_thoai(self):
        hang, canh_bao = nhap_ds.doc_csv_day_du('H001,Bà A,079123456789\n'.encode('utf-8'))
        self.assertEqual(hang[0][2], '')
        self.assertNotIn('079123456789', str(hang))
        self.assertTrue(any('không hợp lệ' in c for c in canh_bao), canh_bao)

    def test_tep_tab_va_utf16_cua_excel(self):
        noi_dung = 'Mã hộ\tHọ tên\tSố điện thoại\tĐịa chỉ\nH001\tBà A\t0120000101\t"Số 5, hẻm 2"\n'
        for du_lieu in (noi_dung.encode('utf-16'), noi_dung.encode('utf-8')):
            hang = nhap_ds.doc_csv(du_lieu)
            self.assertEqual([(h[0], h[1], h[2], h[4]) for h in hang], [('H001', 'Bà A', '0120000101', 'Số 5, hẻm 2')])

    def test_o_danh_dau_x_hoac_co_la_1(self):
        hang = doc('Mã hộ,Người già,Trẻ nhỏ,Liệt,Ở một mình,Số nhân khẩu,Mức nguy cơ\n'
                   'H1,x,Có,có,X,2-3,Cao\nH2,không,,0,,4,thấp\n')
        self.assertEqual([h[6:14:1][:6] + (h[13],) for h in hang],
                         [(3, 1, 1, 0, 1, 1, 3), (4, 0, 0, 0, 0, 0, 1)])

    def test_so_dien_thoai_mat_so_0_dau_hoac_hai_so_mot_o(self):
        hang = doc('Mã hộ,Số điện thoại\nH1,905123456\nH2,0905 123 456 / 0905 777 888\n')
        self.assertEqual([(h[2], h[3]) for h in hang], [('0905123456', ''), ('0905123456', '0905777888')])

    def test_dong_co_du_lieu_nhung_khong_ma_ten_sdt_duoc_bao(self):
        hang, canh_bao = nhap_ds.doc_csv_day_du(
            'Mã hộ,Họ tên,Số điện thoại,Địa chỉ\nH1,A,0120000101,x\n,,,Số 3 hẻm 2\n'.encode('utf-8'))
        self.assertEqual([h[0] for h in hang], ['H1'])
        self.assertTrue(any('dòng 3' in c for c in canh_bao), canh_bao)

    def test_ma_trung_duoc_bao(self):
        _, canh_bao = nhap_ds.doc_csv_day_du(
            'Mã hộ,Họ tên,Số điện thoại\nH2,A,0120000201\nH2,B,0120000202\n'.encode('utf-8'))
        self.assertTrue(any('H2' in c and 'trùng' in c for c in canh_bao), canh_bao)

    def test_tep_binh_thuong_khong_co_canh_bao(self):
        _, canh_bao = nhap_ds.doc_csv_day_du((TIEU_DE + 'H1,A,0120000101,,,,2,0,0,0,0,0,,1\n').encode('utf-8'))
        self.assertEqual(canh_bao, [])


class TestTepMauMoThangBangExcel(unittest.TestCase):
    """Tệp mẫu cũng mở thẳng bằng Excel ở mọi máy (UTF-16 có BOM, ngăn bằng tab) mà vẫn nhập đúng."""
    THU_MUC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'du_lieu_mau')

    def test_tep_mau_utf16_co_bom_ngan_bang_tab(self):
        for ten in ('ho_mau.csv', 'doi_cuu_ho_mau.csv', 'tin_mau_co_nhan.csv'):
            with open(os.path.join(self.THU_MUC, ten), 'rb') as tep:
                du_lieu = tep.read()
            self.assertEqual(du_lieu[:2], b'\xff\xfe', ten)
            self.assertGreater(du_lieu[2:].decode('utf-16-le').split('\r\n')[0].count('\t'), 3, ten)

    def test_tep_ho_mau_van_nhap_du_40_ho(self):
        with open(os.path.join(self.THU_MUC, 'ho_mau.csv'), 'rb') as tep:
            hang, canh_bao = nhap_ds.doc_csv_day_du(tep.read())
        self.assertEqual((len(hang), canh_bao), (40, []))
        self.assertEqual(hang[0][:3], ('H001', 'Nguyễn Văn Hùng', '0120000101'))
