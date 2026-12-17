"""Đồ cứu trợ: ghi từng lần phát cho từng hộ, và xếp hộ nào nên được phát trước.

Thứ tự phát (cố định, chạy lại bao nhiêu lần cũng như nhau):
  1. hộ "Kẹt, tạm an toàn" lên đầu: không tự ra ngoài lấy nước, lương thực, thuốc được;
  2. hộ chờ lâu nhất kể từ lần nhận gần nhất (chưa nhận lần nào thì tính từ lúc bắt đầu đợt lũ):
     chia cho đều, không để hộ gần đường nhận nhiều lần còn hộ xa không nhận được gì;
  3. cùng mức thì hộ dễ tổn thương hơn (cùng cách tính điểm với bảng ưu tiên), rồi theo mã hộ.
Hộ đã cứu (đã đưa đi sơ tán) không có trong danh sách phát tại nhà.

Danh sách này chỉ để chia đồ cho cân bằng. Nó không thay thứ tự cứu người: hộ cần cứu vẫn xử lý ở
bảng ưu tiên (xep_hang). Chỉ tính các lần phát từ lúc bắt đầu đợt lũ hiện tại; lần phát cũ vẫn giữ trong CSDL.
"""
import re
from itertools import compress
from typing import NamedTuple

from loi import xep_hang
from loi import trang_thai as tt

# (mã, tên, đơn vị). Bảng này được chép vào CSDL mỗi lần mở (như bảng trạng thái).
DANH_MUC = (
    (1, 'Nước uống', 'thùng'),
    (2, 'Lương thực', 'suất'),
    (3, 'Thuốc', 'túi'),
    (4, 'Sữa, đồ trẻ em', 'suất'),
    (5, 'Áo phao', 'cái'),
    (6, 'Chăn', 'cái'),
    (7, 'Đèn, pin', 'bộ'),
)


class DongCuuTro(NamedTuple):
    thu_hang: int
    ma_ho: str
    chu_ho: str
    dia_chi: str      # địa chỉ đầy đủ: số nhà, thôn/tổ, phường/xã
    sdt: str
    so_nguoi: int
    trang_thai: int
    ten_trang_thai: str
    ket: int          # 1 = hộ "Kẹt, tạm an toàn"
    gio: float        # số giờ đã chờ kể từ lần nhận gần nhất (chưa nhận thì từ lúc bắt đầu đợt lũ)
    so_lan: int       # số lần đã nhận trong đợt lũ này
    lan_cuoi: str     # lần nhận gần nhất 'HH:MM DD/MM', '' nếu chưa nhận
    diem: int
    thon: str
    phuong_xa: str


# Lần nhận gần nhất của hộ h trong đợt lũ hiện tại (d = dòng duy nhất của bảng dot_lu).
_LAN_CUOI = "(SELECT MAX(c.thoi_diem) FROM cuu_tro c WHERE c.ma_ho = h.ma_ho AND c.thoi_diem >= d.bat_dau)"

CAU_BANG = """
SELECT x.* FROM (
    SELECT h.ma_ho, h.chu_ho, h.dia_chi, h.thon, h.phuong_xa, h.sdt, h.so_nguoi, h.trang_thai, t.ten,
           h.trang_thai = ? AS ket, <DIEM_HO> AS diem,
           (SELECT COUNT(*) FROM cuu_tro c WHERE c.ma_ho = h.ma_ho AND c.thoi_diem >= d.bat_dau) AS so_lan,
           COALESCE(<LAN_CUOI>, '') AS lan_cuoi,
           CAST(strftime('%s', ?) AS INTEGER) - CAST(strftime('%s', COALESCE(<LAN_CUOI>, d.bat_dau)) AS INTEGER)
             AS giay,
           h.loai_vung
    FROM <HO_DAU_HIEU> h JOIN trang_thai t ON t.ma = h.trang_thai JOIN dot_lu d ON d.id = 1
    WHERE h.trang_thai <> ?
) x
ORDER BY x.ket DESC, x.giay DESC, x.diem DESC, x.ma_ho ASC
""".replace('<DIEM_HO>', xep_hang.DIEM_HO).replace('<LAN_CUOI>', _LAN_CUOI).replace('<HO_DAU_HIEU>', xep_hang.HO_DAU_HIEU)


def doc_so_luong(chuoi):
    """Số lượng phát: chỉ nhận số nguyên dương viết bằng chữ số 0-9, tối đa 9999; sai thì trả 0 (bị từ chối).
    Không đoán: '2.5' từng được ghi thành 25 thùng, '-3' thành 3, sổ cứu trợ sai mà không ai biết."""
    gon = chuoi.strip()
    return int((re.fullmatch(r'[0-9]{1,4}', gon) is not None and gon) or 0)

def danh_muc(cn):
    """[(mã, tên, đơn vị)] theo thứ tự trong DANH_MUC."""
    return cn.execute('SELECT ma, ten, don_vi FROM mon_cuu_tro ORDER BY ma').fetchall()


