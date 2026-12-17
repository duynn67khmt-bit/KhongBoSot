"""Kiểm thử giao diện bằng tkinter giả lập (máy kiểm thử không có màn hình).
Ảnh chụp giao diện thật được làm riêng bằng Tk thật (xem README)."""
import os
import re
import unittest
from itertools import compress
from pathlib import Path

from giao_dien.cua_so import _giu_mau_the, mo_ta_ho, mo_ta_ket_qua, tao_ung_dung
from kiem_thu import tk_gia
from kiem_thu.mau import T_BAT_DAU, doc_bang, thu_muc_tam, trang_thai_cua
from loi import csdl, cuu_tro, tach_tin, xep_hang
from loi import trang_thai as tt

TEP_HO = str(Path(__file__).resolve().parent.parent / 'du_lieu_mau' / 'ho_mau.csv')
TEP_DOI = str(Path(__file__).resolve().parent.parent / 'du_lieu_mau' / 'doi_cuu_ho_mau.csv')


class TestGiaoDien(unittest.TestCase):
    def setUp(self):
        tk_gia.LOI.clear()
        self.cn = csdl.mo(':memory:', T_BAT_DAU)
        self.addCleanup(self.cn.close)
        self.hop_thoai = tk_gia.HopThoaiGia()
        self.chon_tep = tk_gia.ChonTepGia()
        self.hop_nhap = tk_gia.HopNhapGia()
        self.ud = tao_ung_dung(tk_gia, tk_gia.ttk, self.hop_thoai, self.chon_tep, self.hop_nhap, self.cn,
                               lambda: '2026-12-14 10:00:00')

    def nhap_mau(self):
        self.chon_tep.duong_dan_mo = TEP_HO
        self.ud.nhap_csv()

    def nhap_doi_mau(self):
        self.chon_tep.duong_dan_mo = TEP_DOI
        self.ud.nhap_doi()

    def bam_chon_doi(self, ten):
        cac_dong = list(self.ud.o_doi.gia_tri())
        self.ud.o_doi.current([d.split(' · ')[0] for d in cac_dong].index(ten))
        su_kien, ham = self.ud.o_doi.da_gan            # Tk thật phát <<ComboboxSelected>> khi bấm chọn
        self.assertEqual(su_kien, '<<ComboboxSelected>>')
        ham(None)

    def chon_ho(self, *ma):
        self.ud.bang.selection_set(*ma)
        su_kien, ham = self.ud.bang.da_gan        # Tk thật phát sự kiện <<TreeviewSelect>> khi chọn
        self.assertEqual(su_kien, '<<TreeviewSelect>>')
        ham(None)

    def tearDown(self):
        self.assertEqual(tk_gia.LOI, [])     # không dùng sai tuỳ chọn/dòng của Tk ở bất kỳ bước nào

    def test_loi_trong_mot_thao_tac_hien_thanh_hop_thoai(self):
        # Tk gọi report_callback_exception khi một nút/menu gặp lỗi, ví dụ ghi CSV vào tệp đang mở
        # trong Excel. Mặc định Tk chỉ in ra cửa sổ lệnh, người trực không thấy.
        self.ud.goc.report_callback_exception(PermissionError, PermissionError(13, 'Permission denied'), None)
        self.assertEqual(len(self.hop_thoai.da_bao_loi), 1)
        self.assertIn('Permission denied', self.hop_thoai.da_bao_loi[0])

    def test_cua_so_nam_tron_trong_man_hinh(self):
        # Máy chiếu 1024x768, laptop 1366x768, laptop 1920x1080 phóng 150% (Tk thấy 1280x720), màn hình lớn.
        # Chừa 99 điểm ảnh: thanh tiêu đề ~31, thanh menu ~20, thanh tác vụ Windows 11 ~48.
        self.addCleanup(setattr, tk_gia.Tk, 'MAN_HINH', tk_gia.Tk.MAN_HINH)
        for rong_mh, cao_mh in ((1024, 768), (1366, 768), (1280, 720), (1920, 1080)):
            tk_gia.Tk.MAN_HINH = (rong_mh, cao_mh)
            goc = tao_ung_dung(tk_gia, tk_gia.ttk, self.hop_thoai, self.chon_tep, self.hop_nhap, self.cn,
                               lambda: '2026-12-14 10:00:00').goc
            rong, cao, x, y = map(int, re.fullmatch(r'(\d+)x(\d+)\+(\d+)\+(\d+)', goc.kich_thuoc).groups())
            self.assertLessEqual(x + rong, rong_mh)
            self.assertLessEqual(y + cao + 99, cao_mh)
            self.assertLessEqual(goc.nho_nhat[0], rong)
            self.assertLessEqual(goc.nho_nhat[1], cao)
            self.assertLessEqual(rong, 1280)
            self.assertLessEqual(cao, 760)
        self.assertEqual((rong, cao), (1280, 760))      # màn hình lớn: giữ cỡ cũ

    def test_mo_len_co_menu_va_hen_tu_lam_moi(self):
        self.assertEqual(self.ud.goc.hen_gio[0][0], 60000)
        self.assertIn('Không Bỏ Sót', self.ud.goc.tieu_de)
        self.assertEqual([ten for ten, _ in self.ud.goc.cget('menu').cac_muc], ['Tệp', 'Trợ giúp'])

    def test_nhap_danh_sach_mau_40_ho(self):
        self.nhap_mau()
        self.assertEqual(len(self.ud.bang.get_children()), 40)
        self.assertIn('Đã nhập 40 hộ', self.hop_thoai.da_bao[-1])

    def test_nhap_tep_co_dieu_can_chu_y_thi_hop_thoai_neu_ro(self):
        duong_dan = os.path.join(thu_muc_tam(self), 'ho.csv')
        Path(duong_dan).write_text('Mã hộ,Họ tên,Số điện thoại\nH2,A,0120000201\nH2,B,0120000202\n', encoding='utf-8')
        self.chon_tep.duong_dan_mo = duong_dan
        self.ud.nhap_csv()
        self.assertIn('Đã nhập 2 hộ', self.hop_thoai.da_bao[-1])
        self.assertIn('CHÚ Ý', self.hop_thoai.da_bao[-1])

    def test_nhap_tep_khong_nhan_ra_tieu_de_thi_bao_loi_va_khong_nhap(self):
        duong_dan = os.path.join(thu_muc_tam(self), 'ho.csv')
        Path(duong_dan).write_text('Mã số,Tên người,Số CCCD\nA1,Bà A,079123456789\n', encoding='utf-8')
        self.chon_tep.duong_dan_mo = duong_dan
        self.ud.nhap_csv()
        self.assertIn('tiêu đề', self.hop_thoai.da_bao_loi[-1])
        self.assertEqual(self.cn.execute('SELECT COUNT(*) FROM ho').fetchone(), (0,))

    def test_the_dem_theo_trang_thai(self):
        self.nhap_mau()
        self.assertEqual([t.cget('text') for t in self.ud.the_dem],
                         ['0\nCần cứu', '40\nChưa có tin', '0\nKẹt, tạm an toàn', '0\nĐã giao đội', '0\nAn toàn',
                          '0\nĐã cứu', '0\nTin chưa khớp'])

    def test_huy_chon_tep_thi_khong_lam_gi(self):
        self.ud.nhap_csv()
        self.assertEqual(self.ud.bang.get_children(), ())
        self.assertEqual(self.hop_thoai.da_bao, [])

    def test_ghi_nhan_tin_can_cuu_dua_ho_len_dau_bang(self):
        self.nhap_mau()
        self.ud.o_tin.insert('1.0', 'Cứu với, nước tới mái, 0120 000 105')
        self.ud.ghi_nhan_can_cuu()
        self.assertEqual(self.ud.bang.get_children()[0], 'H005')
        self.assertEqual(self.ud.bang.the('H005'), ('t2',))
        self.assertIn('Đã cập nhật hộ: H005', self.ud.nhan_ket_qua.cget('text'))
        self.assertEqual(self.ud.o_tin.get('1.0', 'end'), '\n')

    def test_ghi_tin_ket_tam_an_toan(self):
        self.nhap_mau()
        self.ud.o_tin.insert('1.0', 'Nhà 0120000105 kẹt trên gác, đường bị chia cắt chưa ra được, tạm ổn')
        self.ud.ghi_nhan_ket()
        self.assertEqual(trang_thai_cua(self.cn, 'H005'), tt.KET)
        self.assertEqual(self.ud.bang.the('H005'), ('t%d' % tt.KET,))
        self.assertEqual(self.ud.bang.gia_tri('H005')[3], 'Kẹt, tạm an toàn')
        self.assertTrue(self.ud.bang.gia_tri('H005')[4].startswith('kẹt, hỏi lại trước 11:30'))

    def test_tin_nguy_hiem_ma_bam_ket_hoac_an_toan_thi_hoi_lai_truoc_khi_ghi(self):
        # "nước tới cổ" là nguy hiểm tức thời: bấm nhầm "Kẹt"/"An toàn" là hộ bị xếp xuống thấp.
        self.nhap_mau()
        for ham in (self.ud.ghi_nhan_ket, self.ud.ghi_nhan_an_toan):
            with self.subTest(ham=ham):
                self.hop_thoai.tra_loi = False                 # người trực bấm "Không"
                self.ud.o_tin.delete('1.0', 'end')
                self.ud.o_tin.insert('1.0', 'Nhà 0120000105 nước tới cổ rồi')
                ham()
                self.assertIn('nước tới cổ', self.hop_thoai.da_hoi[-1])
                self.assertEqual(trang_thai_cua(self.cn, 'H005'), tt.CHUA_CO_TIN)       # chưa ghi gì
                self.assertIn('nước tới cổ', self.ud.o_tin.get('1.0', 'end'))      # tin còn nguyên
                self.assertIn('CẦN CỨU', self.ud.nhan_ket_qua.cget('text'))
        self.hop_thoai.tra_loi = True                          # đã gọi lại xác minh: bấm "Có"
        self.ud.ghi_nhan_ket()
        self.assertEqual(trang_thai_cua(self.cn, 'H005'), tt.KET)

    def test_tin_chi_bi_ket_hoac_can_cuu_thi_khong_hoi(self):
        self.nhap_mau()
        self.ud.o_tin.insert('1.0', 'Nhà 0120000105 bị kẹt, mất sóng liên tục, tạm ổn')
        self.ud.ghi_nhan_ket()
        self.ud.o_tin.insert('1.0', 'Cứu, nước tới cổ, 0120000101')
        self.ud.ghi_nhan_can_cuu()
        self.assertEqual(self.hop_thoai.da_hoi, [])
        self.assertEqual((trang_thai_cua(self.cn, 'H005'), trang_thai_cua(self.cn, 'H001')), (tt.KET, tt.CAN_CUU))

    def test_tin_rong_thi_nhac_va_khong_ghi(self):
        self.ud.ghi_nhan_can_cuu()
        self.assertIn('Chưa có nội dung', self.ud.nhan_ket_qua.cget('text'))
        self.assertEqual(self.cn.execute('SELECT COUNT(*) FROM tin_nhan').fetchone()[0], 0)

    def test_chon_ho_thi_hien_chi_tiet(self):
        self.nhap_mau()
        self.chon_ho('H005')
        self.assertEqual(self.ud.nhan_ten.cget('text'), 'H005 · Hoàng Văn Sơn')
        self.chon_ho('H005', 'H010')
        self.assertEqual(self.ud.nhan_ten.cget('text'), 'Đã chọn 2 hộ')
        self.chon_ho()
        self.assertEqual(self.ud.nhan_ten.cget('text'), 'Chưa chọn hộ nào')

    def test_tin_khong_khop_roi_gan_vao_ho(self):
        self.nhap_mau()
        self.ud.o_tin.insert('1.0', 'nhà ai đó kẹt, gọi 0129 777 001')
        self.ud.ghi_nhan_can_cuu()
        self.assertEqual(len(self.ud.bang_tin.get_children()), 1)
        self.assertEqual(self.ud.so_tay.ten_trang(self.ud.trang_cho), 'Tin chưa khớp (1)')
        self.ud.bang_tin.selection_set(self.ud.bang_tin.get_children()[0])
        self.ud.bang.selection_set('H011')
        self.ud.gan_tin()
        self.assertEqual(self.ud.bang_tin.get_children(), ())
        self.assertEqual(trang_thai_cua(self.cn, 'H011'), tt.CAN_CUU)
        self.assertEqual(self.ud.so_tay.ten_trang(self.ud.trang_cho), 'Tin chưa khớp (0)')

    def test_tin_an_toan_nhac_hai_so_thi_hoi_tung_ho(self):
        # Soát chéo 17/12/2026: tin "an toàn" nhắc số hàng xóm từng làm ẩn luôn hộ hàng xóm mà không hỏi.
        self.nhap_mau()
        self.hop_thoai.tra_loi = False
        self.ud.o_tin.insert('1.0', 'Nhà tôi an toàn rồi. Nhà bên cạnh 0120000102 không gọi được. Số tôi 0120000101')
        self.ud.ghi_nhan_an_toan()
        self.assertEqual(len(self.hop_thoai.da_hoi), 2)
        self.assertIn('H001', self.hop_thoai.da_hoi[0])
        self.assertIn('H002', self.hop_thoai.da_hoi[1])
        self.assertEqual(self.hop_thoai.nut_mac_dinh, ['no', 'no'])
        self.assertEqual((trang_thai_cua(self.cn, 'H001'), trang_thai_cua(self.cn, 'H002')),
                         (tt.CHUA_CO_TIN, tt.CHUA_CO_TIN))
        self.assertEqual(len(self.ud.bang_tin.get_children()), 1)        # tin vẫn chờ ở tab "Tin chưa khớp"
        self.assertIn('Chưa cập nhật hộ nào', self.ud.nhan_ket_qua.cget('text'))

    def test_tin_an_toan_chi_co_so_hang_xom_mat_lien_lac_thi_hoi(self):
        # Tin chỉ có số hàng xóm, mà hàng xóm "không gọi được": trước đây hộ hàng xóm bị ghi An toàn ngay, không hỏi.
        self.nhap_mau()
        self.hop_thoai.tra_loi = False
        self.ud.o_tin.insert('1.0', 'Nhà tôi an toàn rồi. Nhà bên cạnh 0120000102 không gọi được')
        self.ud.ghi_nhan_an_toan()
        self.assertEqual(len(self.hop_thoai.da_hoi), 1)
        self.assertIn('H002', self.hop_thoai.da_hoi[0])
        self.assertEqual(self.hop_thoai.nut_mac_dinh, ['no'])
        self.assertEqual(trang_thai_cua(self.cn, 'H002'), tt.CHUA_CO_TIN)
        self.assertEqual(len(self.ud.bang_tin.get_children()), 1)        # tin vẫn chờ ở tab "Tin chưa khớp"

    def test_tin_an_toan_nhac_hai_so_chi_doi_ho_duoc_xac_nhan(self):
        self.nhap_mau()
        self.hop_thoai.cac_tra_loi = [True, False]
        self.ud.o_tin.insert('1.0', 'Nhà tôi an toàn rồi. Nhà bên cạnh 0120000102 không gọi được. Số tôi 0120000101')
        self.ud.ghi_nhan_an_toan()
        self.assertEqual((trang_thai_cua(self.cn, 'H001'), trang_thai_cua(self.cn, 'H002')),
                         (tt.AN_TOAN, tt.CHUA_CO_TIN))
        self.assertIn('Đã cập nhật hộ: H001', self.ud.nhan_ket_qua.cget('text'))
        self.assertEqual(self.ud.bang_tin.get_children(), ())

    def test_gan_tin_hoi_lai_ten_ho_va_bam_khong_thi_khong_gan(self):
        # Soát chéo 17/12/2026: "Gắn vào hộ đang chọn" từng gắn ngay vào hộ chọn ở tab khác, không hỏi.
        self.nhap_mau()
        self.ud.o_tin.insert('1.0', 'nha chu Ba o to 5 da an toan')
        self.ud.ghi_nhan_an_toan()
        self.ud.bang_tin.selection_set(self.ud.bang_tin.get_children()[0])
        self.ud.bang.selection_set('H029')
        self.hop_thoai.tra_loi = False
        self.ud.gan_tin()
        self.assertIn('H029', self.hop_thoai.da_hoi[-1])
        self.assertIn('An toàn', self.hop_thoai.da_hoi[-1])
        self.assertEqual(self.hop_thoai.nut_mac_dinh[-1], 'no')
        self.assertEqual(trang_thai_cua(self.cn, 'H029'), tt.CHUA_CO_TIN)
        self.assertEqual(len(self.ud.bang_tin.get_children()), 1)

    def test_gan_tin_khi_chon_hai_ho_thi_nhac_chon_mot(self):
        self.nhap_mau()
        self.ud.o_tin.insert('1.0', 'nha chu Ba o to 5 da an toan')
        self.ud.ghi_nhan_an_toan()
        self.ud.bang_tin.selection_set(self.ud.bang_tin.get_children()[0])
        self.ud.bang.selection_set('H029', 'H030')
        self.ud.gan_tin()
        self.assertIn('Chọn 1 tin', self.hop_thoai.da_bao[-1])
        self.assertEqual((trang_thai_cua(self.cn, 'H029'), trang_thai_cua(self.cn, 'H030')),
                         (tt.CHUA_CO_TIN, tt.CHUA_CO_TIN))

    def test_bo_qua_tin_hoi_truoc_va_canh_bao_tin_nguy_cap(self):
        # Soát chéo 17/12/2026: "Bỏ qua" từng xoá luôn cả tin SOS khỏi chỗ duy nhất hiện nó, không hỏi.
        self.ud.o_tin.insert('1.0', 'cứu, nước tới mái, 0129 777 004')
        self.ud.ghi_nhan_can_cuu()
        self.ud.bang_tin.selection_set(self.ud.bang_tin.get_children()[0])
        self.hop_thoai.tra_loi = False
        self.ud.bo_qua_tin()
        self.assertIn('NGUY CẤP', self.hop_thoai.da_hoi[-1])
        self.assertEqual(self.hop_thoai.nut_mac_dinh[-1], 'no')
        self.assertEqual(len(self.ud.bang_tin.get_children()), 1)

    def test_tin_chua_khop_hien_ca_ngay_gio(self):
        # Một đợt lũ kéo dài nhiều ngày: "09:15" không nói tin cũ bao lâu (soát chéo 17/12/2026).
        self.ud.o_tin.insert('1.0', 'nhà ai đó kẹt, gọi 0129 777 001')
        self.ud.ghi_nhan_can_cuu()
        self.assertEqual(self.ud.bang_tin.gia_tri(self.ud.bang_tin.get_children()[0])[1], '10:00 14/12')

    def test_chon_ho_thi_xem_lai_duoc_noi_dung_tin_moi_nhat(self):
        # Soát chéo 17/12/2026: sau khi khớp hộ, nội dung tin không xem lại được ở đâu nữa.
        self.nhap_mau()
        self.ud.o_tin.insert('1.0', 'Cứu, nhà có 2 cháu nhỏ ở tầng 2, 0120 000 105')
        self.ud.ghi_nhan_can_cuu()
        self.chon_ho('H005')
        self.assertIn('2 cháu nhỏ ở tầng 2', self.ud.nhan_tin_moi.cget('text'))
        self.assertIn('10:00 14/12', self.ud.nhan_tin_moi.cget('text'))
        self.chon_ho('H010')
        self.assertEqual(self.ud.nhan_tin_moi.cget('text'), 'Chưa có tin nào gắn với hộ này.')
        self.chon_ho('H005', 'H010')
        self.assertEqual(self.ud.nhan_tin_moi.cget('text'), '')

    def test_bam_dup_vao_ho_thi_doc_du_moi_tin(self):
        # Ô "Hộ đang chọn" chỉ hiện tin mới nhất, rút gọn; màn hình thấp có thể không đủ chỗ. Bấm đúp để đọc đủ.
        self.nhap_mau()
        dai = ('Cứu, nhà có 2 cháu nhỏ ở tầng 2, bà ngoại 80 tuổi đi lại khó, nước đang lên rất nhanh, '
               'gọi 0120 000 105')
        self.ud.o_tin.insert('1.0', dai)
        self.ud.ghi_nhan_can_cuu()
        self.chon_ho('H005')
        self.assertIn('…', self.ud.nhan_tin_moi.cget('text'))
        bam_dup = list(compress([ham for _, ham in self.ud.bang.cac_gan],
                                [su_kien == '<Double-1>' for su_kien, _ in self.ud.bang.cac_gan]))
        self.assertEqual(len(bam_dup), 1)
        bam_dup[0](None)
        self.assertIn(dai, self.hop_thoai.da_bao[-1])
        self.assertIn('10:00 14/12 · Cần cứu', self.hop_thoai.da_bao[-1])
        self.assertIn('H005', self.hop_thoai.da_bao[-1])
        self.assertIn('Cần cứu · 0.0 giờ từ tin cuối', self.hop_thoai.da_bao[-1])     # cả dòng tình trạng
        self.chon_ho('H010')
        self.ud.xem_tin_cua_ho()
        self.assertIn('Chưa có tin nào gắn với hộ này.', self.hop_thoai.da_bao[-1])
        so_hop = len(self.hop_thoai.da_bao)
        self.chon_ho('H005', 'H010')
        self.ud.xem_tin_cua_ho()                      # chọn nhiều hộ: không mở hộp nào
        self.assertEqual(len(self.hop_thoai.da_bao), so_hop)

    def test_doi_hang_loat_co_ho_khong_doi_duoc_thi_bao_ro(self):
        # Soát chéo 17/12/2026: hộ không đổi được (bước chuyển không hợp lệ) từng bị bỏ qua mà không báo.
        self.nhap_mau()
        self.chon_ho('H001')
        self.ud.doi_trang_thai(tt.AN_TOAN)
        self.ud.hien_tat_ca.set(1)
        self.ud.lam_moi()
        self.chon_ho('H001', 'H002')
        self.ud.doi_trang_thai(tt.DA_CUU)
        self.assertEqual((trang_thai_cua(self.cn, 'H001'), trang_thai_cua(self.cn, 'H002')), (tt.AN_TOAN, tt.DA_CUU))
        self.assertIn('H001', self.hop_thoai.da_bao[-1])
        self.assertIn('không', self.hop_thoai.da_bao[-1])

    def test_gan_tin_khi_chua_chon_du_thi_nhac(self):
        self.ud.gan_tin()
        self.assertIn('Chọn 1 tin', self.hop_thoai.da_bao[-1])

    def test_tao_ho_moi_tu_tin(self):
        self.ud.o_tin.insert('1.0', 'khách du lịch 3 người mắc kẹt, 0129 777 002')
        self.ud.ghi_nhan_can_cuu()
        self.ud.bang_tin.selection_set(self.ud.bang_tin.get_children()[0])
        self.ud.tao_ho()
        self.assertEqual(self.ud.bang.get_children()[0][0], 'N')

    def test_bo_qua_tin(self):
        self.ud.o_tin.insert('1.0', 'tin trùng 0129 777 003')
        self.ud.ghi_nhan_can_cuu()
        self.ud.bang_tin.selection_set(self.ud.bang_tin.get_children()[0])
        self.ud.bo_qua_tin()
        self.assertEqual(self.ud.bang_tin.get_children(), ())

    def test_doi_trang_thai_va_giao_doi(self):
        self.nhap_mau()
        self.chon_ho('H001')
        self.ud.doi_trang_thai(tt.AN_TOAN)
        self.assertNotIn('H001', self.ud.bang.get_children())
        self.nhap_doi_mau()
        self.chon_ho('H002', 'H003')
        self.bam_chon_doi('Đội Nha Trang')
        self.ud.giao_doi()
        self.assertEqual(self.ud.bang.gia_tri('H002')[3], 'Giao Đội Nha Trang')
        self.assertEqual(self.ud.bang.the('H003'), ('t3',))

    def test_nhap_danh_sach_doi_tu_menu(self):
        self.nhap_doi_mau()
        self.assertIn('Đã nhập 6 đội', self.hop_thoai.da_bao[-1])
        self.assertEqual(self.ud.so_tay.ten_trang(self.ud.trang_doi), 'Đội cứu hộ (6)')
        self.assertEqual(len(self.ud.bang_doi.get_children()), 6)
        self.assertEqual(self.ud.bang_doi.gia_tri('Đội cơ động')[3],
                         'Phường Tây Nha Trang; Phường Bắc Nha Trang; Phường Nam Nha Trang; Phường Nha Trang')

    def test_chon_ho_thi_doi_phu_trach_khu_vuc_len_dau_va_duoc_goi_y_san(self):
        self.nhap_mau()
        self.nhap_doi_mau()
        self.chon_ho('H001')                                   # Phường Tây Nha Trang
        cac_dong = self.ud.o_doi.gia_tri()
        self.assertEqual(cac_dong[:3], ('Đội Tây Nha Trang 1 · cùng khu vực · giữ 0 hộ', 'Đội Tây Nha Trang 2 · cùng khu vực · giữ 0 hộ',
                                        'Đội cơ động · cùng khu vực · giữ 0 hộ'))
        self.assertFalse(any('cùng khu vực' in d for d in cac_dong[3:]))
        self.assertEqual(self.ud.o_doi.current(), 0)
        self.assertIn('0129000201', self.ud.nhan_doi.cget('text'))
        self.chon_ho('H006')                                   # Phường Nha Trang: gợi ý đổi theo
        self.assertEqual(self.ud.o_doi.get(), 'Đội Nha Trang · cùng khu vực · giữ 0 hộ')

    def test_doi_dang_giu_nhieu_ho_xuong_sau_de_chia_deu(self):
        self.nhap_mau()
        self.nhap_doi_mau()
        self.chon_ho('H001', 'H007')
        self.ud.giao_doi()                                     # gợi ý đầu: Đội Tây Nha Trang 1
        self.chon_ho('H015')
        self.assertEqual(self.ud.o_doi.get(), 'Đội Tây Nha Trang 2 · cùng khu vực · giữ 0 hộ')
        self.assertIn('Đội Tây Nha Trang 1 · cùng khu vực · giữ 2 hộ', self.ud.o_doi.gia_tri())

    def test_khoanh_vung_bang_o_tim_khi_chua_chon_ho(self):
        self.nhap_mau()
        self.nhap_doi_mau()
        self.ud.o_tim.insert(0, 'nam nha trang')
        self.ud.lam_moi()
        self.assertEqual(self.ud.o_doi.gia_tri()[0], 'Đội Nam Nha Trang · cùng khu vực · giữ 0 hộ')

    def test_tu_lam_moi_khong_doi_doi_nguoi_truc_da_bam_chon(self):
        self.nhap_mau()
        self.nhap_doi_mau()
        self.chon_ho('H001')
        self.bam_chon_doi('Đội Bắc Nha Trang')
        self.ud.lam_moi()                                      # 60 giây tự làm mới một lần
        self.assertEqual(self.ud.o_doi.get(), 'Đội Bắc Nha Trang · giữ 0 hộ')
        self.ud.giao_doi()
        self.assertEqual(self.ud.bang.gia_tri('H001')[3], 'Giao Đội Bắc Nha Trang')

    def test_chua_co_doi_thi_nhac_nhap_danh_sach_doi(self):
        self.nhap_mau()
        self.chon_ho('H001')
        self.ud.giao_doi()
        self.assertIn('Nhập danh sách đội cứu hộ', self.hop_thoai.da_bao[-1])
        self.assertEqual(trang_thai_cua(self.cn, 'H001'), tt.CHUA_CO_TIN)

    def test_them_doi_tang_cuong_tu_menu(self):
        self.nhap_doi_mau()
        self.hop_nhap.cac_tra_loi = ['Đội bộ đội tăng cường', 'Phường Tây Nha Trang; Phường Nam Nha Trang']
        self.ud.them_doi()
        self.assertEqual(self.ud.so_tay.ten_trang(self.ud.trang_doi), 'Đội cứu hộ (7)')
        self.hop_nhap.cac_tra_loi = [None]                     # bấm Huỷ: không thêm gì
        self.ud.them_doi()
        self.assertEqual(len(self.ud.bang_doi.get_children()), 7)

    def test_tro_giup_cach_dung(self):
        self.ud.cach_dung()
        self.assertIn('Ctrl', self.hop_thoai.da_bao[-1])

    def chon_ho_cuu_tro(self, *ma):
        self.ud.bang_ct.selection_set(*ma)
        su_kien, ham = self.ud.bang_ct.da_gan
        self.assertEqual(su_kien, '<<TreeviewSelect>>')
        ham(None)

    def test_tab_cuu_tro_ho_ket_len_dau(self):
        self.nhap_mau()
        self.ud.o_tin.insert('1.0', 'Nhà 0120000107 kẹt trên gác, đường bị chia cắt, tạm ổn')
        self.ud.ghi_nhan_ket()
        self.assertEqual(self.ud.bang_ct.get_children()[0], 'H007')
        self.assertEqual(self.ud.bang_ct.gia_tri('H007')[3:], ('Kẹt, tạm an toàn', 2, 'chưa nhận', '2.0 giờ'))
        self.assertEqual(self.ud.bang_ct.the('H007'), ('t%d' % tt.KET,))
        self.assertEqual(len(self.ud.bang_ct.get_children()), 40)

    def test_ghi_da_phat_cho_ho_dang_chon(self):
        self.nhap_mau()
        self.nhap_doi_mau()
        self.chon_ho_cuu_tro('H001')                       # Phường Tây Nha Trang
        self.assertEqual(self.ud.o_doi_ct.get(), 'Đội Tây Nha Trang 1 · cùng khu vực')
        self.ud.o_mon.current(2)                           # Thuốc
        self.ud.o_so_luong.delete(0, 'end')
        self.ud.o_so_luong.insert(0, '3')
        self.ud.ghi_cuu_tro()
        self.assertEqual(cuu_tro.lich_su(self.cn, 'H001'),
                         [('2026-12-14 10:00:00', 'Thuốc', 3, 'túi', 'Đội Tây Nha Trang 1')])
        self.assertIn('Đã ghi: Thuốc 3 túi cho H001', self.ud.nhan_kq_ct.cget('text'))
        self.assertEqual(self.ud.bang_ct.gia_tri('H001')[5], '1 lần, gần nhất 10:00 14/12')
        self.assertEqual(self.ud.bang_ct.get_children()[-1], 'H001')      # vừa nhận: xuống cuối danh sách
        self.assertIn('Thuốc 3 túi', self.ud.nhan_ct[3].cget('text'))

    def test_ghi_cho_nhieu_ho_cung_luc_va_nguoi_dan_tu_den_nhan(self):
        self.nhap_mau()
        self.chon_ho_cuu_tro('H002', 'H003')
        self.assertEqual(self.ud.o_doi_ct.gia_tri(), ('Người dân tự đến nhận',))   # chưa nhập danh sách đội
        self.ud.ghi_cuu_tro()
        self.assertEqual([cuu_tro.lich_su(self.cn, m) for m in ('H002', 'H003')],
                         [[('2026-12-14 10:00:00', 'Nước uống', 1, 'thùng', 'Người dân tự đến nhận')]] * 2)

    def test_so_luong_khong_hop_le_hoac_chua_chon_ho_thi_khong_ghi(self):
        self.nhap_mau()
        self.ud.ghi_cuu_tro()
        self.assertIn('Chọn ít nhất một hộ', self.ud.nhan_kq_ct.cget('text'))
        self.chon_ho_cuu_tro('H001')
        # Soát chéo 17/12/2026: '2.5' từng được ghi thành 25 thùng, '-3' thành 3, '1e3' thành 13.
        for so in ('0', 'abc', '', '2.5', '-3', '1e3', 'x', '1,5', '10000'):
            self.ud.o_so_luong.delete(0, 'end')
            self.ud.o_so_luong.insert(0, so)
            self.ud.ghi_cuu_tro()
            self.assertIn('Số lượng', self.ud.nhan_kq_ct.cget('text'), so)
        self.assertEqual(cuu_tro.lich_su(self.cn, 'H001'), [])

    def test_tu_lam_moi_giu_mon_va_doi_dang_chon(self):
        self.nhap_mau()
        self.nhap_doi_mau()
        self.chon_ho_cuu_tro('H001')
        self.ud.o_mon.current(4)
        self.ud.o_doi_ct.current(len(self.ud.o_doi_ct.gia_tri()) - 1)
        su_kien, ham = self.ud.o_doi_ct.da_gan
        ham(None)
        self.ud.lam_moi()
        self.chon_ho_cuu_tro('H001')                       # Tk thật phát lại sự kiện chọn sau khi làm mới
        self.assertEqual((self.ud.o_mon.get(), self.ud.o_doi_ct.get()), ('Áo phao (cái)', 'Người dân tự đến nhận'))

    def test_tim_vung_o_tab_cuu_tro(self):
        self.nhap_mau()
        self.ud.o_tim_ct.insert(0, 'nam nha trang')
        self.ud.lam_moi()
        self.assertEqual(len(self.ud.bang_ct.get_children()), 10)

    def test_xuat_nhat_ky_cuu_tro(self):
        self.nhap_mau()
        self.chon_ho_cuu_tro('H001')
        self.ud.ghi_cuu_tro()
        self.chon_tep.duong_dan_luu = os.path.join(thu_muc_tam(self), 'cuu_tro.csv')
        self.ud.xuat_cuu_tro()
        self.assertIn('Đã lưu 1 lần phát', self.hop_thoai.da_bao[-1])

    def test_hien_tat_ca_ho(self):
        self.nhap_mau()
        self.chon_ho('H001')
        self.ud.doi_trang_thai(tt.AN_TOAN)
        self.ud.hien_tat_ca.set(True)
        self.ud.lam_moi()
        self.assertEqual(len(self.ud.bang.get_children()), 40)

    def test_tim_vung_thi_chi_hien_ho_cua_vung_do(self):
        self.nhap_mau()
        self.ud.o_tim.insert(0, 'ben cu')
        su_kien, ham = self.ud.o_tim.da_gan        # gõ phím là lọc ngay (sự kiện <KeyRelease>)
        self.assertEqual(su_kien, '<KeyRelease>')
        ham(None)
        hien = self.ud.bang.get_children()
        self.assertEqual(len(hien), 6)
        self.assertTrue(all('Bến Cũ' in self.ud.bang.gia_tri(m)[2] for m in hien))
        self.ud.xoa_tim()
        self.assertEqual(len(self.ud.bang.get_children()), 40)

    def test_bat_dau_dot_lu_moi_bam_khong_thi_khong_doi(self):
        self.nhap_mau()
        self.chon_ho('H001')
        self.ud.doi_trang_thai(tt.AN_TOAN)
        self.hop_thoai.tra_loi = False
        self.ud.bat_dau()
        self.assertEqual(trang_thai_cua(self.cn, 'H001'), tt.AN_TOAN)
        self.assertIn('Chưa có tin', self.hop_thoai.da_hoi[-1])
        self.assertEqual(self.hop_thoai.nut_mac_dinh[-1], 'no')   # đặt lại cả danh sách: lỡ bấm Enter là Không
        self.assertEqual(self.hop_nhap.da_hoi, [])             # không còn hỏi tên xã/phường

    def test_bat_dau_dot_lu_moi_dat_lai_va_hien_gio_bat_dau(self):
        self.nhap_mau()
        self.assertEqual(self.ud.nhan_dot_lu.cget('text'), '· đợt lũ từ 08:00 14/12')
        self.chon_ho('H001')
        self.ud.doi_trang_thai(tt.AN_TOAN)
        self.ud.bat_dau()                                      # bấm Có
        self.assertEqual(trang_thai_cua(self.cn, 'H001'), tt.CHUA_CO_TIN)
        self.assertEqual(csdl.luc_bat_dau(self.cn), '2026-12-14 10:00:00')
        self.assertEqual(self.ud.nhan_dot_lu.cget('text'), '· đợt lũ từ 10:00 14/12')
        self.assertEqual(self.hop_nhap.da_hoi, [])

    def test_copy_bao_cao(self):
        self.nhap_mau()
        self.ud.copy_bao_cao()
        self.assertTrue(self.ud.goc.bo_nho_tam.startswith('[KHÔNG BỎ SÓT]'))

    def test_xuat_csv(self):
        self.nhap_mau()
        self.chon_tep.duong_dan_luu = os.path.join(thu_muc_tam(self), 'danh_sach.csv')
        self.ud.xuat_csv()
        self.assertEqual(len(doc_bang(self.chon_tep.duong_dan_luu)), 41)


