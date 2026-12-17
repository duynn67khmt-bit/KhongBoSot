"""Đo tốc độ (test bench) với một xã giả lập: 3.000 hộ ở 4 phường, 750 tin, 30 đội, 1.000 lần phát cứu trợ.

Chạy:  python -m kiem_thu.do_toc_do          bản đầy đủ
       python -m kiem_thu.do_toc_do --nho    bản nhỏ (300 hộ, 75 tin, 100 lần phát), bộ kiểm thử dùng bản này

Mỗi việc chạy nhiều lần; in trung vị, lần chậm nhất và giới hạn. Giới hạn là mức người trực còn thấy nhanh
trên một máy yếu, không phải con số đo được trên máy nhanh. Mã thoát 1 nếu có việc có trung vị vượt giới hạn
(kiem_thu/gioi_han.py); lần chậm nhất chỉ để xem, vì một lần giật của máy CI dùng chung không phải lỗi của mã.
Dữ liệu sinh theo công thức cố định (không ngẫu nhiên), nên lần nào cũng đo trên đúng một bộ dữ liệu.
"""
import os
import platform
import shutil
import sqlite3
import sys
import tempfile
import time
from statistics import median

from loi import bao_cao, csdl, cuu_tro, doi_cuu_ho, nhan_tin, nhap_ds, tach_tin, xep_hang
from loi import trang_thai as tt
from kiem_thu.gioi_han import vuot_gioi_han

# In tiếng Việt được cả khi đầu ra bị chuyển vào tệp (Windows dùng cp1252). IDLE không có reconfigure thì bỏ qua.
getattr(sys.stdout, 'reconfigure', lambda **_: None)(encoding='utf-8')

SO_HO, SO_TIN, SO_LAN = ((3000, 750, 20), (300, 75, 3))[int('--nho' in sys.argv[1:])]
T_BAT_DAU = '2026-12-16 06:00:00'
BAY_GIO = '2026-12-16 10:00:00'
VUNG = ('vùng trũng', 'ven sông', 'chân đồi')
PHUONG = ('Phường Nha Trang', 'Phường Bắc Nha Trang', 'Phường Tây Nha Trang', 'Phường Nam Nha Trang')
SO_DOI = 30
MAU_TIN = ('Cứu, nước tới mái, nhà có cụ già, gọi %s', 'nhà %s an toàn rồi', 'nước vào sân, có cháu nhỏ, %s',
           'ba bau sap sinh, nuoc ngap 1m5, sdt %s')


def tep_csv(so_ho):
    dong = ['Mã hộ,Họ tên,Số điện thoại,Thôn,Phường/Xã,Số nhân khẩu,Người già,Trẻ nhỏ,Bà bầu,Loại vùng,Mức nguy cơ']
    dong += ['H%04d,Chủ hộ %d,0120%06d,Thôn %d,%s,%d,%d,%d,%d,%s,%d' % (
        i, i, i, i % 12, PHUONG[i % 4], 1 + i % 6, int(i % 3 == 0), int(i % 4 == 0), int(i % 29 == 0), VUNG[i % 3],
        1 + i % 3) for i in range(1, so_ho + 1)]
    return '\n'.join(dong).encode('utf-8')


def tin(k):
    return MAU_TIN[k % 4] % ('0120%06d' % (1 + k * 4))


def do(viec, so_lan):
    """Chạy viec() so_lan lần, trả về danh sách mili giây."""
    lan = []
    for _ in range(so_lan):
        bat_dau = time.perf_counter()
        viec()
        lan.append((time.perf_counter() - bat_dau) * 1000)
    return lan


def xa_moi():
    cn = csdl.mo(':memory:', T_BAT_DAU)
    csdl.bat_dau_dot_lu(cn, T_BAT_DAU)
    return cn


def nhap_vao_xa_moi():
    moi = xa_moi()
    csdl.nhap_ho(moi, nhap_ds.doc_csv(DU_LIEU))
    moi.close()


def so(n):
    """3000 → '3.000' theo cách viết số của tiếng Việt."""
    return '{:,}'.format(n).replace(',', '.')


