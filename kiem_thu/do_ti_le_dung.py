"""Đo tỉ lệ tách đúng trên bộ tin có nhãn.

Chạy:  python -m kiem_thu.do_ti_le_dung
       python -m kiem_thu.do_ti_le_dung duong/dan/bo_tin_cua_ban.csv

Tệp CSV có các cột: noi_dung, sdt (cách nhau bởi dấu cách), so_nguoi, gia, tre, bau,
liet, mot_minh, nguy_cap. Nhãn là điều một người trực đọc tin sẽ ghi lại. Tệp lưu kiểu nào cũng được: tệp mẫu là
UTF-16 ngăn bằng tab (mở thẳng bằng Excel), tệp sửa trong Excel rồi lưu "CSV UTF-8" thì ngăn bằng dấu phẩy.
"""
import sys
from itertools import compress
from pathlib import Path

from loi import tach_tin
from kiem_thu.mau import doc_bang

TRUONG = ('sdt', 'so_nguoi', 'gia', 'tre', 'bau', 'liet', 'mot_minh', 'nguy_cap')
MAC_DINH = Path(__file__).resolve().parent.parent / 'du_lieu_mau' / 'tin_mau_co_nhan.csv'


def doc_nhan(duong_dan):
    hang = doc_bang(duong_dan)[1:]
    return [(h[0], tuple(sorted(h[1].split())), *[int(o) for o in h[2:9]]) for h in hang]


def so_sanh(mau):
    """Trả về tuple 0/1 cho từng trường: 1 = máy tách đúng như nhãn."""
    kq = tach_tin.phan_tich(mau[0])
    may = (kq.sdt, kq.so_nguoi, kq.gia, kq.tre, kq.bau, kq.liet, kq.mot_minh, kq.nguy_cap)
    return tuple(int(a == b) for a, b in zip(may, mau[1:]))


def chay(duong_dan):
    bo_mau = doc_nhan(duong_dan)
    ket_qua = [so_sanh(m) for m in bo_mau]
    tong = len(bo_mau)
    print('Bộ tin: %s (%d tin)' % (duong_dan, tong))
    for i, ten in enumerate(TRUONG):
        dung = sum(k[i] for k in ket_qua)
        print('  %-9s đúng %2d/%d = %5.1f%%' % (ten, dung, tong, 100.0 * dung / max(tong, 1)))
    dung_het = sum(int(sum(k) == len(TRUONG)) for k in ket_qua)
    print('  Đúng toàn bộ mọi trường: %d/%d = %.1f%%' % (dung_het, tong, 100.0 * dung_het / max(tong, 1)))
    sai = list(compress(range(tong), [sum(k) < len(TRUONG) for k in ket_qua]))
    print('Các tin tách sai (số thứ tự, trường sai):')
    for i in sai:
        truong_sai = list(compress(TRUONG, [x == 0 for x in ket_qua[i]]))
        print('  #%d %s' % (i + 1, ', '.join(truong_sai)))
    return dung_het, tong


# In tiếng Việt được cả khi đầu ra bị chuyển vào tệp (Windows dùng cp1252). IDLE không có reconfigure thì bỏ qua.
getattr(sys.stdout, 'reconfigure', lambda **_: None)(encoding='utf-8')
chay((sys.argv[1:] + [str(MAC_DINH)])[0])
