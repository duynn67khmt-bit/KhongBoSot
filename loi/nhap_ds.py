"""Nhập danh sách hộ từ tệp CSV (xuất từ Excel).

Cột được nhận theo TÊN ở dòng tiêu đề (có dấu hay không dấu, thứ tự nào cũng được),
nên dùng được file sẵn có của xã. Dòng tiêu đề được tìm trong 10 dòng đầu (file của xã hay có dòng tên bảng
phía trên). Cột nào không có trong bảng COT (ví dụ số CCCD, ngày sinh) thì bị bỏ qua, không nạp vào phần mềm:
cứu hộ không cần đến chúng. Không có dòng tiêu đề thì đọc theo thứ tự mặc định của bảng COT; nhưng nếu dòng đầu
không có chữ số nào (một dòng tiêu đề lạ) thì báo lỗi chứ không đoán theo vị trí cột.

Dấu tách: phẩy, chấm phẩy (Excel tiếng Việt) hay tab (Excel "Unicode Text", UTF-16). Ô số điện thoại chỉ giữ số
điện thoại hợp lệ: cụm chữ số khác (số CCCD...) không bao giờ được lưu. Ô người già / liệt... đánh "x" hay "Có"
được tính là có.

Dòng thiếu mã hộ được đặt mã "TU-" + số điện thoại (không có số thì theo tên), nên nhập lại tệp lần sau vẫn ra
đúng mã đó. Hai dòng cùng mã thì mọi dòng mang mã đó được đặt mã riêng theo số điện thoại ("H002#0120000201"),
không theo thứ tự dòng: nhập lại tệp đã sắp xếp khác, trạng thái không nhảy sang người khác.
Mọi điều bất thường được trả về để người trực đọc (doc_csv_day_du), không im lặng.
"""
import csv
import io
import re
import unicodedata
from itertools import compress, groupby, islice

from loi import csdl
from loi.tach_tin import bo_dau, chuan_hoa_sdt

# (tên trường, các tên cột được chấp nhận sau khi chuẩn hoá). Thứ tự = thứ tự mặc định.
COT = (
    ('ma_ho', ('ma_ho', 'ma_so_ho', 'ma')),
    ('chu_ho', ('chu_ho', 'ho_ten', 'ho_va_ten', 'ho_ten_chu_ho', 'ten_chu_ho')),
    ('sdt', ('sdt', 'so_dien_thoai', 'dien_thoai', 'dt', 'sdt_chinh')),
    ('sdt_phu', ('sdt_phu', 'so_dien_thoai_phu', 'dien_thoai_phu', 'sdt_nguoi_than')),
    ('dia_chi', ('dia_chi', 'so_nha', 'dia_chi_nha', 'noi_o')),
    ('thon', ('thon', 'thon_to', 'to', 'to_dan_pho', 'khu_pho', 'thon_xom', 'xom')),
    ('so_nguoi', ('so_nguoi', 'so_nhan_khau', 'nhan_khau', 'so_khau')),
    ('nguoi_gia', ('nguoi_gia', 'so_nguoi_gia', 'nguoi_cao_tuoi')),
    ('tre_nho', ('tre_nho', 'so_tre_nho', 'tre_em')),
    ('ba_bau', ('ba_bau', 'so_ba_bau', 'phu_nu_mang_thai')),
    ('liet_giuong', ('liet_giuong', 'liet', 'khuyet_tat', 'nguoi_khuyet_tat', 'benh_nang',
                     'liet_khuyet_tat_benh_nang')),
    ('song_mot_minh', ('song_mot_minh', 'o_mot_minh', 'neo_don')),
    ('loai_vung', ('loai_vung', 'vung', 'khu_vuc')),
    ('muc_vung', ('muc_vung', 'muc_nguy_co', 'muc_nguy_co_1_3', 'muc_do_nguy_co')),
    # Thêm sau cùng để tệp cũ không có dòng tiêu đề (đọc theo thứ tự) vẫn đúng các cột trước.
    ('phuong_xa', ('phuong_xa', 'phuong', 'xa', 'xa_phuong', 'phuong_xa_moi', 'xa_phuong_moi',
                   'phuong_xa_dac_khu')),
)