DU_LIEU = tep_csv(SO_HO)
CAC_TIN = [tin(k) for k in range(SO_TIN)]
SO_LAN_PHAT = SO_HO // 3
cn = xa_moi()
csdl.nhap_ho(cn, nhap_ds.doc_csv(DU_LIEU))
# 30 đội, mỗi đội phụ trách một hoặc hai phường; 50 hộ đang chọn trải đều 4 phường.
doi_cuu_ho.nhap_doi(cn, [('Đội %02d' % k, '0129%06d' % k, 'xuồng', '', PHUONG[k % 4:k % 4 + 1 + k % 2])
                         for k in range(1, SO_DOI + 1)])
VUNG_50 = cn.execute('SELECT phuong_xa, thon FROM ho ORDER BY ma_ho LIMIT 50').fetchall()
thu_muc = tempfile.mkdtemp()

# (việc, danh sách mili giây, giới hạn mili giây). Việc "ghi nhận tin" thêm tin vào cn nên chỉ chạy một lượt,
# và chạy trước các việc đọc để danh sách ưu tiên được đo khi đã có đủ tin.
ket_qua = (
    ('Tách một tin (trung bình trên %s tin)' % so(SO_TIN),
     [t / SO_TIN for t in do(lambda: [tach_tin.phan_tich(m) for m in CAC_TIN], SO_LAN)], 5),
    ('Nhập %s hộ từ tệp CSV' % so(SO_HO), do(nhap_vao_xa_moi, max(3, SO_LAN // 4)), 3000),
    ('Ghi nhận %s tin và gắn vào hộ' % so(SO_TIN),
     do(lambda: [nhan_tin.ghi_nhan_tin(cn, m, (tt.CAN_CUU, tt.AN_TOAN, tt.CAN_CUU, tt.KET)[k % 4],
                                       '2026-12-16 09:%02d:00' % (k % 60)) for k, m in enumerate(CAC_TIN)], 1), 3000),
    ('Ghi %s lần phát cứu trợ' % so(SO_LAN_PHAT),
     do(lambda: [cuu_tro.ghi(cn, 'H%04d' % (1 + 3 * i), 1 + i % 7, 1 + i % 3, 'Đội %02d' % (1 + i % SO_DOI),
                             '2026-12-16 08:%02d:00' % (i % 60)) for i in range(SO_LAN_PHAT)], 1), 3000),
    ('Làm mới danh sách ưu tiên', do(lambda: xep_hang.bang_uu_tien(cn, BAY_GIO, 0), SO_LAN), 1000),
    ('Tìm theo vùng "thon 3"', do(lambda: xep_hang.bang_uu_tien(cn, BAY_GIO, 0, 'thon 3'), SO_LAN), 1000),
    ('Làm mới danh sách cứu trợ', do(lambda: cuu_tro.bang(cn, BAY_GIO), SO_LAN), 1000),
    ('Gợi ý đội cho 50 hộ đang chọn (%d đội)' % SO_DOI, do(lambda: doi_cuu_ho.danh_sach(cn, VUNG_50), SO_LAN), 200),
    ('Báo cáo dán Zalo', do(lambda: bao_cao.van_ban(cn, BAY_GIO, 10), SO_LAN), 1000),
    ('Xuất CSV danh sách đang hiện', do(lambda: bao_cao.ghi_csv(cn, BAY_GIO, os.path.join(thu_muc, 'ds.csv')),
                                       max(3, SO_LAN // 4)), 3000),
)
shutil.rmtree(thu_muc, True)


def ms(x):
    return ('%.2f' % x).replace('.', ',')


print('Đo tốc độ – xã giả lập %s hộ, %s tin, %d đội, %s lần phát cứu trợ' % (so(SO_HO), so(SO_TIN), SO_DOI,
                                                                         so(SO_LAN_PHAT)))
print('Máy: %s | Python %s | SQLite %s' % (platform.platform(), platform.python_version(), sqlite3.sqlite_version))
print('%-42s %12s %12s %10s   %s' % ('Việc', 'Trung vị', 'Chậm nhất', 'Giới hạn', 'Kết luận'))
vuot = [vuot_gioi_han(lan, gioi_han) for _, lan, gioi_han in ket_qua]
for (viec, lan, gioi_han), qua in zip(ket_qua, vuot):
    print('%-42s %9s ms %9s ms %7d ms   %s' % (viec, ms(median(lan)), ms(max(lan)), gioi_han,
                                              ('ĐẠT', 'VƯỢT GIỚI HẠN')[int(qua)]))
print('%d/%d việc đạt giới hạn.' % (len(vuot) - sum(vuot), len(vuot)))
cn.close()
sys.exit(int(any(vuot)))
