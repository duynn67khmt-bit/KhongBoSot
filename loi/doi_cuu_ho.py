"""Đội cứu hộ: nhập danh sách đội từ tệp CSV và gợi ý đội cho các hộ đang chọn.

Thứ tự gợi ý (cố định, chạy lại bao nhiêu lần cũng như nhau):
  1. đội phụ trách khu vực đang khoanh vùng lên đầu (khớp nhiều hộ đang chọn hơn thì lên trước):
     đội ở gần thì tới nhanh hơn;
  2. cùng mức thì đội đang giữ ít hộ "Đã giao đội" hơn lên trước, để chia đều, không dồn một đội;
  3. vẫn bằng nhau thì theo tên đội.
Đây chỉ là gợi ý để chọn cho nhanh, không thay người trực: người trực bấm chọn đội nào đi.

Khu vực phụ trách là tên phường/xã (theo bản đồ hành chính mới) hoặc tên tổ dân phố/thôn. So khớp bằng
tên đã bỏ dấu, bỏ tiền tố "Phường", "Xã", "P.": "Phường Tây Nha Trang" = "Tây Nha Trang" = "tay nha trang".
So khớp nguyên tên, không so "chứa": "Phường Nha Trang" không khớp nhầm với "Phường Bắc Nha Trang".
"""
import re
import unicodedata
from itertools import compress, groupby
from typing import NamedTuple

from loi import nhap_ds
from loi import trang_thai as tt
from loi.tach_tin import bo_dau, chuan_hoa_sdt

# (tên trường, các tên cột được chấp nhận sau khi chuẩn hoá). Thứ tự = thứ tự đọc khi tệp không có tiêu đề.
COT_DOI = (
    ('ten', ('ten_doi', 'doi', 'ten', 'doi_cuu_ho', 'ten_doi_cuu_ho')),
    ('sdt', ('sdt', 'so_dien_thoai', 'dien_thoai', 'sdt_doi_truong', 'so_dien_thoai_doi_truong')),
    ('phuong_tien', ('phuong_tien', 'thiet_bi', 'phuong_tien_thiet_bi')),
    ('khu_vuc', ('phu_trach', 'phu_trach_phuong_xa', 'khu_vuc', 'khu_vuc_phu_trach', 'phuong_xa',
                 'dia_ban', 'dia_ban_phu_trach')),
    ('ghi_chu', ('ghi_chu',)),
)

TIEN_TO = re.compile(r'^(?:(?:phường|xã|đặc khu|thị trấn)\s+|[px]\.\s*)')


class Doi(NamedTuple):
    ten: str
    sdt: str
    phuong_tien: str
    khu_vuc: str      # các khu vực phụ trách, nối bằng "; "
    dang_giu: int     # số hộ đang "Đã giao đội" cho đội này
    khop: int         # số hộ (trong khu vực đang khoanh vùng) thuộc khu vực đội phụ trách


def ten_khu_vuc(chuoi):
    """Tên để so khớp: 'Phường Tây Nha Trang' -> 'tay nha trang'. Bỏ tiền tố trước khi bỏ dấu,
    nên 'Phương Sài' (tên phường cũ) vẫn là 'phuong sai', không bị cắt nhầm thành 'sai'."""
    gon = ' '.join(unicodedata.normalize('NFC', chuoi).lower().split())
    return bo_dau(TIEN_TO.sub('', gon))


def tach_khu_vuc(chuoi):
    """'Phường A; Phường B, Tổ 2' -> ('Phường A', 'Phường B', 'Tổ 2'), bỏ phần trống."""
    phan = [p.strip() for p in re.split(r'[;,\n]', chuoi)]
    return tuple(compress(phan, [len(p) > 0 for p in phan]))


def doc_csv_doi(du_lieu):
    """Bytes của tệp CSV -> [(tên đội, SĐT, phương tiện, ghi chú, (khu vực, ...))]. Bỏ dòng không có tên đội."""
    cac_dong = nhap_ds.doc_bang(du_lieu, COT_DOI, 1)
    co_ten = [len(o[0]) > 0 for o in cac_dong]
    return [(o[0], chuan_hoa_sdt(o[1]), o[2], o[4], tach_khu_vuc(o[3])) for o in compress(cac_dong, co_ten)]