def ghi(cn, ma_ho, mon, so_luong, doi, thoi_diem):
    """Ghi một lần phát. so_luong phải từ 1 trở lên (CSDL từ chối số 0 hay số âm). Trả về mã lần phát."""
    con_tro = cn.execute('INSERT INTO cuu_tro (thoi_diem, ma_ho, mon, so_luong, doi) VALUES (?, ?, ?, ?, ?)',
                         (thoi_diem, ma_ho, mon, so_luong, doi))
    cn.commit()
    return con_tro.lastrowid


def lich_su(cn, ma_ho):
    """Các lần phát cho một hộ trong đợt lũ này, mới nhất trước: (lúc, món, số lượng, đơn vị, đội)."""
    return cn.execute(
        'SELECT c.thoi_diem, m.ten, c.so_luong, m.don_vi, c.doi FROM cuu_tro c '
        'JOIN mon_cuu_tro m ON m.ma = c.mon JOIN dot_lu d ON d.id = 1 '
        'WHERE c.ma_ho = ? AND c.thoi_diem >= d.bat_dau ORDER BY c.thoi_diem DESC, c.id DESC', (ma_ho,)).fetchall()


def da_nhan(cn, ma_ho):
    """Tổng đã nhận theo từng món trong đợt lũ này: 'Nước uống 3 thùng · Lương thực 4 suất' ('' nếu chưa nhận)."""
    tong = cn.execute(
        'SELECT m.ten, SUM(c.so_luong), m.don_vi FROM cuu_tro c JOIN mon_cuu_tro m ON m.ma = c.mon '
        'JOIN dot_lu d ON d.id = 1 WHERE c.ma_ho = ? AND c.thoi_diem >= d.bat_dau '
        'GROUP BY m.ma ORDER BY m.ma', (ma_ho,)).fetchall()
    return ' · '.join('%s %d %s' % dong for dong in tong)


def bang(cn, bay_gio, tim=''):
    """Danh sách hộ theo thứ tự nên phát (xem đầu tệp). tim: lọc theo vùng như bảng ưu tiên."""
    cac_dong = cn.execute(CAU_BANG, (tt.KET,) + xep_hang.THAM_SO_DIEM + (bay_gio, tt.DA_CUU)).fetchall()
    can = xep_hang.tu_can_tim(tim)
    giu = list(compress(cac_dong, [xep_hang.khop_tim(can, xep_hang.chuoi_tim(d[0], d[1], d[2], d[3], d[5], d[14],
                                                                             d[4])) for d in cac_dong]))
    return [DongCuuTro(i + 1, d[0], d[1], ', '.join(compress(d[2:5], [len(p) > 0 for p in d[2:5]])), d[5], d[6],
                       d[7], d[8], d[9], ((max(d[13], 0) * 10 + 1800) // 3600) / 10, d[11], _gio_ngay(d[12]),
                       d[10], d[3], d[4])
            for i, d in enumerate(giu)]


def _gio_ngay(thoi_diem):
    """'2026-12-14 09:10:00' -> '09:10 14/12' (một đợt lũ kéo dài nhiều ngày); '' -> ''."""
    return ''.join(compress(('%s %s/%s' % (thoi_diem[11:16], thoi_diem[8:10], thoi_diem[5:7]),),
                            (len(thoi_diem) > 0,)))


def tom_tat(cn, bay_gio, tim=''):
    """Một dòng cho báo cáo: bao nhiêu hộ (trong vùng đang lọc) đã nhận đồ, hộ kẹt nào chưa nhận."""
    cac_ho = bang(cn, bay_gio, tim)
    ket_chua_nhan = [d.ma_ho for d in compress(cac_ho, [d.ket * int(d.so_lan == 0) for d in cac_ho])]
    return 'Cứu trợ: %d/%d hộ đã nhận đồ trong đợt lũ này. Hộ kẹt chưa nhận: %s' % (
        sum(int(d.so_lan > 0) for d in cac_ho), len(cac_ho), ', '.join(ket_chua_nhan) or 'không có')


TIEU_DE_CSV = ('Lúc', 'Mã hộ', 'Chủ hộ', 'Địa chỉ', 'Món', 'Số lượng', 'Đơn vị', 'Đội')


def ghi_csv(cn, duong_dan):
    """Ghi nhật ký phát đồ của đợt lũ này ra CSV mở được bằng Excel (cũ trước, mới sau). Trả về số lần phát."""
    cac_lan = cn.execute(
        'SELECT c.thoi_diem, c.ma_ho, h.chu_ho, h.dia_chi, h.thon, h.phuong_xa, m.ten, c.so_luong, m.don_vi, c.doi '
        'FROM cuu_tro c JOIN mon_cuu_tro m ON m.ma = c.mon JOIN dot_lu d ON d.id = 1 '
        'LEFT JOIN ho h ON h.ma_ho = c.ma_ho '
        'WHERE c.thoi_diem >= d.bat_dau ORDER BY c.thoi_diem, c.id').fetchall()
    xep_hang.ghi_tep_excel(duong_dan, TIEU_DE_CSV, [(
        r[0], r[1], r[2] or '', ', '.join(compress(r[3:6], [len(p or '') > 0 for p in r[3:6]])),
        r[6], r[7], r[8], r[9]) for r in cac_lan])
    return len(cac_lan)