SO_DONG_TIM_TIEU_DE = 10
CAC_DAU_TACH = (',', ';', '\t')
# Ô đánh dấu trong cột người già / trẻ nhỏ / bà bầu / liệt / ở một mình.
DANH_DAU_CO = ('x', 'co', 'c', 'yes', 'y', 'v', 'true', 'dung', '+', '\u2713', '\u2714', '\u2611')
DANH_DAU_KHONG = ('0', 'khong', 'k', 'ko', 'no', 'n', '-', 'false', 'sai')
MUC_BANG_CHU = (('thap', 1), ('trung binh', 2), ('tb', 2), ('vua', 2), ('cao', 3), ('rat cao', 3))


def ten_cot(chuoi):
    """'Số nhân khẩu' -> 'so_nhan_khau', 'Thôn/Tổ' -> 'thon_to'."""
    return re.sub(r'[^a-z0-9]+', '_', bo_dau(chuoi.strip())).strip('_')


def so(chuoi):
    """Số trong một ô: '2 người' -> 2, '' -> 0; ô đánh dấu 'x' / 'Có' -> 1; khoảng '2-3' -> 3 (lấy số lớn: tính dư
    người an toàn hơn tính thiếu); '2,5' -> 2. Trước 17/12/2026 mọi chữ số bị nối lại ('2-3' thành 23) còn
    'x' / 'Có' thành 0, làm hộ có người già, người liệt mất điểm ưu tiên mà không ai biết."""
    cac_so = [int(float(s.replace(',', '.'))) for s in re.findall(r'\d+(?:[.,]\d+)?', chuoi)]
    return max(cac_so + [int(bo_dau(chuoi.strip()) in DANH_DAU_CO)])


def muc(chuoi):
    """Mức nguy cơ 1-3: số, hoặc chữ 'thấp' / 'trung bình' / 'cao'."""
    chu = bo_dau(chuoi.strip())
    theo_chu = list(compress([m for _, m in MUC_BANG_CHU], [ten == chu for ten, _ in MUC_BANG_CHU]))
    return min(max(max([so(chuoi)] + theo_chu), 1), 3)


def _them_so_0(chu_so):
    """Excel hay bỏ số 0 đầu của ô kiểu số: di động 9 số '905123456' -> '0905123456', máy bàn 10 số
    '2583822123' -> '02583822123'."""
    can = int((len(chu_so) == 9 and chu_so[:1] in ('3', '5', '7', '8', '9'))
              or (len(chu_so) == 10 and chu_so[:1] == '2'))
    return ('', '0')[can] + chu_so


def cac_sdt(o):
    """Các số điện thoại hợp lệ trong một ô, theo thứ tự: '0905 123 456 / 0905 777 888' -> hai số.
    Cụm chữ số không phải số điện thoại (số CCCD 12 chữ số, ngày sinh...) bị bỏ: không bao giờ lưu."""
    phan = re.split(r'[/;,|]|\s[-\u2013]\s|\bho\u1eb7c\b|\bhoac\b', o)
    so_dt = [_them_so_0(chuan_hoa_sdt(p)) for p in phan]
    return tuple(compress(so_dt, [re.fullmatch(r'0\d{9,10}', d) is not None for d in so_dt]))


def _gon(chuoi):
    """Gộp khoảng trắng, kể cả xuống dòng trong ô (một hộ phải nằm trên đúng một dòng báo cáo Zalo)."""
    return ' '.join(chuoi.split())


def vi_tri_theo_tieu_de(tieu_de, cot=COT):
    """Vị trí cột của từng trường. Không tìm thấy thì trả về len(tieu_de) (một ô trống)."""
    return tuple(min((tieu_de + [ten]).index(ten) for ten in dong_nghia) for _, dong_nghia in cot)


def ma_tu_danh(o):
    """Mã cho dòng thiếu mã hộ: 'TU-' + số điện thoại hợp lệ, không có thì 'TU-' + tên không dấu."""
    return 'TU-' + ((cac_sdt(o[2]) + ('',))[0] or ten_cot(o[1]))


