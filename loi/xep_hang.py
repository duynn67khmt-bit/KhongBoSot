"""Bảng ưu tiên: hộ nào cần được kiểm tra trước.

Thứ tự (luôn cố định, chạy lại bao nhiêu lần cũng ra như nhau):
  1. theo trạng thái: Cần cứu -> Chưa có tin -> Kẹt, tạm an toàn -> Đã giao đội
     -> (An toàn đã lâu, cần hỏi lại). Hộ kẹt quá GIO_HOI_LAI_KET giờ chưa hỏi lại thì xác nhận
     an toàn đã hết hạn: hộ được xếp vào nhóm "Chưa có tin" và đứng đầu nhóm đó.
  2. hộ có tin cầu cứu báo nguy cấp (ngập mái, bất tỉnh, cô lập...) trong đợt lũ này lên trước
  3. điểm dễ tổn thương cao hơn lên trước
  4. cùng điểm thì hộ im lặng lâu hơn lên trước
  5. vẫn bằng nhau thì theo mã hộ

Thời gian tính bằng số giây nguyên (strftime('%s')), nên mốc "đúng 1,5 giờ" so sánh chính xác;
số giờ hiển thị làm tròn tới 0,1 bằng phép chia số nguyên (15 phút = 0,3 giờ trên mọi máy).
Có thể lọc theo vùng: gõ tên thôn/tổ, địa chỉ, loại vùng, tên hoặc số điện thoại
(có dấu hay không dấu đều được; số tổ khớp nguyên số; nhiều điều kiện thì ngăn bằng dấu phẩy);
thứ hạng được đánh lại trong phần đã lọc.
"""
import csv
import re
from itertools import compress
from typing import NamedTuple

from loi import trong_so
from loi import trang_thai as tt
from loi.tach_tin import bo_dau


class Dong(NamedTuple):
    thu_hang: int
    ma_ho: str
    chu_ho: str
    dia_chi: str
    thon: str
    sdt: str
    so_nguoi: int
    trang_thai: int
    ten_trang_thai: str
    ly_do: str
    gio: float        # số giờ kể từ tin cuối cùng về hộ này
    doi: str
    diem: int
    phuong_xa: str = ''   # phường/xã theo bản đồ hành chính mới (từ 1/7/2025)


# Điểm dễ tổn thương của hộ h, dùng chung cho bảng ưu tiên và bảng cứu trợ. Đi kèm 6 tham số THAM_SO_DIEM.
# Hộ kèm năm dấu hiệu dễ tổn thương (0/1): theo danh sách hộ HOẶC theo tin đã gắn vào hộ trong đợt lũ này (tin
# đợt trước có da_xu_ly = 1). Tin báo "nhà có bà bầu" cho một hộ mà danh sách ghi thiếu thì hộ được tính như có cột
# bà bầu (tác giả quyết định ngày 17/12/2026); đã có thì không cộng hai lần. Dùng thay cho bảng ho: FROM <HO_DAU_HIEU> h.
HO_DAU_HIEU = """(SELECT ho.*,
        MAX(ho.liet_giuong > 0, IFNULL(tm.liet, 0) > 0) AS co_liet,
        MAX((ho.song_mot_minh > 0) * (ho.nguoi_gia > 0), IFNULL(tm.gia_mot_minh, 0) > 0) AS co_gia_mot_minh,
        MAX(ho.ba_bau > 0, IFNULL(tm.bau, 0) > 0) AS co_bau,
        MAX(ho.tre_nho > 0, IFNULL(tm.tre, 0) > 0) AS co_tre,
        MAX(ho.nguoi_gia > 0, IFNULL(tm.gia, 0) > 0) AS co_gia
    FROM ho LEFT JOIN (
        SELECT th.ma_ho, MAX(m.liet) AS liet, MAX(m.mot_minh * m.gia) AS gia_mot_minh, MAX(m.bau) AS bau,
               MAX(m.tre) AS tre, MAX(m.gia) AS gia
        FROM tin_ho th JOIN tin_nhan m ON m.ma_tin = th.ma_tin WHERE m.da_xu_ly = 0 GROUP BY th.ma_ho
    ) tm ON tm.ma_ho = ho.ma_ho)"""
