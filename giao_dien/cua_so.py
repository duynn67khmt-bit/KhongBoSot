"""Giao diện tkinter của Không Bỏ Sót – bố cục "danh sách bên trái, chi tiết bên phải".

Màn hình chính:
  - thanh trên: giờ bắt đầu đợt lũ, giờ cập nhật, nút Copy báo cáo; hàng thẻ đếm theo trạng thái
  - trái: ô nhận tin mới, ô tìm vùng, danh sách ưu tiên (6 cột)
  - phải: hộ đang chọn (thông tin + nút cập nhật) và ô bấm chọn đội cứu hộ
Các tab khác: tin chưa khớp hộ, cứu trợ (ghi đồ đã phát cho từng hộ), danh sách đội cứu hộ, nhật ký.
Việc ít dùng (nhập danh sách hộ/đội, xuất CSV, bắt đầu đợt lũ) nằm trong menu Tệp; cách dùng ở menu Trợ giúp.
Màn hình thấp (máy chiếu, laptop phóng to chữ) thì chỉ danh sách co lại (nó cuộn được), các nút luôn hiện.

Hàm tao_ung_dung nhận các module tkinter qua tham số, nên kiểm thử được bằng bản giả lập.
Mọi xử lý nằm ở thư mục loi/. Rẽ nhánh được thay bằng tra bảng: (ham_khi_khong, ham_khi_co)[dieu_kien].
"""
from itertools import compress
from typing import NamedTuple

from loi import bao_cao, csdl, cuu_tro, doi_cuu_ho, nhan_tin, nhap_ds, tach_tin, xep_hang
from loi import trang_thai as tt

PHONG = 'Segoe UI'
NEN = '#f3f4f6'
# Màu dòng theo mã trạng thái 0..5: chưa có tin, an toàn, cần cứu, đã giao đội, đã cứu, kẹt (tạm an toàn)
MAU_DONG = ('#ffffff', '#e3f4e8', '#fde2e2', '#dde9fb', '#eceff3', '#ffe8d1')
# Thẻ đếm (nền, chữ) theo thứ tự ưu tiên: cần cứu, chưa có tin, kẹt, đã giao đội, an toàn, đã cứu, tin chưa khớp
MAU_THE = (('#fde2e2', '#8a1c1c'), ('#fff1cc', '#7a5200'), ('#ffe0c2', '#8a3c00'), ('#dde9fb', '#1d3f7a'),
           ('#e3f4e8', '#1d5e2f'), ('#e5e7eb', '#374151'), ('#ede4fb', '#4b2a7a'))

COT_BANG = ('stt', 'ho', 'dia_chi', 'tinh_trang', 'ly_do', 'im_lang')
TIEU_DE_BANG = ('#', 'Hộ', 'Địa chỉ', 'Tình trạng', 'Vì sao ưu tiên', 'Im lặng')
# Độ rộng ban đầu: cột giãn để nhỏ, Tk tự nới cho vừa bảng. (Tk không thu cột ở lần vẽ đầu,
# nên nếu để rộng sẵn thì màn hình hẹp sẽ bị cắt mất cột bên phải.)
RONG_BANG = (30, 175, 80, 96, 80, 70)
GIAN_BANG = (False, False, True, False, True, False)      # cột nào được giãn khi cửa sổ rộng ra

COT_TIN = ('ma_tin', 'luc', 'diem', 'sdt', 'noi_dung')
TIEU_DE_TIN = ('Mã tin', 'Lúc', 'Điểm', 'Số điện thoại', 'Nội dung')
RONG_TIN = (60, 95, 50, 120, 200)
GIAN_TIN = (False, False, False, False, True)

COT_CT = ('stt', 'ho', 'dia_chi', 'tinh_trang', 'nguoi', 'da_nhan', 'cho')
TIEU_DE_CT = ('#', 'Hộ', 'Địa chỉ', 'Tình trạng', 'Người', 'Đã nhận', 'Đã chờ')
RONG_CT = (30, 175, 80, 96, 60, 90, 70)
GIAN_CT = (False, False, True, False, False, True, False)

COT_DOI = ('ten', 'sdt', 'phuong_tien', 'khu_vuc', 'dang_giu')
TIEU_DE_DOI = ('Đội', 'SĐT', 'Phương tiện', 'Phụ trách', 'Đang giữ')
RONG_DOI = (170, 110, 120, 300, 90)
GIAN_DOI = (False, False, False, True, False)

COT_NK = ('luc', 'ma_ho', 'tu', 'den', 'ghi_chu')
TIEU_DE_NK = ('Lúc', 'Mã hộ', 'Từ', 'Sang', 'Ghi chú')
RONG_NK = (170, 70, 110, 110, 200)
GIAN_NK = (False, False, False, False, True)

NHAN_DAU_HIEU = ('người già', 'trẻ nhỏ', 'bà bầu', 'liệt/bệnh nặng', 'ở một mình', 'NGUY CẤP')
CHI_TIET_TRONG = ('Chưa chọn hộ nào', 'Bấm vào một hộ trong danh sách để xem chi tiết và cập nhật. '
                  'Giữ Ctrl để chọn nhiều hộ. Bấm đúp vào hộ để đọc đủ mọi tin của hộ.', '', '', '')
GOI_Y_TIN = 'Hộ có số điện thoại khớp với tin sẽ được cập nhật và nhảy lên đầu danh sách.'
HOI_GHI_THAP = ('Tin này có dấu hiệu nguy hiểm tức thời:\n\n"%s"\n\n'
                'Vẫn ghi là "%s"? Chỉ bấm Có khi đã gọi lại và xác minh hộ đang an toàn.')
CHUA_GHI = 'Chưa ghi. Tin vẫn còn trong ô: nếu hộ đang nguy hiểm, bấm "Ghi: CẦN CỨU".'
# Tin "An toàn"/"Kẹt" khớp số phụ hoặc khớp nhiều hộ: hỏi từng hộ (mặc định Không), vì hạ mức nhầm là hộ bị ẩn.
HOI_XAC_NHAN = ('Tin #%d báo "%s" có số điện thoại trùng %s:\n\n%s · %s\n%s\nSĐT: %s · SĐT phụ: %s\n\n'
                'Tin này đúng là của hộ này? Bấm Có thì hộ chuyển sang "%s". Bấm Không thì hộ giữ nguyên.')
HOI_GAN = 'Gắn tin #%d vào hộ:\n\n%s · %s\n%s\nSĐT: %s\n\nHộ sẽ chuyển sang "%s". Đúng hộ này chứ?'
HOI_BO_QUA = 'Bỏ qua %d tin đang chọn? Tin bị bỏ qua không còn hiện ở đâu nữa.'
CANH_BAO_BO_QUA = '\n\nCHÚ Ý: %d tin trong số đó có dấu hiệu NGUY CẤP.'
KHONG_DOI_DUOC = ('%d hộ không chuyển %s được vì bước chuyển không hợp lệ (ví dụ hộ đã cứu, hay hộ an toàn chưa '
                  'được hỏi lại): %s.\n\nCác hộ còn lại đã được cập nhật.')
CHUA_CO_DOI = 'Chưa có đội: Tệp > Nhập danh sách đội cứu hộ'
DOI_TRONG = doi_cuu_ho.Doi('', '', '', '', 0, 0)
TU_DEN_NHAN = 'Người dân tự đến nhận'
GHI_CHU_CT = ('Hộ kẹt lên đầu, rồi đến hộ chờ lâu nhất kể từ lần nhận đồ gần nhất. Danh sách này chỉ để chia đồ '
              'cho đều; hộ cần cứu người xử lý ở tab Danh sách ưu tiên.')