def chuan_hoa_hang(o):
    """o: 15 ô đã xếp theo COT. Thiếu mã hộ thì tự đặt mã (ma_tu_danh). Ô SĐT có hai số thì số thứ hai làm SĐT phụ
    (nếu cột SĐT phụ trống)."""
    so_chinh, so_phu = cac_sdt(o[2]), cac_sdt(o[3])
    return (o[0] or ma_tu_danh(o), _gon(o[1]), (so_chinh + ('',))[0], (so_phu + so_chinh[1:] + ('',))[0],
            _gon(o[4]), _gon(o[5]), so(o[6]), so(o[7]), so(o[8]), so(o[9]), so(o[10]), min(so(o[11]), 1),
            _gon(o[12]), muc(o[13]), _gon(o[14]))


def giai_ma(du_lieu):
    """Bytes của tệp → chuỗi (dạng chữ dựng sẵn NFC). Có dấu BOM của UTF-16 (Excel "Unicode Text") thì đọc UTF-16.
    'CSV UTF-8' của Excel đọc bằng UTF-8. Tệp không phải UTF-8 coi như 'CSV (Comma delimited)' của Excel trên
    Windows tiếng Việt: mã Windows-1258, dấu thanh là ký tự tách rời nên ghép lại (NFC) để "Bến" trong tệp khớp
    "Bến" gõ ở ô tìm."""
    utf16 = du_lieu.decode('utf-16', errors='replace')
    utf8 = du_lieu.decode('utf-8-sig', errors='replace')
    ansi = du_lieu.decode('cp1258', errors='replace')
    van_ban = ((utf8, ansi)[int('\ufffd' in utf8)], utf16)[int(du_lieu[:2] in (b'\xff\xfe', b'\xfe\xff'))]
    return unicodedata.normalize('NFC', van_ban)


def _so_cot_nhan_ra(dong, cot):
    tieu_de = [ten_cot(o) for o in dong]
    return sum(int(v < len(tieu_de)) for v in vi_tri_theo_tieu_de(tieu_de, cot))


def _thu_dau_tach(van_ban, dau_tach, cot, du_tieu_de):
    """(có tìm ra dòng tiêu đề, số cột nhận ra nhiều nhất, số dấu tách ở dòng đầu có nội dung) với một dấu tách."""
    dau = list(islice(csv.reader(io.StringIO(van_ban), delimiter=dau_tach), SO_DONG_TIM_TIEU_DE))
    diem = [_so_cot_nhan_ra(d, cot) for d in dau] + [0]
    dong_dau = next(compress(van_ban.splitlines(), [len(d.strip()) > 0 for d in van_ban.splitlines()]), '')
    return int(max(diem) >= du_tieu_de), max(diem), dong_dau.count(dau_tach)


def _doc_bang(du_lieu, cot, du_tieu_de):
    """(các dòng, mỗi dòng là các ô xếp theo `cot`; số thứ tự từng dòng trong tệp; vị trí dòng tiêu đề hoặc -1;
    dòng đầu có nội dung sau tiêu đề). Dòng tiêu đề là dòng đầu tiên trong 10 dòng đầu nhận ra ít nhất
    `du_tieu_de` cột. Dấu tách: dấu nào tìm ra dòng tiêu đề thì dùng; không dấu nào tìm ra thì lấy dấu xuất hiện
    nhiều nhất ở dòng đầu (không đếm cả tệp, vì ô địa chỉ hay ô khu vực có thể chứa nhiều dấu phẩy)."""
    van_ban = giai_ma(du_lieu)
    diem = [_thu_dau_tach(van_ban, d, cot, du_tieu_de) for d in CAC_DAU_TACH]
    dau_tach = CAC_DAU_TACH[diem.index(max(diem))]
    tat_ca = list(csv.reader(io.StringIO(van_ban), delimiter=dau_tach))
    du = [_so_cot_nhan_ra(d, cot) >= du_tieu_de for d in tat_ca[:SO_DONG_TIM_TIEU_DE]]
    vt = next(compress(range(len(du)), du), -1)
    co_tieu_de = int(vt >= 0)
    tieu_de = [ten_cot(o) for o in (tat_ca + [[]])[vt]]
    vi_tri = (tuple(range(len(cot))), vi_tri_theo_tieu_de(tieu_de, cot))[co_tieu_de]
    # Có tiêu đề thì cắt dòng theo số cột tiêu đề, để ô "không tìm thấy" luôn là ô trống.
    so_o_doc = (len(tieu_de) + len(cot), len(tieu_de))[co_tieu_de]
    o_trong = [''] * (len(tieu_de) + len(cot) + 1)
    sau = tat_ca[vt + 1:]
    cac_dong = [[(list(d)[:so_o_doc] + o_trong)[i].strip() for i in vi_tri] for d in sau]
    dong_dau = next(compress(sau, [len(''.join(d).strip()) > 0 for d in sau]), [])
    return cac_dong, list(range(vt + 2, len(tat_ca) + 1)), vt, ','.join(dong_dau)


