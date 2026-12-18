"""Chạy thử giao diện THẬT (tkinter thật, có cửa sổ) qua một buổi trực lũ giả lập, rồi tự đóng.

Các bài trong kiem_thu/ dùng tkinter giả lập nên chạy được cả trên máy không có màn hình.
Tệp này bổ sung phần còn lại: dựng đúng cửa sổ người dùng thấy, bấm thử mọi chức năng,
và kiểm tra ô nhận tin, danh sách, ô hộ đang chọn không bị màn hình nhỏ che mất.
Hộp thoại (thông báo, chọn tệp, nhập tên) được thay bằng bản giả để không phải chờ người bấm.

Chạy:                              python cong_cu/thu_giao_dien_that.py
Linux không có màn hình (CI):      xvfb-run -a python cong_cu/thu_giao_dien_that.py
"""
import os
import sys
import tkinter
import unittest
from itertools import compress
from pathlib import Path
from tkinter import ttk

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC))

from giao_dien.cua_so import tao_ung_dung  # noqa: E402  (cần sys.path ở trên)
from kiem_thu import tk_gia  # noqa: E402
from kiem_thu.mau import doc_bang, thu_muc_tam  # noqa: E402
from loi import csdl  # noqa: E402
from loi import trang_thai as tt  # noqa: E402

TEP_HO = str(GOC / 'du_lieu_mau' / 'ho_mau.csv')
TEP_DOI = str(GOC / 'du_lieu_mau' / 'doi_cuu_ho_mau.csv')
BAY_GIO = '2026-12-15 10:00:00'


def setUpModule():
    """Giữ MỘT cửa sổ gốc ẩn sống suốt lượt chạy.

    Trên macOS, Tk chỉ ghi nhớ trình thông dịch (interpreter) của cửa sổ gốc ĐẦU TIÊN trong tiến trình
    (TKApplication._eventInterp, tkMacOSXInit.c) và không bao giờ cập nhật hay xóa khi cửa sổ đó bị hủy.
    Mục menu "Preferences…" của macOS hỏi lại chính trình thông dịch ấy
    (validateUserInterfaceItem → Tcl_FindCommand). Mỗi bài thử dựng rồi hủy một cửa sổ; từ bài thứ hai,
    hễ macOS quét menu (NSMenu _simulateOpening) giữa lúc update() thì Tk đọc trình thông dịch đã chết
    và sập SIGSEGV hoặc "called Tcl_FindHashEntry on deleted table" (SIGABRT). Cửa sổ ẩn này là cửa sổ gốc
    đầu tiên nên trình thông dịch được nhớ không bao giờ chết trước khi tiến trình kết thúc.
    Phần mềm thật chỉ dựng một cửa sổ gốc nên không gặp tình huống này."""
    giu = tkinter.Tk()
    giu.withdraw()
    unittest.addModuleCleanup(giu.destroy)