CT_TRONG = ('Chưa chọn hộ nào', 'Bấm vào một hộ bên trái. Giữ Ctrl để chọn nhiều hộ nhận cùng một món.', '', '')
CACH_DUNG = ('Giữ Ctrl để chọn nhiều hộ, rồi bấm một nút để cập nhật cùng lúc. Bấm đúp vào một hộ để đọc đủ '
             'mọi tin của hộ (ô bên phải chỉ có chỗ cho tin mới nhất, rút gọn).',
             'Biết vùng nào ngập: gõ tên phường, tổ, hay tên phường/xã cũ (ví dụ "vinh ngoc") vào ô Tìm vùng; '
             'không dấu cũng được. Nhiều điều kiện thì ngăn bằng dấu phẩy, ví dụ "nam nha trang, to 7".',
             'Giao đội: chọn hộ, bấm chọn đội trong ô dưới các nút rồi bấm "Giao cho đội này". "cùng khu vực" là '
             'đội phụ trách khu vực của hộ đang chọn (hoặc vùng đang tìm); các đội này đứng đầu, trong đó đội '
             'đang giữ ít hộ hơn đứng trước. '
             'Thứ tự chỉ để chọn nhanh: người trực quyết định đội nào đi.',
             '"Kẹt, tạm an toàn": đã xác nhận hộ an toàn tại lúc hỏi nhưng chưa cứu ra được. Quá 1,5 giờ '
             'chưa hỏi lại thì hộ tự lên đầu nhóm "Chưa có tin". Hỏi lại được (gọi điện, đội phát đồ ghé qua) mà '
             'hộ vẫn an toàn: chọn hộ, bấm lại "Kẹt, tạm an toàn" để tính lại 1,5 giờ. Phát đồ không tự tính là đã hỏi lại.',
             'Hộ đã giao đội quá 1,5 giờ chưa có tin cũng lên đầu nhóm "Chưa có tin": hỏi lại đội, rồi bấm lại '
             '"Giao cho đội này" để tính lại 1,5 giờ.',
             'Tab Cứu trợ: hộ kẹt lên đầu, rồi đến hộ chờ lâu nhất kể từ lần nhận đồ gần nhất. Chọn hộ, chọn món, '
             'số lượng, đội rồi bấm "Ghi đã phát". Danh sách này chỉ để chia đồ cho đều, không thay thứ tự cứu người.',
             'Copy báo cáo và Xuất CSV lấy đúng danh sách đang hiện.')


class UngDung(NamedTuple):
    goc: object
    so_tay: object
    trang_cho: object
    nhan_dot_lu: object
    the_dem: object
    o_tim: object
    hien_tat_ca: object
    bang: object
    nhan_ten: object
    o_doi: object
    nhan_doi: object
    trang_doi: object
    bang_doi: object
    o_tin: object
    nhan_ket_qua: object
    bang_tin: object
    bang_nhat_ky: object
    lam_moi: object
    xoa_tim: object
    nhap_csv: object
    bat_dau: object
    ghi_nhan_can_cuu: object
    ghi_nhan_an_toan: object
    ghi_nhan_ket: object
    doi_trang_thai: object
    giao_doi: object
    gan_tin: object
    tao_ho: object
    bo_qua_tin: object
    copy_bao_cao: object
    xuat_csv: object
    nhap_doi: object
    them_doi: object
    cach_dung: object
    trang_ct: object
    bang_ct: object
    o_tim_ct: object
    nhan_ct: object
    o_mon: object
    o_so_luong: object
    o_doi_ct: object
    nhan_kq_ct: object
    ghi_cuu_tro: object
    xuat_cuu_tro: object
    nhan_tin_moi: object
    xem_tin_cua_ho: object


def mo_ta_ket_qua(ma_tin, khop, kq, chua_xac_nhan=0):
    """Câu báo lại cho người trực sau khi ghi một tin. chua_xac_nhan: số hộ khớp số mà người trực chọn Không."""
    dau_hieu = ', '.join(compress(NHAN_DAU_HIEU, (kq.gia, kq.tre, kq.bau, kq.liet, kq.mot_minh, kq.nguy_cap)))
    chua = ('Không khớp hộ nào trong danh sách: xem tab "Tin chưa khớp".',
            'Chưa cập nhật hộ nào (chưa xác nhận hộ nào): tin nằm ở tab "Tin chưa khớp".')[int(chua_xac_nhan > 0)]
    giu = ''.join(compress((' Giữ nguyên %d hộ chưa xác nhận.' % chua_xac_nhan,), (chua_xac_nhan > 0,)))
    phan_khop = (chua, 'Đã cập nhật hộ: %s.%s' % (', '.join(khop), giu))[int(len(khop) > 0)]
    return 'Đã ghi tin #%d. SĐT: %s. Số người: %s. Dấu hiệu: %s. %s' % (
        ma_tin, ', '.join(kq.sdt) or 'không thấy', kq.so_nguoi or 'không rõ', dau_hieu or 'không rõ', phan_khop)


def mo_ta_ho(d):
    """5 dòng cho ô "Hộ đang chọn": tên, địa chỉ, SĐT, người + lý do, tình trạng."""
    nguoi = ('chưa rõ số người', '%d người' % d.so_nguoi)[int(d.so_nguoi > 0)]
    doi = ''.join(compress((' · ' + d.doi,), (len(d.doi) > 0,)))
    return ('%s · %s' % (d.ma_ho, d.chu_ho),
            xep_hang.dia_chi_day_du(d) or 'chưa có địa chỉ',
            'SĐT %s' % (d.sdt or 'chưa có'),
            ' · '.join(compress((nguoi, d.ly_do), (True, len(d.ly_do) > 0))),
            '%s · %.1f giờ từ tin cuối%s' % (d.ten_trang_thai, d.gio, doi))


SO_TIN_XEM = 6          # hộp "Tin của hộ": số tin mới nhất hiện ra, mỗi tin tối đa DAI_TIN_XEM chữ
DAI_TIN_XEM = 400


def mo_ta_cac_tin(chi_tiet, cac_tin):
    """Nội dung hộp "Tin của hộ" (bấm đúp vào hộ): đủ các dòng của ô "Hộ đang chọn" (màn hình thấp có thể cắt bớt
    dòng lý do, tình trạng), rồi các tin đã gắn, mới nhất trước."""
    tin = ['%s · %s:\n%s' % (bao_cao.gio_ngay(luc), tt.ten(loai), rut_gon(noi_dung, DAI_TIN_XEM))
           for luc, loai, noi_dung in cac_tin[:SO_TIN_XEM]]
    con = ['… và %d tin cũ hơn.' % (len(cac_tin) - SO_TIN_XEM)][:int(len(cac_tin) > SO_TIN_XEM)]
    return '\n\n'.join(['\n'.join(chi_tiet)] + (tin or ['Chưa có tin nào gắn với hộ này.']) + con)


def mo_ta_doi(d):
    """Dòng cạnh nút giao đội: 'SĐT 0129000201 · xuồng máy'. Khu vực phụ trách xem ở tab Đội cứu hộ."""
    phan = ('SĐT ' + d.sdt, d.phuong_tien)
    return ' · '.join(compress(phan, (len(d.sdt) > 0, len(d.phuong_tien) > 0)))


def mo_ta_ho_ct(d, da_nhan):
    """4 dòng cho ô hộ đang chọn ở tab Cứu trợ."""
    return ('%s · %s' % (d.ma_ho, d.chu_ho), d.dia_chi or 'chưa có địa chỉ',
            ' · '.join(compress(('SĐT ' + d.sdt, '%d người' % d.so_nguoi, d.ten_trang_thai),
                                (len(d.sdt) > 0, d.so_nguoi > 0, True))),
            'Đã nhận trong đợt lũ này: ' + (da_nhan or 'chưa nhận gì'))


def _da_nhan(d):
    return ('chưa nhận', '%d lần, gần nhất %s' % (d.so_lan, d.lan_cuoi))[int(d.so_lan > 0)]