def _ghi(cn, cac_doi):
    # Hai dòng cùng tên: thông tin lấy dòng sau, khu vực phụ trách gộp cả hai.
    cn.executemany('INSERT OR REPLACE INTO doi (ten, sdt, phuong_tien, ghi_chu) VALUES (?, ?, ?, ?)',
                   [d[:4] for d in cac_doi])
    cn.executemany('INSERT OR IGNORE INTO doi_phu_trach (ten_doi, khu_vuc) VALUES (?, ?)',
                   [(d[0], k) for d in cac_doi for k in d[4]])
    cn.commit()


def nhap_doi(cn, cac_doi):
    """Thay cả danh sách đội bằng danh sách mới. Hộ đã giao đội vẫn giữ tên đội đã giao. Trả về số đội."""
    cn.execute('DELETE FROM doi_phu_trach')
    cn.execute('DELETE FROM doi')
    _ghi(cn, cac_doi)
    return cn.execute('SELECT COUNT(*) FROM doi').fetchone()[0]


def nhap_tep_doi(cn, duong_dan):
    with open(duong_dan, 'rb') as tep:
        return nhap_doi(cn, doc_csv_doi(tep.read()))


def them_doi(cn, ten, khu_vuc):
    """Thêm một đội tới sau (ví dụ đội của quân đội được tăng cường), hoặc thêm khu vực cho đội đã có. Đội đã có
    giữ nguyên số điện thoại, phương tiện, ghi chú (trước 17/12/2026 bị xoá trắng). Đội khác giữ nguyên."""
    cn.execute("INSERT OR IGNORE INTO doi (ten, sdt, phuong_tien, ghi_chu) VALUES (?, '', '', '')", (ten,))
    cn.executemany('INSERT OR IGNORE INTO doi_phu_trach (ten_doi, khu_vuc) VALUES (?, ?)',
                   [(ten, k) for k in tach_khu_vuc(khu_vuc)])
    cn.commit()


def danh_sach(cn, khu_vuc_dang_chon=()):
    """khu_vuc_dang_chon: [(phường/xã, thôn/tổ)] của các hộ trong vùng đang khoanh. Trả về [Doi] theo thứ tự gợi ý."""
    cac_doi = cn.execute(
        'SELECT d.ten, d.sdt, d.phuong_tien, '
        '(SELECT COUNT(*) FROM ho h WHERE h.doi = d.ten AND h.trang_thai = ?) FROM doi d ORDER BY d.ten',
        (tt.DA_GIAO_DOI,)).fetchall()
    phu_trach = cn.execute('SELECT ten_doi, khu_vuc FROM doi_phu_trach ORDER BY ten_doi, rowid').fetchall()
    theo_doi = [(ten, tuple(k for _, k in nhom)) for ten, nhom in groupby(phu_trach, key=lambda r: r[0])]
    ten_co_khu_vuc = [ten for ten, _ in theo_doi]
    cac_ho = [(ten_khu_vuc(px), ten_khu_vuc(thon)) for px, thon in khu_vuc_dang_chon]

    def khu_vuc_cua(ten):
        return (theo_doi + [(ten, ())])[(ten_co_khu_vuc + [ten]).index(ten)][1]

    def so_khop(khu_vuc):
        khoa = tuple(ten_khu_vuc(k) for k in khu_vuc)
        return sum(int(px in khoa or thon in khoa) for px, thon in cac_ho)

    ket_qua = [Doi(ten, sdt, phuong_tien, '; '.join(khu_vuc_cua(ten)), dang_giu, so_khop(khu_vuc_cua(ten)))
               for ten, sdt, phuong_tien, dang_giu in cac_doi]
    return sorted(ket_qua, key=lambda d: (-d.khop, d.dang_giu, d.ten))


def mo_ta(d):
    """Một dòng trong ô chọn đội: 'Đội Tây 1 · cùng khu vực · giữ 1 hộ'. Viết bằng chữ, không dùng ký hiệu
    như ngôi sao: phông chữ trên vài máy không có ký hiệu đó và sẽ hiện ô trống."""
    return '%s%s · giữ %d hộ' % (d.ten, ('', ' · cùng khu vực')[int(d.khop > 0)], d.dang_giu)


def mo_ta_ngan(d):
    """Dòng trong ô chọn đội phát đồ cứu trợ: 'Đội Tây 1 · cùng khu vực' (không kèm số hộ đang giữ)."""
    return d.ten + ('', ' · cùng khu vực')[int(d.khop > 0)]