class ThuGiaoDienThat(unittest.TestCase):
    def setUp(self):
        self.cn = csdl.mo(':memory:', '2026-12-15 06:00:00')
        self.addCleanup(self.cn.close)
        self.hop_thoai = tk_gia.HopThoaiGia()
        self.chon_tep = tk_gia.ChonTepGia()
        self.hop_nhap = tk_gia.HopNhapGia()
        self.ud = tao_ung_dung(tkinter, ttk, self.hop_thoai, self.chon_tep, self.hop_nhap, self.cn,
                               lambda: BAY_GIO)
        self.addCleanup(self.ud.goc.destroy)
        self.ud.goc.update()

    def ghi(self, noi_dung, ham):
        self.ud.o_tin.insert('1.0', noi_dung)
        ham()
        self.ud.goc.update()

    def chon(self, *ma_ho):
        self.ud.bang.selection_set(*ma_ho)
        self.ud.goc.update()            # Tk thật tự phát sự kiện <<TreeviewSelect>>

    def nam_trong_cua_so(self, o):
        goc = self.ud.goc
        return (o.winfo_rootx() >= goc.winfo_rootx()
                and o.winfo_rooty() >= goc.winfo_rooty()
                and o.winfo_rootx() + o.winfo_width() <= goc.winfo_rootx() + goc.winfo_width()
                and o.winfo_rooty() + o.winfo_height() <= goc.winfo_rooty() + goc.winfo_height())

    def con_chau(self, o):
        con = o.winfo_children()
        return con + [c for x in con for c in self.con_chau(x)]

    def test_moi_nut_o_moi_tab_va_the_dem_deu_hien_du_khong_bi_cat(self):
        # Pack thiếu chỗ thì cắt bớt hoặc giấu hẳn ô cuối: nút, ô chọn, ô nhập phải hiện, đủ rộng, đủ cao,
        # nằm trong cửa sổ. Xem lần lượt từng tab (tab không mở thì Tk không vẽ).
        loai = ('TButton', 'TCombobox', 'TSpinbox', 'TEntry')
        so_o = []
        for i, ten in enumerate(self.ud.so_tay.tabs()):
            self.ud.so_tay.select(i)
            self.ud.goc.update()
            cac_o = self.con_chau(self.ud.goc.nametowidget(ten))
            can_xem = list(compress(cac_o, [o.winfo_class() in loai for o in cac_o])) + list(self.ud.the_dem)
            bi_cat = [str(o) for o in compress(can_xem, [
                not (o.winfo_ismapped() and o.winfo_width() >= min(o.winfo_reqwidth(), 120)
                     and o.winfo_height() >= o.winfo_reqheight() and self.nam_trong_cua_so(o))
                for o in can_xem])]
            self.assertEqual(bi_cat, [], self.ud.so_tay.tab(i, 'text'))
            so_o.append(len(can_xem) - len(self.ud.the_dem))
        self.assertEqual(len(so_o), 5)
        self.assertGreaterEqual(so_o[0], 11)       # trang chính: 3 nút ghi tin, ô tìm, Xoá, 4 nút trạng thái, ô đội, Giao
        self.assertGreaterEqual(so_o[2], 6)        # cứu trợ: Xoá, ô tìm, món, số lượng, đội, Ghi đã phát

    def test_loi_khi_bam_hien_thanh_hop_thoai(self):
        # Ghi CSV vào thư mục không có thật: Tk thật bắt lỗi của thao tác và phải báo bằng hộp thoại.
        self.chon_tep.duong_dan_luu = os.path.join(thu_muc_tam(self), 'khong_co_thu_muc_nay', 'x.csv')
        self.ud.goc.after(0, self.ud.xuat_csv)
        self.ud.goc.update()
        self.assertEqual(len(self.hop_thoai.da_bao_loi), 1, self.hop_thoai.da_bao_loi)

    def test_cua_so_vua_man_hinh_va_khong_che_mat_o_nao(self):
        goc = self.ud.goc
        self.assertLessEqual(goc.winfo_width(), goc.winfo_screenwidth())
        self.assertLessEqual(goc.winfo_height() + 99, goc.winfo_screenheight())   # tiêu đề, menu, thanh tác vụ
        self.assertGreaterEqual(self.ud.o_tin.winfo_height(), 40)      # ô dán tin còn ít nhất 2 dòng
        self.assertGreaterEqual(self.ud.bang.winfo_height(), 120)      # danh sách còn vài dòng
        for o in (self.ud.o_tin, self.ud.nhan_ket_qua, self.ud.bang, self.ud.nhan_ten, self.ud.o_doi,
                  self.ud.nhan_doi, self.ud.o_tim):
            self.assertTrue(self.nam_trong_cua_so(o), str(o))

    def test_ho_dang_chon_hien_du_ten_dia_chi_sdt_va_tin_moi_nhat(self):
        # Soát 17/12/2026: dòng "Tin mới nhất" xếp sau cùng bị pack cắt mất ở màn hình 1280x720. Phần chỉ ô này
        # có (tên, địa chỉ, SĐT, tin mới nhất) phải hiện đủ; lý do và tình trạng (đã có ở hàng đang chọn trong
        # bảng) mới được cắt khi màn hình thấp. Bấm đúp vào hộ thì đọc đủ mọi tin.
        self.chon_tep.duong_dan_mo = TEP_HO
        self.ud.nhap_csv()
        self.ghi('Nhà 0120000107: 3 người, cụ bà nằm liệt trên giường, nước đã vào nhà nửa mét, xin cho xuồng '
                 'tới sớm giúp với ạ', self.ud.ghi_nhan_can_cuu)
        self.chon('H007')
        khung = self.ud.nhan_tin_moi.master
        nhan = list(compress(khung.winfo_children(), [o.winfo_class() == 'TLabel' for o in khung.winfo_children()]))
        can_du = list(compress(nhan, [o in (self.ud.nhan_ten, self.ud.nhan_tin_moi) or str(o.cget('text')).startswith(
            'SĐT') or 'Vĩnh Ngọc' in str(o.cget('text')) for o in nhan]))
        self.assertEqual(len(can_du), 4)
        bi_cat = [str(o.cget('text'))[:30] for o in compress(can_du, [
            not (o.winfo_ismapped() and o.winfo_height() >= o.winfo_reqheight()) for o in can_du])]
        self.assertEqual(bi_cat, [])
        # Tk không cho tự phát sự kiện bấm đúp: kiểm sự kiện đã gắn vào bảng thật, rồi gọi đúng hàm đó.
        self.assertIn('<Double-Button-1>', self.ud.bang.bind())
        self.ud.xem_tin_cua_ho()
        self.assertIn('cụ bà nằm liệt trên giường', ([''] + self.hop_thoai.da_bao)[-1])

    def test_mot_buoi_truc_lu(self):
        ud = self.ud
        self.chon_tep.duong_dan_mo = TEP_HO
        ud.nhap_csv()
        self.assertEqual(len(ud.bang.get_children()), 40)

        ud.ghi_nhan_can_cuu()                               # ô tin còn trống
        self.assertIn('Chưa có nội dung', ud.nhan_ket_qua.cget('text'))
        self.ghi('Cứu, nước tới mái, 0120 000 105', ud.ghi_nhan_can_cuu)
        self.assertEqual(ud.bang.get_children()[0], 'H005')
        self.assertIn('H005', ud.nhan_ket_qua.cget('text'))
        self.ghi('Nhà 0120000101 an toàn', ud.ghi_nhan_an_toan)
        self.assertNotIn('H001', ud.bang.get_children())   # hộ an toàn được ẩn khỏi danh sách
        for so in ('0129 777 001', '0129 777 002', '0129 777 003'):
            self.ghi('kẹt nước, gọi ' + so, ud.ghi_nhan_can_cuu)
        self.assertEqual(ud.so_tay.tab(ud.trang_cho, 'text'), 'Tin chưa khớp (3)')

        self.chon('H010')
        self.assertTrue(ud.nhan_ten.cget('text').startswith('H010 · '))
        self.chon_tep.duong_dan_mo = TEP_DOI
        ud.nhap_doi()
        self.assertEqual(ud.so_tay.tab(ud.trang_doi, 'text'), 'Đội cứu hộ (6)')
        self.chon('H002', 'H003')                           # Phường Nha Trang và Phường Bắc Nha Trang
        cac_dong = list(ud.o_doi.cget('values'))
        self.assertTrue(cac_dong[0].startswith('Đội cơ động · cùng khu vực'), cac_dong)   # phụ trách cả hai hộ
        ud.o_doi.current([d.split(' · ')[0] for d in cac_dong].index('Đội Nha Trang'))
        ud.o_doi.event_generate('<<ComboboxSelected>>')
        ud.goc.update()
        self.assertIn('0129000205', ud.nhan_doi.cget('text'))
        ud.giao_doi()
        self.assertEqual([ud.bang.set(ma, 'tinh_trang') for ma in ('H002', 'H003')], ['Giao Đội Nha Trang'] * 2)
        self.chon('H004')
        ud.doi_trang_thai(tt.AN_TOAN)
        self.chon('H006')
        ud.doi_trang_thai(tt.DA_CUU)
        self.assertNotIn('H004', ud.bang.get_children())
        self.assertNotIn('H006', ud.bang.get_children())

        self.chon()
        ud.gan_tin()                                        # chưa chọn tin và hộ: chỉ nhắc
        self.assertIn('Chọn 1 tin', self.hop_thoai.da_bao[-1])
        ud.bang_tin.selection_set(ud.bang_tin.get_children()[0])
        self.chon('H010')
        ud.gan_tin()
        ud.bang_tin.selection_set(ud.bang_tin.get_children()[0])
        ud.tao_ho()
        ud.bang_tin.selection_set(ud.bang_tin.get_children()[0])
        ud.bo_qua_tin()
        self.assertEqual(ud.so_tay.tab(ud.trang_cho, 'text'), 'Tin chưa khớp (0)')
        self.assertEqual(ud.the_dem[0].cget('text'), '3\nCần cứu')   # H005, H010 và hộ mới N0004

        ud.hien_tat_ca.set(True)
        ud.lam_moi()
        self.assertEqual(len(ud.bang.get_children()), 41)  # 40 hộ + 1 hộ ngoài danh sách
        ud.hien_tat_ca.set(False)
        ud.o_tim.insert(0, 'ben cu')
        ud.lam_moi()
        dia_chi = [ud.bang.set(ma, 'dia_chi') for ma in ud.bang.get_children()]
        self.assertEqual(len(dia_chi), 5)                   # 6 hộ Thôn Bến Cũ, H001 đã an toàn
        self.assertTrue(all('Bến Cũ' in d for d in dia_chi), dia_chi)

        ud.so_tay.select(2)                                 # tab Cứu trợ: hộ kẹt lên đầu, ghi đồ đã phát
        self.ghi('Nhà 0120000107 kẹt trên gác, đường bị chia cắt, tạm ổn', ud.ghi_nhan_ket)
        self.assertEqual(ud.bang_ct.get_children()[0], 'H007')
        ud.bang_ct.selection_set('H007')
        ud.goc.update()
        self.assertEqual(ud.o_doi_ct.get(), 'Đội Tây Nha Trang 1 · cùng khu vực')
        ud.o_mon.current(1)
        ud.ghi_cuu_tro()
        ud.goc.update()
        self.assertIn('Đã ghi: Lương thực 1 suất cho H007', ud.nhan_kq_ct.cget('text'))
        self.assertIn('Lương thực 1 suất', ud.nhan_ct[3].cget('text'))
        ud.so_tay.select(0)

        ud.copy_bao_cao()
        bao_cao = ud.goc.clipboard_get()
        self.assertTrue(bao_cao.startswith('[KHÔNG BỎ SÓT]'))
        self.assertIn('vùng tìm: ben cu', bao_cao)
        self.chon_tep.duong_dan_luu = os.path.join(thu_muc_tam(self), 'danh_sach.csv')
        ud.xuat_csv()
        self.assertEqual(len(doc_bang(self.chon_tep.duong_dan_luu)), 1 + 5)

        ud.xoa_tim()
        self.hop_thoai.tra_loi = False                      # bấm Không: không đổi gì
        ud.bat_dau()
        self.assertEqual(ud.the_dem[0].cget('text'), '3\nCần cứu')
        self.hop_thoai.tra_loi = True
        ud.bat_dau()
        self.assertEqual(ud.the_dem[0].cget('text'), '0\nCần cứu')
        self.assertEqual(ud.nhan_dot_lu.cget('text'), '· đợt lũ từ 10:00 15/12')
        self.assertEqual(self.hop_nhap.da_hoi, [])              # không còn hỏi tên xã/phường
        for i in range(len(ud.so_tay.tabs())):
            ud.so_tay.select(i)
            ud.goc.update()


unittest.main(verbosity=2)