def _tinh_trang(d):
    return (d.ten_trang_thai, 'Giao ' + d.doi)[int(d.trang_thai == tt.DA_GIAO_DOI and len(d.doi) > 0)]


def rut_gon(chu, toi_da=110):
    mot_dong = ' '.join(chu.split())
    return mot_dong[:toi_da] + '…' * int(len(mot_dong) > toi_da)


def _khong_lam_gi(*_):
    return None


def _khong_co_chu(*_):
    return ''


def _nut(ttk, cha, chu, lenh, kieu='TButton', canh='left'):
    nut = ttk.Button(cha, text=chu, command=lenh, style=kieu)
    nut.pack(side=canh, padx=3, pady=3)
    return nut


def _giu_mau_the(kieu, tuy_chon):
    """Tk 8.6.9 (đi kèm vài bản Python cũ trên Windows) làm mất màu thẻ của Treeview.
    Cách sửa quen thuộc: bỏ mục ('!disabled', '!selected') khỏi style map."""
    cac_muc = kieu.map('Treeview', query_opt=tuy_chon)
    return list(compress(cac_muc, [tuple(m[:2]) != ('!disabled', '!selected') for m in cac_muc]))


def _tao_bang(ttk, cha, cot, tieu_de, rong, gian, cao):
    khung = ttk.Frame(cha)
    khung.pack(fill='both', expand=True)
    bang = ttk.Treeview(khung, columns=cot, show='headings', height=cao, selectmode='extended')
    for ten, td, r, g in zip(cot, tieu_de, rong, gian):
        bang.heading(ten, text=td, anchor='w')
        bang.column(ten, width=r, minwidth=min(r, 60), anchor='w', stretch=g)
    cuon = ttk.Scrollbar(khung, orient='vertical', command=bang.yview)
    bang.configure(yscrollcommand=cuon.set)
    cuon.pack(side='right', fill='y')
    bang.pack(side='left', fill='both', expand=True)
    for ma, mau in enumerate(MAU_DONG):
        bang.tag_configure('t%d' % ma, background=mau)
    return bang


def _lam_day(bang, cac_dong):
    """Xoá rồi điền lại bảng; giữ lại các dòng đang chọn nếu chúng vẫn còn."""
    dang_chon = bang.selection()
    bang.delete(*bang.get_children())
    for ma_dong, gia_tri, the in cac_dong:
        bang.insert('', 'end', iid=ma_dong, values=gia_tri, tags=the)
    bang.selection_set(*compress(dang_chon, [bang.exists(m) for m in dang_chon]))


def _dat_kieu(ttk, goc):
    kieu = ttk.Style(goc)
    kieu.theme_use('clam')
    kieu.configure('.', font=(PHONG, 11), background=NEN)
    kieu.configure('Treeview', font=(PHONG, 11), rowheight=30, background='#ffffff', fieldbackground='#ffffff')
    kieu.configure('Treeview.Heading', font=(PHONG, 10, 'bold'), background='#e5e7eb', padding=(6, 5))
    kieu.map('Treeview', foreground=_giu_mau_the(kieu, 'foreground'), background=_giu_mau_the(kieu, 'background'))
    kieu.configure('TButton', padding=(10, 4))   # nút thấp bớt: màn hình 1280x720 vẫn hiện đủ chữ của hộ đang chọn
    kieu.configure('Chinh.TButton', font=(PHONG, 11, 'bold'), background='#1f5fbf', foreground='#ffffff')
    kieu.map('Chinh.TButton', background=[('active', '#174c99')])
    kieu.configure('Do.TButton', font=(PHONG, 11, 'bold'), foreground='#9b1c1c')
    kieu.configure('Xanh.TButton', font=(PHONG, 11, 'bold'), foreground='#1d5e2f')
    kieu.configure('Cam.TButton', font=(PHONG, 11, 'bold'), foreground='#8a3c00')
    kieu.configure('TieuDe.TLabel', font=(PHONG, 16, 'bold'))
    kieu.configure('Mo.TLabel', font=(PHONG, 10), foreground='#6b7280')
    kieu.configure('Ten.TLabel', font=(PHONG, 14, 'bold'))
    kieu.configure('Sdt.TLabel', font=(PHONG, 13, 'bold'), foreground='#1f5fbf')
    kieu.configure('TLabelframe.Label', font=(PHONG, 10, 'bold'), foreground='#6b7280')
    for i, (nen, chu) in enumerate(MAU_THE):
        kieu.configure('The%d.TLabel' % i, font=(PHONG, 12, 'bold'), background=nen, foreground=chu,
                       padding=(12, 4))