def doc_bang(du_lieu, cot, du_tieu_de):
    """Bytes của tệp CSV -> các dòng; mỗi dòng là các ô (đã bỏ khoảng trắng hai đầu) xếp theo bảng cột `cot`."""
    return _doc_bang(du_lieu, cot, du_tieu_de)[0]


def _tu_choi_tieu_de(dong_dau):
    raise ValueError(
        'Không nhận ra dòng tiêu đề của tệp (dòng đầu: "%s"). Đổi tên cột theo README (Mã hộ, Họ tên, '
        'Số điện thoại, Địa chỉ, Thôn/Tổ...), hoặc xoá dòng tiêu đề nếu các cột đã đúng thứ tự mặc định. '
        'Chưa nhập hộ nào.' % dong_dau[:80])


def _o_khong_doc_duoc(o):
    """Ô số / ô đánh dấu có chữ mà không đọc ra số (ví dụ 'năm'): bị tính là 0, phải báo cho người trực."""
    return len(o.strip()) > 0 and so(o) == 0 and bo_dau(o.strip()) not in DANH_DAU_KHONG


def _sdt_sai(o):
    """Ô SĐT hoặc SĐT phụ có chữ mà không ra số điện thoại hợp lệ nào."""
    return any(len(x.strip()) > 0 and len(cac_sdt(x)) == 0 for x in (o[2], o[3]))


def _ke_dong(cac_so):
    return 'dòng ' + ', '.join(str(n) for n in cac_so[:10]) + ('', '…')[int(len(cac_so) > 10)]


def doc_csv_day_du(du_lieu):
    """(danh sách hộ đã chuẩn hoá theo thứ tự COT, các điều người trực cần biết khi nhập)."""
    cac_dong, so_dong, vt_tieu_de, dong_dau = _doc_bang(du_lieu, COT, 2)
    (_khong_lam_gi, _tu_choi_tieu_de)[
        int(vt_tieu_de < 0 and len(dong_dau) > 0 and re.search(r'\d', dong_dau) is None)](dong_dau)
    co_ma = [len(o[0] + o[1] + o[2]) > 0 for o in cac_dong]
    bo = list(compress(so_dong, [len(''.join(o)) > 0 and not m for o, m in zip(cac_dong, co_ma)]))
    giu = list(compress(zip(cac_dong, so_dong), co_ma))
    sdt_sai = list(compress([n for _, n in giu], [_sdt_sai(o) for o, _ in giu]))
    so_sai = list(compress([n for _, n in giu], [any(_o_khong_doc_duoc(x) for x in o[6:12]) for o, _ in giu]))
    hang, cac_ma_trung = dat_ma_rieng([chuan_hoa_hang(o) for o, _ in giu])
    canh_bao = list(compress((
        'Không thấy dòng tiêu đề: đã đọc theo thứ tự cột mặc định (Mã hộ, Họ tên, Số điện thoại, SĐT phụ, '
        'Địa chỉ...). Kiểm tra lại vài hộ.',
        'Bỏ qua %d dòng có dữ liệu nhưng không có mã hộ, họ tên, số điện thoại: %s.' % (len(bo), _ke_dong(bo)),
        '%d dòng có ô số điện thoại không hợp lệ, đã để trống (không lưu): %s.' % (len(sdt_sai), _ke_dong(sdt_sai)),
        '%d dòng có ô số người / người già / trẻ nhỏ / bà bầu / liệt / ở một mình không đọc được, đã tính là 0: '
        '%s.' % (len(so_sai), _ke_dong(so_sai)),
        'Mã hộ bị trùng trong tệp: %s. Mỗi dòng đã được đặt mã riêng theo số điện thoại (không có số thì theo '
        'tên), ví dụ "%s".' % (', '.join('%s (%d dòng)' % c for c in cac_ma_trung[:10]),
                               next(compress([h[0] for h in hang], ['#' in h[0] for h in hang]), '')),
    ), (vt_tieu_de < 0 and len(hang) > 0, len(bo) > 0, len(sdt_sai) > 0, len(so_sai) > 0, len(cac_ma_trung) > 0)))
    return bo_trung_ma(hang), canh_bao