DIEM_HO = '? * h.co_liet + ? * h.co_gia_mot_minh + ? * h.co_bau + ? * h.co_tre + ? * h.co_gia + ? * h.muc_vung'
THAM_SO_DIEM = (trong_so.LIET, trong_so.MOT_MINH, trong_so.BAU, trong_so.TRE, trong_so.GIA, trong_so.VUNG)

# Truy vấn trong cùng (x) tính điểm và số giây im lặng cho từng hộ; truy vấn giữa (y) tính các cờ;
# truy vấn ngoài lọc và sắp xếp. Tham số theo đúng thứ tự dấu ? xuất hiện trong câu (xem bang_uu_tien).
# Số giây âm (giờ ghi tin sau giờ máy: đồng hồ máy bị chỉnh lùi) thì không biết đã chờ bao lâu: hiện 0 giờ và coi như
# phải hỏi lại ngay (hộ kẹt quá hạn, hộ an toàn hiện lại), không để hộ bị ẩn lâu hơn.
CAU_BANG = """
SELECT y.* FROM (
    SELECT x.ma_ho, x.chu_ho, x.dia_chi, x.thon, x.sdt, x.so_nguoi, x.trang_thai, x.ten,
           x.liet, x.gia_mot_minh, x.bau, x.tre, x.gia, x.loai_vung, x.doi, x.diem,
           ((MAX(x.giay, 0) * 10 + 1800) / 3600) / 10.0 AS gio,
           x.trang_thai = ? AND (x.giay >= ? OR x.giay < 0) AS hoi_lai, x.tin_nguy_cap,
           x.trang_thai = ? AS ket, x.trang_thai = ? AND (x.giay >= ? OR x.giay < 0) AS ket_qua_han,
           datetime(x.lan_cuoi, '+' || ((x.trang_thai = ?) * ? + (x.trang_thai = ?) * ?) || ' seconds') AS han_ket,
           x.thu_tu, x.hien, x.giay, x.phuong_xa,
           x.trang_thai = ? AS giao, x.trang_thai = ? AND (x.giay >= ? OR x.giay < 0) AS giao_qua_han
    FROM (
        SELECT h.ma_ho, h.chu_ho, h.dia_chi, h.thon, h.sdt, h.so_nguoi, h.trang_thai, t.ten, t.hien,
               t.thu_tu, h.lan_cuoi, h.phuong_xa,
               h.co_liet AS liet, h.co_gia_mot_minh AS gia_mot_minh,
               h.co_bau AS bau, h.co_tre AS tre, h.co_gia AS gia, h.loai_vung, h.doi,
               <DIEM_HO> AS diem,
               CAST(strftime('%s', ?) AS INTEGER) - CAST(strftime('%s', h.lan_cuoi) AS INTEGER) AS giay,
               EXISTS (SELECT 1 FROM tin_ho th JOIN tin_nhan m ON m.ma_tin = th.ma_tin
                       WHERE th.ma_ho = h.ma_ho AND m.loai = ? AND m.nguy_cap = 1 AND m.da_xu_ly = 0)
                 AS tin_nguy_cap
        FROM <HO_DAU_HIEU> h JOIN trang_thai t ON t.ma = h.trang_thai
    ) x
) y
WHERE y.hien >= ? OR y.hoi_lai = 1
ORDER BY y.thu_tu + (y.ket_qua_han + y.giao_qua_han) * ((SELECT thu_tu FROM trang_thai WHERE ma = ?) - y.thu_tu) ASC,
         y.ket_qua_han + y.giao_qua_han DESC, y.tin_nguy_cap DESC, y.diem DESC, y.giay DESC, y.ma_ho ASC
""".replace('<DIEM_HO>', DIEM_HO).replace('<HO_DAU_HIEU>', HO_DAU_HIEU)