def tao_ung_dung(tk, ttk, hop_thoai, chon_tep, hop_nhap, cn, dong_ho):
    """tk, ttk, hop_thoai, chon_tep, hop_nhap: tkinter, tkinter.ttk, tkinter.messagebox,
    tkinter.filedialog, tkinter.simpledialog. cn: kết nối CSDL. dong_ho: hàm trả về giờ hiện tại."""
    goc = tk.Tk()
    goc.title('Không Bỏ Sót – trực lũ xã/phường (bản thử nghiệm)')
    # Một thao tác gặp lỗi (ví dụ ghi CSV vào tệp đang mở trong Excel): Tk mặc định chỉ in ra cửa sổ lệnh,
    # người trực không thấy. Báo bằng hộp thoại; dữ liệu đã lưu không bị ảnh hưởng.
    goc.report_callback_exception = lambda loai, loi, vet: hop_thoai.showerror(
        'Chưa làm được', 'Thao tác vừa rồi chưa làm được.\n\n%s: %s' % (loai.__name__, loi))
    # Cửa sổ co theo màn hình (máy chiếu 1024x768, laptop 1366x768), đặt giữa màn hình.
    # Chừa 110 điểm ảnh theo chiều cao: thanh tiêu đề ~31, thanh menu ~20, thanh tác vụ Windows 11 ~48.
    # Màn hình lớn thì giữ 1280x760.
    man_rong, man_cao = goc.winfo_screenwidth(), goc.winfo_screenheight()
    rong, cao = min(1280, man_rong - 16), min(760, man_cao - 110)
    goc.geometry('%dx%d+%d+%d' % (rong, cao, (man_rong - rong) // 2, (man_cao - 100 - cao) // 2))
    goc.minsize(min(1000, rong), min(600, cao))
    goc.configure(background=NEN)
    goc.option_add('*TCombobox*Listbox.font', (PHONG, 11))      # chữ trong danh sách thả xuống của ô chọn đội
    _dat_kieu(ttk, goc)
    hien_tat_ca = tk.BooleanVar(goc, value=False)
    da_hien = [[]]          # các dòng đang hiện trên danh sách (để ô chi tiết tra lại)
    da_hien_ct = [[]]       # các dòng đang hiện ở tab Cứu trợ
    ten_doi_ct = [[]]       # tên các đội trong ô "Đội" ở tab Cứu trợ (dòng cuối: người dân tự đến nhận)
    doi_chon_ct = ['']      # đội người trực đang chọn ở tab Cứu trợ
    ho_chon_truoc_ct = [()]
    goi_y_doi = [[]]        # các đội trong ô chọn đội, theo thứ tự gợi ý
    doi_da_chon = ['']      # tên đội người trực đang chọn: tự làm mới không được đổi mất
    ho_chon_truoc = [()]    # các hộ đang chọn ở lần cập nhật trước

    # ---------- Hành động ----------
    def lam_moi():
        bay_gio = dong_ho()
        cac_ho = xep_hang.bang_uu_tien(cn, bay_gio, 1 - int(hien_tat_ca.get()), o_tim.get())
        da_hien[0] = cac_ho
        _lam_day(bang, [(d.ma_ho,
                         (d.thu_hang, '%s · %s' % (d.ma_ho, d.chu_ho), xep_hang.dia_chi_day_du(d),
                          _tinh_trang(d), d.ly_do, '%.1f giờ' % d.gio),
                         ('t%d' % d.trang_thai,))
                        for d in cac_ho])
        cho = nhan_tin.tin_chua_khop(cn)
        _lam_day(bang_tin, [(str(m.ma_tin),
                             (m.ma_tin, bao_cao.gio_ngay(m.thoi_diem), m.diem, m.sdt, rut_gon(m.noi_dung)),
                             ('t%d' % m.loai,))
                            for m in cho])
        _lam_day(bang_nhat_ky, [(str(i), dong, ()) for i, dong in enumerate(csdl.nhat_ky(cn, 300))])
        cac_ho_ct = cuu_tro.bang(cn, bay_gio, o_tim_ct.get())
        da_hien_ct[0] = cac_ho_ct
        _lam_day(bang_ct, [(d.ma_ho, (d.thu_hang, '%s · %s' % (d.ma_ho, d.chu_ho), d.dia_chi, d.ten_trang_thai,
                                      d.so_nguoi, _da_nhan(d), '%.1f giờ' % d.gio), ('t%d' % d.trang_thai,))
                           for d in cac_ho_ct])
        nhan_dem_ct.configure(text='Đang hiện %d hộ' % len(cac_ho_ct))
        cap_nhat_ct()
        cac_doi = doi_cuu_ho.danh_sach(cn)
        _lam_day(bang_doi, [(d.ten, (d.ten, d.sdt, d.phuong_tien, d.khu_vuc, '%d hộ' % d.dang_giu), ())
                            for d in sorted(cac_doi, key=lambda d: d.ten)])
        so_tay.tab(trang_doi, text='Đội cứu hộ (%d)' % len(cac_doi))
        so = [s for _, _, s in xep_hang.dem_trang_thai(cn)] + [len(cho)]
        ten = [t for _, t, _ in xep_hang.dem_trang_thai(cn)] + ['Tin chưa khớp']
        for nhan, s, t in zip(the_dem, so, ten):
            nhan.configure(text='%d\n%s' % (s, t))
        so_tay.tab(trang_cho, text='Tin chưa khớp (%d)' % len(cho))
        nhan_dot_lu.configure(text='· đợt lũ từ ' + bao_cao.gio_ngay(csdl.luc_bat_dau(cn)))
        nhan_gio.configure(text='cập nhật lúc %s' % bay_gio[11:16])
        nhan_dang_hien.configure(text='Đang hiện %d hộ' % len(cac_ho))
        cap_nhat_chi_tiet()

    def cap_nhat_chi_tiet(*_):
        chon = bang.selection()
        dong = list(compress(da_hien[0], [d.ma_ho in chon for d in da_hien[0]]))
        noi_dung = (lambda: CHI_TIET_TRONG,
                    lambda: mo_ta_ho(dong[0]),
                    lambda: ('Đã chọn %d hộ' % len(dong),
                             'Các nút bên dưới sẽ áp dụng cho tất cả hộ đang chọn.', '', '', ''),
                    )[min(len(dong), 2)]()
        for nhan, chu in zip(nhan_chi_tiet, noi_dung):
            nhan.configure(text=chu)
        nhan_tin_moi.configure(text=(_khong_co_chu, lambda: _mo_ta_tin_moi(dong[0].ma_ho),
                                     _khong_co_chu)[min(len(dong), 2)]())
        cap_nhat_doi(dong)

    def xem_tin_cua_ho(*_):
        """Bấm đúp vào một hộ: hộp đọc đủ mọi tin đã gắn (ô "Hộ đang chọn" chỉ có chỗ cho tin mới nhất)."""
        chon = bang.selection()
        dong = list(compress(da_hien[0], [d.ma_ho in chon for d in da_hien[0]]))
        (_khong_lam_gi, lambda: hop_thoai.showinfo('Tin của hộ %s' % dong[0].ma_ho, mo_ta_cac_tin(
            mo_ta_ho(dong[0]), nhan_tin.cac_tin_cua_ho(cn, dong[0].ma_ho))))[int(len(dong) == 1)]()

    def _mo_ta_tin_moi(ma_ho):
        luc, noi_dung = nhan_tin.tin_moi_nhat(cn, ma_ho)
        return ('Chưa có tin nào gắn với hộ này.',
                'Tin mới nhất %s: "%s"' % (bao_cao.gio_ngay(luc), rut_gon(' '.join(noi_dung.split()), 64)))[
            int(len(luc) > 0)]

    def cap_nhat_doi(dong_chon):
        """Xếp lại ô chọn đội theo khu vực đang khoanh: các hộ đang chọn, chưa chọn thì vùng đang tìm."""
        chon = tuple(bang.selection())
        ho_moi = int(chon != ho_chon_truoc[0])
        ho_chon_truoc[0] = chon
        vung = (((), da_hien[0])[int(len(o_tim.get().strip()) > 0)], dong_chon)[int(len(dong_chon) > 0)]
        cac_doi = doi_cuu_ho.danh_sach(cn, [(d.phuong_xa, d.thon) for d in vung])
        goi_y_doi[0] = cac_doi
        ten = [d.ten for d in cac_doi]
        cu = (ten + [doi_da_chon[0]]).index(doi_da_chon[0])
        # Giữ đội người trực đã bấm chọn; chọn hộ khác thì gợi ý lại từ đội đứng đầu.
        vi_tri = cu * int(cu < len(ten)) * (1 - ho_moi)
        o_doi.configure(values=[doi_cuu_ho.mo_ta(d) for d in cac_doi])
        (lambda: o_doi.set(''), lambda: o_doi.current(vi_tri))[int(len(cac_doi) > 0)]()
        chon_doi()

    def chon_doi(*_):
        i = o_doi.current()
        co = int(i >= 0)
        doi = (goi_y_doi[0] + [DOI_TRONG])[(len(goi_y_doi[0]), i)[co]]
        doi_da_chon[0] = doi.ten
        nhan_doi.configure(text=(CHUA_CO_DOI, mo_ta_doi(doi))[co])

    def cap_nhat_ct(*_):
        """Ô hộ đang chọn và ô chọn đội ở tab Cứu trợ. Món, số lượng, đội đã chọn được giữ khi tự làm mới."""
        chon = tuple(bang_ct.selection())
        dong = list(compress(da_hien_ct[0], [d.ma_ho in chon for d in da_hien_ct[0]]))
        noi_dung = (lambda: CT_TRONG,
                    lambda: mo_ta_ho_ct(dong[0], cuu_tro.da_nhan(cn, dong[0].ma_ho)),
                    lambda: ('Đã chọn %d hộ' % len(dong), 'Mỗi hộ được ghi một lần phát như nhau.', '', ''),
                    )[min(len(dong), 2)]()
        for nhan, chu in zip(nhan_ct, noi_dung):
            nhan.configure(text=chu)
        ho_moi = int(chon != ho_chon_truoc_ct[0])
        ho_chon_truoc_ct[0] = chon
        cac_doi = doi_cuu_ho.danh_sach(cn, [(d.phuong_xa, d.thon) for d in dong])
        ten = [d.ten for d in cac_doi] + [TU_DEN_NHAN]
        cu = (ten + [doi_chon_ct[0]]).index(doi_chon_ct[0])
        vi_tri = cu * int(cu < len(ten)) * (1 - ho_moi)
        ten_doi_ct[0] = ten
        o_doi_ct.configure(values=[doi_cuu_ho.mo_ta_ngan(d) for d in cac_doi] + [TU_DEN_NHAN])
        o_doi_ct.current(vi_tri)
        chon_doi_ct()

    def chon_doi_ct(*_):
        doi_chon_ct[0] = ten_doi_ct[0][max(o_doi_ct.current(), 0)]

    def ghi_cuu_tro():
        chon = bang_ct.selection()
        so = cuu_tro.doc_so_luong(o_so_luong.get())
        (_nhac_ct, _ghi_ct)[int(len(chon) > 0 and so > 0)](chon, so)

    def _nhac_ct(chon, so):
        nhan_kq_ct.configure(text=('Chọn ít nhất một hộ ở danh sách bên trái.',
                                   'Số lượng phải là số nguyên từ 1 đến 9999 (chỉ gõ chữ số). Chưa ghi gì.')
                             [int(len(chon) > 0)])

    def _ghi_ct(chon, so):
        ma_mon, ten_mon, don_vi = cuu_tro.DANH_MUC[o_mon.current()]
        bay_gio = dong_ho()
        for ma_ho in chon:
            cuu_tro.ghi(cn, ma_ho, ma_mon, so, doi_chon_ct[0], bay_gio)
        nhan_kq_ct.configure(text='Đã ghi: %s %d %s cho %s.' % (ten_mon, so, don_vi, ', '.join(chon)))
        lam_moi()

    def xuat_cuu_tro():
        duong_dan = chon_tep.asksaveasfilename(title='Lưu nhật ký phát đồ cứu trợ', defaultextension='.csv',
                                               filetypes=(('Tệp CSV', '*.csv'),))
        (_khong_lam_gi, _xuat_ct)[int(bool(duong_dan))](duong_dan)

    def _xuat_ct(duong_dan):
        so = cuu_tro.ghi_csv(cn, duong_dan)
        hop_thoai.showinfo('Xuất nhật ký cứu trợ', 'Đã lưu %d lần phát đồ của đợt lũ này vào %s' % (so, duong_dan))

    def xoa_tim_ct():
        o_tim_ct.delete(0, 'end')
        lam_moi()

    def tu_lam_moi():
        lam_moi()
        goc.after(60000, tu_lam_moi)

    def xoa_tim():
        o_tim.delete(0, 'end')
        lam_moi()

    def nhap_csv():
        duong_dan = chon_tep.askopenfilename(title='Chọn danh sách hộ (CSV)',
                                             filetypes=(('Tệp CSV', '*.csv'), ('Tất cả', '*.*')))
        (_khong_lam_gi, _nhap)[int(bool(duong_dan))](duong_dan)

    def _nhap(duong_dan):
        try:
            so, canh_bao = nhap_ds.nhap_tep_day_du(cn, duong_dan)
        except ValueError as loi:            # tệp không nhận ra dòng tiêu đề: không nhập gì, nói rõ lý do
            hop_thoai.showerror('Nhập danh sách', str(loi))
            return
        lam_moi()
        chu_y = ''.join(compress(('\n\nCHÚ Ý:\n- ' + '\n- '.join(canh_bao),), (len(canh_bao) > 0,)))
        hop_thoai.showinfo('Nhập danh sách', 'Đã nhập %d hộ từ %s%s' % (so, duong_dan, chu_y))

    def bat_dau():
        # Đặt lại cả danh sách nên phải hỏi, nút mặc định là "Không". Không hỏi tên xã/phường: dữ liệu có thể
        # gồm nhiều phường (bản đồ hành chính mới), phường/xã đã nằm trong địa chỉ của từng hộ.
        dong_y = hop_thoai.askyesno('Bắt đầu đợt lũ mới',
                                    'Mọi hộ sẽ về "Chưa có tin", bỏ đội đã giao; đồng hồ im lặng và số lần nhận '
                                    'đồ cứu trợ tính lại từ bây giờ.\nNhật ký cũ vẫn được giữ.\n\n'
                                    'Bắt đầu đợt lũ mới?', icon='warning', default='no', parent=goc)
        (_khong_lam_gi, _bat_dau)[int(bool(dong_y))]()

    def _bat_dau():
        csdl.bat_dau_dot_lu(cn, dong_ho())
        lam_moi()

    def ghi_nhan(loai):
        noi_dung = o_tin.get('1.0', 'end').strip()
        (_tin_rong, _xem_roi_ghi)[int(len(noi_dung) > 0)](noi_dung, loai)

    def _tin_rong(*_):
        nhan_ket_qua.configure(text='Chưa có nội dung. Dán tin vào ô trên rồi bấm lại.')

    def _xem_roi_ghi(noi_dung, loai):
        # Tin có dấu hiệu nguy hiểm tức thời (nước tới cổ, bất tỉnh...) mà sắp ghi là "An toàn" hay "Kẹt":
        # hỏi lại, nút mặc định là "Không". Bấm nhầm thì hộ bị xếp xuống thấp, nên phải chắc mới ghi.
        can_hoi = int(tach_tin.phan_tich(noi_dung).nguy_hiem > 0 and loai != tt.CAN_CUU)
        dong_y = (lambda: True,
                  lambda: hop_thoai.askyesno('Tin có dấu hiệu nguy hiểm',
                                             HOI_GHI_THAP % (rut_gon(noi_dung, 160), tt.ten(loai)),
                                             icon='warning', default='no'))[can_hoi]()
        (_chua_ghi, _ghi)[int(bool(dong_y))](noi_dung, loai)

    def _chua_ghi(*_):
        nhan_ket_qua.configure(text=CHUA_GHI)

    def _ghi(noi_dung, loai):
        ma_tin, khop, kq = nhan_tin.ghi_nhan_tin(cn, noi_dung, loai, dong_ho())
        cho = nhan_tin.ho_can_xac_nhan(cn, ma_tin)
        dong_y = [bool(_hoi_xac_nhan(ma_tin, loai, h)) for h in cho]
        them = tuple(compress([h[0] for h in cho], dong_y))
        for ma_ho in them:
            nhan_tin.gan_tin_vao_ho(cn, ma_tin, ma_ho, dong_ho())
        nhan_ket_qua.configure(text=mo_ta_ket_qua(ma_tin, khop + them, kq, len(cho) - len(them)))
        o_tin.delete('1.0', 'end')
        lam_moi()

    def _hoi_xac_nhan(ma_tin, loai, ho):
        ma_ho, chu_ho, dia_chi, sdt, sdt_phu, chinh = ho
        cach = ('số phụ (người thân) của hộ', 'số chính của hộ')[chinh]
        return hop_thoai.askyesno('Xác nhận hộ', HOI_XAC_NHAN % (
            ma_tin, tt.ten(loai), cach, ma_ho, chu_ho, dia_chi or 'chưa có địa chỉ', sdt or '-', sdt_phu or '-',
            tt.ten(loai)), icon='warning', default='no', parent=goc)

    def ghi_nhan_can_cuu():
        ghi_nhan(tt.CAN_CUU)

    def ghi_nhan_an_toan():
        ghi_nhan(tt.AN_TOAN)

    def ghi_nhan_ket():
        ghi_nhan(tt.KET)

    def doi_trang_thai(den):
        bay_gio = dong_ho()
        chon = bang.selection()
        doi_duoc = [tt.chuyen(cn, ma_ho, den, bay_gio, 'thao tác tay') for ma_ho in chon]
        lam_moi()
        _bao_khong_doi(chon, doi_duoc, 'sang "%s"' % tt.ten(den))

    def _bao_khong_doi(chon, doi_duoc, viec):
        # Hộ có bước chuyển không hợp lệ bị bỏ qua: nói rõ, để người trực không tưởng mọi hộ đã được cập nhật.
        khong = list(compress(chon, [so == 0 for so in doi_duoc]))
        (_khong_lam_gi, hop_thoai.showinfo)[int(len(khong) > 0)](
            'Có hộ không đổi được', KHONG_DOI_DUOC % (len(khong), viec, ', '.join(khong[:15])))

    def giao_doi():
        i = o_doi.current()
        (_nhac_chua_co_doi, _giao)[int(i >= 0)](i)

    def _giao(i):
        bay_gio = dong_ho()
        ten = goi_y_doi[0][i].ten
        chon = bang.selection()
        doi_duoc = [tt.giao_doi(cn, ma_ho, ten, bay_gio) for ma_ho in chon]
        lam_moi()
        _bao_khong_doi(chon, doi_duoc, 'cho %s' % ten)

    def _nhac_chua_co_doi(*_):
        hop_thoai.showinfo('Giao đội', 'Chưa có đội nào để chọn.\n\nVào Tệp > Nhập danh sách đội cứu hộ (CSV)…, '
                                       'hoặc Tệp > Thêm một đội… cho đội mới tới tăng cường.')

    def nhap_doi():
        duong_dan = chon_tep.askopenfilename(title='Chọn danh sách đội cứu hộ (CSV)',
                                             filetypes=(('Tệp CSV', '*.csv'), ('Tất cả', '*.*')))
        (_khong_lam_gi, _nhap_doi)[int(bool(duong_dan))](duong_dan)

    def _nhap_doi(duong_dan):
        so = doi_cuu_ho.nhap_tep_doi(cn, duong_dan)
        lam_moi()
        hop_thoai.showinfo('Nhập danh sách đội', 'Đã nhập %d đội từ %s.\nDanh sách đội cũ (nếu có) đã được thay; '
                                                 'hộ đã giao đội vẫn giữ tên đội đã giao.' % (so, duong_dan))

    def them_doi():
        ten = hop_nhap.askstring('Thêm đội cứu hộ', 'Tên đội (ví dụ: Đội bộ đội tăng cường):', parent=goc)
        (_khong_lam_gi, _hoi_khu_vuc)[int(len((ten or '').strip()) > 0)](ten)

    def _hoi_khu_vuc(ten):
        khu_vuc = hop_nhap.askstring('Thêm đội cứu hộ', 'Đội phụ trách phường/xã nào? Nhiều nơi thì cách nhau bằng '
                                     'dấu chấm phẩy.\nĐể trống nếu đội đi mọi nơi.', parent=goc)
        (_khong_lam_gi, lambda: _them(ten.strip(), khu_vuc))[int(khu_vuc is not None)]()

    def _them(ten, khu_vuc):
        doi_cuu_ho.them_doi(cn, ten, khu_vuc)
        lam_moi()

    def cach_dung():
        hop_thoai.showinfo('Cách dùng', '\n\n'.join('• ' + dong for dong in CACH_DUNG))

    def gan_tin():
        du = int(len(bang_tin.selection()) == 1 and len(bang.selection()) == 1)
        (_nhac_chon, _hoi_gan)[du]()

    def _nhac_chon():
        hop_thoai.showinfo('Gắn tin vào hộ',
                           'Chọn 1 tin ở tab này và 1 hộ ở tab "Danh sách ưu tiên" (mỗi bên đúng một; bật "Hiện cả '
                           'hộ an toàn / đã cứu" nếu hộ đó đang ẩn), rồi bấm lại.')

    def _hoi_gan():
        # Hộ được chọn ở tab khác, người trực không nhìn thấy lúc bấm: nêu rõ hộ nào, chuyển sang trạng thái gì.
        ma_tin = int(bang_tin.selection()[0])
        ma_ho, chu_ho, dia_chi, sdt = nhan_tin.thong_tin_ho(cn, bang.selection()[0])
        dong_y = hop_thoai.askyesno('Gắn tin vào hộ', HOI_GAN % (
            ma_tin, ma_ho, chu_ho, dia_chi or 'chưa có địa chỉ', sdt or '-', tt.ten(nhan_tin.loai_tin(cn, ma_tin))),
            icon='warning', default='no', parent=goc)
        (_khong_lam_gi, _gan)[int(bool(dong_y))](ma_tin, ma_ho)

    def _gan(ma_tin, ma_ho):
        nhan_tin.gan_tin_vao_ho(cn, ma_tin, ma_ho, dong_ho())
        lam_moi()

    def tao_ho():
        nhan_tin.tao_ho_tu_cac_tin(cn, [int(m) for m in bang_tin.selection()], dong_ho())
        lam_moi()

    def bo_qua_tin():
        chon = [int(m) for m in bang_tin.selection()]
        (_khong_lam_gi, _hoi_bo_qua)[int(len(chon) > 0)](chon)

    def _hoi_bo_qua(chon):
        nguy = nhan_tin.co_tin_nguy_cap(cn, chon)
        canh_bao = ''.join(compress((CANH_BAO_BO_QUA % nguy,), (nguy > 0,)))
        dong_y = hop_thoai.askyesno('Bỏ qua tin', HOI_BO_QUA % len(chon) + canh_bao, icon='warning',
                                    default='no', parent=goc)
        (_khong_lam_gi, _bo_qua)[int(bool(dong_y))](chon)

    def _bo_qua(chon):
        for ma_tin in chon:
            nhan_tin.danh_dau_da_xu_ly(cn, ma_tin, 'bỏ qua: trùng / tin giả / đã xử lý')
        lam_moi()

    def copy_bao_cao():
        goc.clipboard_clear()
        goc.clipboard_append(bao_cao.van_ban(cn, dong_ho(), 10, o_tim.get()))
        hop_thoai.showinfo('Đã copy báo cáo', 'Mở nhóm Zalo điều hành và dán (Ctrl+V).')

    def xuat_csv():
        duong_dan = chon_tep.asksaveasfilename(title='Lưu danh sách ưu tiên', defaultextension='.csv',
                                               filetypes=(('Tệp CSV', '*.csv'),))
        (_khong_lam_gi, _xuat)[int(bool(duong_dan))](duong_dan)

    def _xuat(duong_dan):
        so = bao_cao.ghi_csv(cn, dong_ho(), duong_dan, o_tim.get())
        hop_thoai.showinfo('Xuất danh sách', 'Đã lưu %d hộ vào %s' % (so, duong_dan))

    # ---------- Menu Tệp: việc ít dùng ----------
    thanh_menu = tk.Menu(goc)
    menu_tep = tk.Menu(thanh_menu, tearoff=0)
    menu_tep.add_command(label='Nhập danh sách hộ (CSV)…', command=nhap_csv)
    menu_tep.add_command(label='Nhập danh sách đội cứu hộ (CSV)…', command=nhap_doi)
    menu_tep.add_command(label='Thêm một đội…', command=them_doi)
    menu_tep.add_command(label='Xuất danh sách đang hiện (CSV)…', command=xuat_csv)
    menu_tep.add_command(label='Xuất nhật ký cứu trợ (CSV)…', command=xuat_cuu_tro)
    menu_tep.add_separator()
    menu_tep.add_command(label='Bắt đầu đợt lũ mới…', command=bat_dau)
    menu_tep.add_separator()
    menu_tep.add_command(label='Thoát', command=goc.destroy)
    thanh_menu.add_cascade(label='Tệp', menu=menu_tep)
    menu_giup = tk.Menu(thanh_menu, tearoff=0)
    menu_giup.add_command(label='Cách dùng', command=cach_dung)
    thanh_menu.add_cascade(label='Trợ giúp', menu=menu_giup)
    goc.configure(menu=thanh_menu)

    # ---------- Thanh trên: giờ bắt đầu đợt lũ, giờ cập nhật, Copy báo cáo; hàng thẻ đếm ----------
    tren = ttk.Frame(goc, padding=(16, 12, 16, 4))
    tren.pack(fill='x')
    ttk.Label(tren, text='KHÔNG BỎ SÓT', style='TieuDe.TLabel').pack(side='left')
    nhan_dot_lu = ttk.Label(tren, text='', style='TieuDe.TLabel')
    nhan_dot_lu.pack(side='left', padx=(8, 0))
    _nut(ttk, tren, 'Copy báo cáo (dán Zalo)', copy_bao_cao, 'Chinh.TButton', 'right')
    nhan_gio = ttk.Label(tren, text='', style='Mo.TLabel')
    nhan_gio.pack(side='right', padx=12)

    hang_the = ttk.Frame(goc, padding=(16, 6, 16, 8))
    hang_the.pack(fill='x')
    # Số ở trên, tên ở dưới: thẻ hẹp lại, 7 thẻ vẫn vừa màn hình 1024 điểm ảnh dù số hộ có 3–4 chữ số.
    the_dem = [ttk.Label(hang_the, text='', style='The%d.TLabel' % i, justify='center', anchor='center')
               for i in range(len(MAU_THE))]
    for nhan in the_dem:
        nhan.pack(side='left', padx=(0, 8))

    so_tay = ttk.Notebook(goc)
    so_tay.pack(fill='both', expand=True, padx=16, pady=(0, 14))

    # ---------- Tab 1: trái = nhận tin + tìm vùng + danh sách; phải = hộ đang chọn ----------
    trang_chinh = ttk.Frame(so_tay, padding=10)
    so_tay.add(trang_chinh, text='Danh sách ưu tiên')

    cot_phai = ttk.Frame(trang_chinh, width=390)
    cot_phai.pack(side='right', fill='y', padx=(12, 0))
    cot_phai.pack_propagate(False)
    cot_trai = ttk.Frame(trang_chinh)
    cot_trai.pack(side='left', fill='both', expand=True)

    khung_tin = ttk.LabelFrame(cot_trai, text='NHẬN TIN MỚI – dán tin Zalo/Facebook hoặc ghi chép cuộc gọi',
                               padding=(10, 6, 10, 8))
    khung_tin.pack(fill='x', pady=(0, 8))
    cot_ghi = ttk.Frame(khung_tin)
    cot_ghi.pack(side='right', fill='y', padx=(8, 0))
    ttk.Button(cot_ghi, text='Ghi: CẦN CỨU', command=ghi_nhan_can_cuu, style='Do.TButton').pack(fill='x')
    ttk.Button(cot_ghi, text='Ghi: KẸT, TẠM AN TOÀN', command=ghi_nhan_ket,
               style='Cam.TButton').pack(fill='x', pady=(6, 0))
    ttk.Button(cot_ghi, text='Ghi: BÁO AN TOÀN', command=ghi_nhan_an_toan,
               style='Xanh.TButton').pack(fill='x', pady=(6, 0))
    # Dòng kết quả rộng bằng ô nhập (cửa sổ rộng `rong` trừ cột phải, lề và cột nút).
    nhan_ket_qua = ttk.Label(khung_tin, text=GOI_Y_TIN, style='Mo.TLabel', wraplength=rong - 710,
                             justify='left')
    nhan_ket_qua.pack(side='bottom', anchor='w', pady=(4, 0))
    o_tin = tk.Text(khung_tin, height=3, wrap='word', font=(PHONG, 11), relief='solid', borderwidth=1)
    o_tin.pack(side='left', fill='both', expand=True)

    hang_tim = ttk.Frame(cot_trai)
    hang_tim.pack(fill='x', pady=(0, 6))
    ttk.Label(hang_tim, text='Tìm vùng:').pack(side='left')
    o_tim = ttk.Entry(hang_tim, width=20, font=(PHONG, 11))
    o_tim.pack(side='left', padx=6)
    o_tim.bind('<KeyRelease>', lambda _su_kien: lam_moi())
    _nut(ttk, hang_tim, 'Xoá', xoa_tim)
    nhan_dang_hien = ttk.Label(hang_tim, text='', style='Mo.TLabel')
    nhan_dang_hien.pack(side='left', padx=8)
    # Xếp dòng dưới cùng trước bảng để nó không bị bảng đẩy mất khi màn hình thấp.
    hang_duoi = ttk.Frame(cot_trai)
    hang_duoi.pack(side='bottom', fill='x', pady=(6, 0))
    ttk.Checkbutton(hang_duoi, text='Hiện cả hộ an toàn / đã cứu', variable=hien_tat_ca,
                    command=lam_moi).pack(side='left')
    bang = _tao_bang(ttk, cot_trai, COT_BANG, TIEU_DE_BANG, RONG_BANG, GIAN_BANG, 10)
    bang.bind('<<TreeviewSelect>>', cap_nhat_chi_tiet)
    bang.bind('<Double-1>', xem_tin_cua_ho)

    # Khung không có tiêu đề: tên hộ in đậm ở dòng đầu đã đủ rõ, tiết kiệm một dòng cho tin mới nhất.
    khung_ho = ttk.LabelFrame(cot_phai, text='', padding=(12, 8, 12, 6))
    khung_ho.pack(fill='x')
    # Nút và ô chọn đội xếp TỪ DƯỚI LÊN trước, chữ xếp sau: màn hình thấp (1280x720 khi phóng chữ 150%)
    # thì dòng chữ cuối bị cắt bớt, các nút luôn hiện đủ. Mỗi hàng hai nút: nút ttk có bề rộng tối thiểu.
    hang_giao = ttk.Frame(khung_ho)
    hang_giao.pack(side='bottom', fill='x')
    _nut(ttk, hang_giao, 'Giao cho đội này', giao_doi)
    nhan_doi = ttk.Label(hang_giao, text='', style='Mo.TLabel', wraplength=200, justify='left')
    nhan_doi.pack(side='left', padx=(4, 0))
    # Giao đội: bấm chọn đội trong danh sách (không phải gõ tên). Đội phụ trách khu vực đang khoanh đứng đầu.
    o_doi = ttk.Combobox(khung_ho, state='readonly', font=(PHONG, 11), height=12)
    o_doi.pack(side='bottom', fill='x', padx=3, pady=(4, 0))
    o_doi.bind('<<ComboboxSelected>>', chon_doi)
    hang_nut_2 = ttk.Frame(khung_ho)
    hang_nut_2.pack(side='bottom', fill='x')
    _nut(ttk, hang_nut_2, 'An toàn', lambda: doi_trang_thai(tt.AN_TOAN), 'Xanh.TButton')
    _nut(ttk, hang_nut_2, 'Đã cứu', lambda: doi_trang_thai(tt.DA_CUU))
    hang_nut = ttk.Frame(khung_ho)
    hang_nut.pack(side='bottom', fill='x')
    _nut(ttk, hang_nut, 'Cần cứu', lambda: doi_trang_thai(tt.CAN_CUU), 'Do.TButton')
    _nut(ttk, hang_nut, 'Kẹt, tạm an toàn', lambda: doi_trang_thai(tt.KET), 'Cam.TButton')
    nhan_ten = ttk.Label(khung_ho, text='', style='Ten.TLabel', wraplength=350)
    nhan_ten.pack(anchor='w')
    nhan_dia_chi = ttk.Label(khung_ho, text='', wraplength=350, justify='left')
    nhan_dia_chi.pack(anchor='w', pady=(2, 0))
    nhan_sdt = ttk.Label(khung_ho, text='', style='Sdt.TLabel')
    nhan_sdt.pack(anchor='w', pady=(2, 0))
    # Tin mới nhất xếp ngay sau SĐT: phần chỉ ô này có (tên, địa chỉ, SĐT, tin) được chỗ trước. Lý do và tình trạng
    # đã có ở hàng đang chọn trong bảng, nên xếp sau: màn hình thấp thì chúng bị cắt bớt từ dòng dưới (anchor nw).
    nhan_tin_moi = ttk.Label(khung_ho, text='', style='Mo.TLabel', wraplength=350, justify='left')
    nhan_tin_moi.pack(anchor='w', pady=(2, 0))
    nhan_nguoi = ttk.Label(khung_ho, text='', wraplength=350, justify='left', anchor='nw')
    nhan_nguoi.pack(anchor='w', pady=(2, 0))
    nhan_tt = ttk.Label(khung_ho, text='', style='Mo.TLabel', wraplength=350, justify='left', anchor='nw')
    nhan_tt.pack(anchor='w', pady=(2, 2))
    nhan_chi_tiet = (nhan_ten, nhan_dia_chi, nhan_sdt, nhan_nguoi, nhan_tt)

    # ---------- Tab 2: Tin chưa khớp ----------
    trang_cho = ttk.Frame(so_tay, padding=10)
    so_tay.add(trang_cho, text='Tin chưa khớp (0)')
    cot_nut_cho = ttk.Frame(trang_cho, width=300)
    cot_nut_cho.pack(side='right', fill='y', padx=(12, 0))
    cot_nut_cho.pack_propagate(False)
    ttk.Label(cot_nut_cho, text='Tin không tìm được hộ theo số điện thoại. Gọi lại xác minh, rồi:',
              wraplength=280, justify='left').pack(anchor='w', pady=(0, 8))
    for chu, lenh in (('Gắn vào hộ đang chọn', gan_tin), ('Tạo hộ mới (người ngoài danh sách)', tao_ho),
                      ('Bỏ qua (trùng / tin giả)', bo_qua_tin)):
        ttk.Button(cot_nut_cho, text=chu, command=lenh).pack(fill='x', pady=3)
    ttk.Label(cot_nut_cho, text='"Hộ đang chọn" là hộ bạn chọn ở tab Danh sách ưu tiên.', style='Mo.TLabel',
              wraplength=280, justify='left').pack(anchor='w', pady=(8, 0))
    bang_tin = _tao_bang(ttk, trang_cho, COT_TIN, TIEU_DE_TIN, RONG_TIN, GIAN_TIN, 10)

    # ---------- Tab 3: Cứu trợ ----------
    trang_ct = ttk.Frame(so_tay, padding=10)
    so_tay.add(trang_ct, text='Cứu trợ')
    cot_phai_ct = ttk.Frame(trang_ct, width=390)
    cot_phai_ct.pack(side='right', fill='y', padx=(12, 0))
    cot_phai_ct.pack_propagate(False)
    cot_trai_ct = ttk.Frame(trang_ct)
    cot_trai_ct.pack(side='left', fill='both', expand=True)
    ttk.Label(cot_trai_ct, text=GHI_CHU_CT, style='Mo.TLabel', wraplength=rong - 520,
              justify='left').pack(anchor='w', pady=(0, 6))
    hang_tim_ct = ttk.Frame(cot_trai_ct)
    hang_tim_ct.pack(fill='x', pady=(0, 6))
    ttk.Label(hang_tim_ct, text='Tìm vùng:').pack(side='left')
    o_tim_ct = ttk.Entry(hang_tim_ct, width=20, font=(PHONG, 11))
    o_tim_ct.pack(side='left', padx=6)
    o_tim_ct.bind('<KeyRelease>', lambda _su_kien: lam_moi())
    _nut(ttk, hang_tim_ct, 'Xoá', xoa_tim_ct)
    nhan_dem_ct = ttk.Label(hang_tim_ct, text='', style='Mo.TLabel')
    nhan_dem_ct.pack(side='left', padx=8)
    bang_ct = _tao_bang(ttk, cot_trai_ct, COT_CT, TIEU_DE_CT, RONG_CT, GIAN_CT, 10)
    bang_ct.bind('<<TreeviewSelect>>', cap_nhat_ct)

    khung_ct = ttk.LabelFrame(cot_phai_ct, text='HỘ ĐANG CHỌN', padding=(12, 8, 12, 8))
    khung_ct.pack(fill='x')
    # Phần ghi đồ đã phát xếp từ dưới lên trước, để màn hình thấp chỉ cắt bớt chữ, không mất nút.
    hang_ghi_ct = ttk.Frame(khung_ct)
    hang_ghi_ct.pack(side='bottom', fill='x')
    _nut(ttk, hang_ghi_ct, 'Ghi đã phát', ghi_cuu_tro, 'Chinh.TButton')
    nhan_kq_ct = ttk.Label(hang_ghi_ct, text='', style='Mo.TLabel', wraplength=200, justify='left')
    nhan_kq_ct.pack(side='left', padx=(4, 0))
    hang_doi_ct = ttk.Frame(khung_ct)
    hang_doi_ct.pack(side='bottom', fill='x', pady=(4, 2))
    ttk.Label(hang_doi_ct, text='Đội', width=4).pack(side='left', padx=(3, 0))
    o_doi_ct = ttk.Combobox(hang_doi_ct, state='readonly', font=(PHONG, 11), height=12)
    o_doi_ct.pack(side='left', fill='x', expand=True, padx=3)
    o_doi_ct.bind('<<ComboboxSelected>>', chon_doi_ct)
    hang_mon = ttk.Frame(khung_ct)
    hang_mon.pack(side='bottom', fill='x', pady=(8, 0))
    ttk.Label(hang_mon, text='Phát', width=4).pack(side='left', padx=(3, 0))
    o_so_luong = ttk.Spinbox(hang_mon, from_=1, to=999, width=4, font=(PHONG, 11))
    o_so_luong.pack(side='right', padx=3)
    o_so_luong.insert(0, '1')
    o_mon = ttk.Combobox(hang_mon, state='readonly', font=(PHONG, 11), height=10,
                         values=['%s (%s)' % (ten, don_vi) for _, ten, don_vi in cuu_tro.DANH_MUC])
    o_mon.pack(side='left', fill='x', expand=True, padx=3)
    o_mon.current(0)
    nhan_ct = (ttk.Label(khung_ct, text='', style='Ten.TLabel', wraplength=350),
               ttk.Label(khung_ct, text='', wraplength=350, justify='left'),
               ttk.Label(khung_ct, text='', style='Mo.TLabel', wraplength=350, justify='left'),
               ttk.Label(khung_ct, text='', wraplength=350, justify='left'))
    for nhan in nhan_ct:
        nhan.pack(anchor='w', pady=(2, 0))

    # ---------- Tab 4: Đội cứu hộ ----------
    trang_doi = ttk.Frame(so_tay, padding=10)
    so_tay.add(trang_doi, text='Đội cứu hộ (0)')
    ttk.Label(trang_doi, text='Nhập ở Tệp > Nhập danh sách đội cứu hộ (CSV)…  "Đang giữ" là số hộ đang giao cho '
                              'đội mà chưa xong.', style='Mo.TLabel').pack(anchor='w', pady=(0, 6))
    bang_doi = _tao_bang(ttk, trang_doi, COT_DOI, TIEU_DE_DOI, RONG_DOI, GIAN_DOI, 10)

    # ---------- Tab 5: Nhật ký ----------
    trang_nk = ttk.Frame(so_tay, padding=10)
    so_tay.add(trang_nk, text='Nhật ký')
    ttk.Label(trang_nk, text='Mọi thay đổi trạng thái đều được ghi lại (300 dòng mới nhất).',
              style='Mo.TLabel').pack(anchor='w', pady=(0, 6))
    bang_nhat_ky = _tao_bang(ttk, trang_nk, COT_NK, TIEU_DE_NK, RONG_NK, GIAN_NK, 10)

    lam_moi()
    goc.after(60000, tu_lam_moi)
    return UngDung(goc, so_tay, trang_cho, nhan_dot_lu, the_dem, o_tim, hien_tat_ca, bang, nhan_ten, o_doi,
                   nhan_doi, trang_doi, bang_doi,
                   o_tin, nhan_ket_qua, bang_tin, bang_nhat_ky, lam_moi, xoa_tim, nhap_csv, bat_dau,
                   ghi_nhan_can_cuu, ghi_nhan_an_toan, ghi_nhan_ket, doi_trang_thai, giao_doi, gan_tin, tao_ho,
                   bo_qua_tin, copy_bao_cao, xuat_csv, nhap_doi, them_doi, cach_dung,
                   trang_ct, bang_ct, o_tim_ct, nhan_ct, o_mon, o_so_luong, o_doi_ct, nhan_kq_ct, ghi_cuu_tro,
                   xuat_cuu_tro, nhan_tin_moi, xem_tin_cua_ho)