def doc_csv(du_lieu):
    """Nhận nội dung tệp (bytes), trả về danh sách hộ đã chuẩn hoá theo thứ tự của COT."""
    return doc_csv_day_du(du_lieu)[0]


def _khong_lam_gi(*_):
    return None


def dat_ma_rieng(cac_hang):
    """Mã hộ có ở nhiều dòng: MỌI dòng mang mã đó được đặt mã riêng 'mã#SĐT' (không có SĐT thì 'mã#tên').
    Mã không phụ thuộc thứ tự dòng. Trả về (các hàng, [(mã bị trùng, số dòng)])."""
    xep = sorted(range(len(cac_hang)), key=lambda i: cac_hang[i][0])
    trung = [0] * len(cac_hang)
    cac_ma_trung = []
    for ma, nhom in groupby(xep, key=lambda i: cac_hang[i][0]):
        cac = list(nhom)
        for i in cac:
            trung[i] = int(len(cac) > 1)
        cac_ma_trung.extend(compress([(ma, len(cac))], [len(cac) > 1]))
    hang = [(h[0] + ('', '#' + (h[2] or ten_cot(h[1]) or 'khong_ten'))[t],) + tuple(h[1:])
            for h, t in zip(cac_hang, trung)]
    return hang, cac_ma_trung


def bo_trung_ma(cac_hang):
    """Còn hai dòng cùng mã (cùng mã gốc và cùng số điện thoại): dòng sau được thêm '#2', '#3'… để khi nhập không
    dòng nào ghi đè dòng nào. Mã mới có thể trùng một mã có sẵn trong tệp, nên làm lại tới khi hết trùng."""
    ket_qua = them_hau_to(cac_hang)
    while con_trung_ma(ket_qua):
        ket_qua = them_hau_to(ket_qua)
    return ket_qua


def con_trung_ma(cac_hang):
    """True nếu còn hai dòng cùng mã: xếp các mã rồi so từng cặp đứng liền nhau."""
    ma = sorted(h[0] for h in cac_hang)
    return any(a == b for a, b in zip(ma, ma[1:]))


def them_hau_to(cac_hang):
    """Một lượt thêm hậu tố. Không dùng dict/set: xếp số dòng theo (mã, số dòng),
    rồi đếm thứ tự trong từng nhóm cùng mã."""
    xep = sorted(range(len(cac_hang)), key=lambda i: (cac_hang[i][0], i))
    lan_thu = [0] * len(cac_hang)
    for _, nhom in groupby(xep, key=lambda i: cac_hang[i][0]):
        for k, i in enumerate(nhom):
            lan_thu[i] = k
    return [(h[0] + ('', '#%d' % (k + 1))[int(k > 0)],) + tuple(h[1:]) for h, k in zip(cac_hang, lan_thu)]


def nhap_tep_day_du(cn, duong_dan):
    """(số hộ đã nhập, các điều cần chú ý). Tệp không đọc được thì báo lỗi ValueError, không nhập hộ nào."""
    with open(duong_dan, 'rb') as tep:
        cac_hang, canh_bao = doc_csv_day_du(tep.read())
    return csdl.nhap_ho(cn, cac_hang), canh_bao


def nhap_tep(cn, duong_dan):
    return nhap_tep_day_du(cn, duong_dan)[0]