NHAN_LY_DO = ('liệt/bệnh nặng', 'người già ở một mình', 'bà bầu', 'trẻ nhỏ', 'người già')
GIO_KET_DOC = ('%g' % trong_so.GIO_HOI_LAI_KET).replace('.', ',')     # 1.5 -> '1,5'
GIO_GIAO_DOC = ('%g' % trong_so.GIO_HOI_LAI_GIAO_DOI).replace('.', ',')


def ly_do(liet, gia_mot_minh, bau, tre, gia, loai_vung, hoi_lai, tin_nguy_cap, ket=0, ket_qua_han=0,
          han_ket='', giao=0, giao_qua_han=0):
    """Câu giải thích vì sao hộ được ưu tiên, ghép từ các dấu hiệu đang có."""
    co = (liet, gia_mot_minh, bau, tre, gia * (1 - gia_mot_minh))
    phan = (list(compress(('tin báo NGUY CẤP',), (tin_nguy_cap,)))
            + list(compress(('kẹt, quá %s giờ chưa hỏi lại' % GIO_KET_DOC, 'kẹt, hỏi lại trước ' + han_ket,
                             'đã giao đội, quá %s giờ chưa có tin: hỏi lại đội' % GIO_GIAO_DOC,
                             'đã giao đội, hỏi lại trước ' + han_ket),
                            (ket_qua_han, ket * (1 - ket_qua_han), giao_qua_han, giao * (1 - giao_qua_han))))
            + list(compress(NHAN_LY_DO, co))
            + list(compress((loai_vung,), (len(loai_vung) > 0,)))
            + list(compress(('báo an toàn đã lâu, cần hỏi lại',), (hoi_lai,))))
    return ' · '.join(phan)


def o_an_toan_excel(gia_tri):
    """Ô CSV bắt đầu bằng = + - @ bị Excel hiểu là công thức (tên hộ "=HYPERLINK(...)" sẽ chạy khi mở tệp):
    thêm dấu ' phía trước để Excel hiện đúng chữ. Số và chữ thường giữ nguyên."""
    chu = str(gia_tri)
    return ('', "'")[int(chu[:1] in ('=', '+', '-', '@'))] + chu


def ghi_tep_excel(duong_dan, tieu_de, cac_hang):
    """Ghi bảng ra tệp .csv mà Excel mở thẳng đúng ở mọi máy: UTF-16 có BOM, ngăn cột bằng tab (cũng là kiểu
    "CSV cho Excel" của Google). Tệp UTF-8 ngăn bằng dấu phẩy thì Excel máy để định dạng vùng Việt Nam (ngăn
    danh sách bằng dấu chấm phẩy) dồn cả dòng vào một cột, thiếu BOM thì lỗi chữ có dấu; tab không phụ thuộc
    cài đặt vùng. Mọi ô qua o_an_toan_excel. Ghi UTF-16-LE kèm BOM tự viết để mọi máy ra cùng từng byte."""
    with open(duong_dan, 'w', encoding='utf-16-le', newline='') as tep:
        tep.write('\ufeff')
        ghi = csv.writer(tep, delimiter='\t')
        ghi.writerow(tieu_de)
        ghi.writerows([o_an_toan_excel(o) for o in hang] for hang in cac_hang)


def dia_chi_day_du(d):
    """'12 Lê Lợi, Tổ Đồng Cát, Phường Tây Nha Trang' (bỏ phần trống)."""
    phan = (d.dia_chi, d.thon, d.phuong_xa)
    return ', '.join(compress(phan, [len(p) > 0 for p in phan]))


def chuan_hoa_tim(chuoi):
    return ' '.join(bo_dau(chuoi).split())


def chuoi_tim(*phan):
    """'to 3 phuong tay nha trang ...': chữ thường không dấu, chỉ giữ chữ và số, cách nhau một dấu cách."""
    return ' '.join(re.sub(r'[^0-9a-z]+', ' ', bo_dau(' '.join(phan))).split())