class TestMoTa(unittest.TestCase):
    def test_mo_ta_ket_qua_co_khop_ho(self):
        kq = tach_tin.phan_tich('cụ 80 tuổi, nước tới mái, 0120000101')
        self.assertEqual(mo_ta_ket_qua(7, ('H001',), kq),
                         'Đã ghi tin #7. SĐT: 0120000101. Số người: không rõ. '
                         'Dấu hiệu: người già, NGUY CẤP. Đã cập nhật hộ: H001.')

    def test_mo_ta_ket_qua_khong_khop_ho(self):
        kq = tach_tin.phan_tich('cần nước uống')
        self.assertIn('Không khớp hộ nào', mo_ta_ket_qua(8, (), kq))

    def test_mo_ta_ho(self):
        d = xep_hang.Dong(1, 'H010', 'Ngô Thị Tư', 'Chân đồi Gò Sạn', 'Thôn Gò Sạn', '0120000110', 1,
                          tt.CAN_CUU, 'Cần cứu', 'người già ở một mình', 0.3, '', 7)
        self.assertEqual(mo_ta_ho(d), ('H010 · Ngô Thị Tư', 'Chân đồi Gò Sạn, Thôn Gò Sạn', 'SĐT 0120000110',
                                       '1 người · người già ở một mình', 'Cần cứu · 0.3 giờ từ tin cuối'))


class TestGiuMauThe(unittest.TestCase):
    def test_bo_muc_lam_mat_mau_the_cua_tk_8_6_9(self):
        self.assertEqual(_giu_mau_the(tk_gia.Style(), 'background'), [('selected', '#4a6984')])