def _mau_tu(tu, la_tu_cuoi):
    """Mẫu cho một từ trong ô tìm: chữ thì khớp nguyên từ (từ cuối được khớp phần đầu, vì người trực có thể đang gõ
    dở); số ngắn (số tổ, số hẻm: 1-3 chữ số) khớp nguyên số, nên "tổ 3" không ra "Tổ 30"; số dài (số điện thoại)
    khớp một phần."""
    loai = int(tu.isdigit()) * (1 + int(len(tu) >= 4))
    return (re.escape(tu) + ('(?![0-9a-z])', '')[int(la_tu_cuoi)],
            re.escape(tu) + '(?![0-9])',
            '[0-9]*' + re.escape(tu) + '[0-9]*')[loai]


def tu_can_tim(tim):
    """Mỗi cụm ngăn bằng dấu phẩy / chấm phẩy phải có trong hộ, các từ trong cụm đứng liền nhau đúng thứ tự:
    "phường nha trang" không ra "Phường Bắc Nha Trang"; "Nam Nha Trang, Tổ 7" là hai điều kiện cùng lúc."""
    cum = [chuoi_tim(p).split() for p in re.split(r'[,;]', tim)]
    co = [len(c) > 0 for c in cum]
    return [re.compile('(?<![0-9a-z])' + ' '.join(_mau_tu(t, i == len(c) - 1) for i, t in enumerate(c)))
            for c in compress(cum, co)]


def khop_tim(can, chuoi):
    """Mọi cụm cần tìm đều có trong chuỗi."""
    return all(m.search(chuoi) is not None for m in can)


def _noi_de_tim(d):
    """Chuỗi để tìm: mã hộ, tên, địa chỉ, thôn/tổ, số điện thoại, loại vùng, phường/xã."""
    return chuoi_tim(d[0], d[1], d[2], d[3], d[4], d[13], d[25])


def _han_doc(han, bay_gio):
    """'2026-12-15 01:00:00' -> '01:00 15/12' nếu khác ngày hôm nay, '01:00' nếu cùng ngày."""
    return han[11:16] + ''.join(compress((' %s/%s' % (han[8:10], han[5:7]),), (han[:10] != bay_gio[:10],)))


def bang_uu_tien(cn, bay_gio, chi_hien_can_xu_ly, tim=''):
    """chi_hien_can_xu_ly = 1: chỉ hộ cần xử lý; = 0: hiện tất cả hộ. tim: lọc theo vùng ('' = không lọc)."""
    giay_ket = round(trong_so.GIO_HOI_LAI_KET * 3600)
    giay_giao = round(trong_so.GIO_HOI_LAI_GIAO_DOI * 3600)
    tham_so = (tt.AN_TOAN, round(trong_so.GIO_HOI_LAI * 3600),
               tt.KET, tt.KET, giay_ket, tt.KET, giay_ket, tt.DA_GIAO_DOI, giay_giao,
               tt.DA_GIAO_DOI, tt.DA_GIAO_DOI, giay_giao) + THAM_SO_DIEM + (bay_gio, tt.CAN_CUU,
               chi_hien_can_xu_ly, tt.CHUA_CO_TIN)
    cac_dong = cn.execute(CAU_BANG, tham_so).fetchall()
    can = tu_can_tim(tim)
    giu = list(compress(cac_dong, [khop_tim(can, _noi_de_tim(d)) for d in cac_dong]))
    return [Dong(i + 1, d[0], d[1], d[2], d[3], d[4], d[5], d[6], d[7],
                 ly_do(d[8], d[9], d[10], d[11], d[12], d[13], d[17], d[18], d[19], d[20],
                       _han_doc(d[21], bay_gio), d[26], d[27]),
                 d[16], d[14], d[15], d[25])
            for i, d in enumerate(giu)]


def dem_trang_thai(cn):
    """[(mã, tên, số hộ)] theo thứ tự ưu tiên, kể cả trạng thái chưa có hộ nào."""
    return cn.execute('SELECT t.ma, t.ten, COUNT(h.ma_ho) FROM trang_thai t '
                      'LEFT JOIN ho h ON h.trang_thai = t.ma GROUP BY t.ma ORDER BY t.thu_tu').fetchall()
