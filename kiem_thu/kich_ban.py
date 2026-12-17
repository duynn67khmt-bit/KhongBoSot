"""Kịch bản cố định cho phần kiểm tra đầu ra (kiem_thu/test_dau_ra.py và python -m kiem_thu.so_dau_ra).

Một buổi trực giả lập: nhập 40 hộ mẫu (4 phường của Nha Trang theo bản đồ mới) và 6 đội cứu hộ lúc 06:00,
nhận 7 tin (trong đó một tin "kẹt, tạm an toàn"), tạo một hộ ngoài danh sách, giao hộ H005 cho đội đứng đầu
gợi ý, phát đồ cứu trợ lúc 11:00 và 11:30, rồi đến 15:00 đội báo đã cứu H005. Mọi giờ đều cho sẵn, không đọc
đồng hồ máy, nên chạy ở đâu, bản Python nào, đầu ra cũng phải giống hệt bản mẫu trong kiem_thu/dau_ra_mau/.
Dữ liệu là giả lập, không phải người thật.
"""
import csv
import os
import shutil
import tempfile
from pathlib import Path

from loi import bao_cao, csdl, cuu_tro, doi_cuu_ho, nhan_tin, nhap_ds, tach_tin, xep_hang
from loi import trang_thai as tt
from kiem_thu.mau import doc_bang

GOC = Path(__file__).resolve().parent.parent
MAU = GOC / 'kiem_thu' / 'dau_ra_mau'
HO_MAU = GOC / 'du_lieu_mau' / 'ho_mau.csv'
DOI_MAU = GOC / 'du_lieu_mau' / 'doi_cuu_ho_mau.csv'
TIN_MAU = GOC / 'du_lieu_mau' / 'tin_mau_co_nhan.csv'
T_BAT_DAU = '2026-12-14 06:00:00'
LUC_10H = '2026-12-14 10:00:00'
LUC_16H = '2026-12-14 16:00:00'

# (lúc, loại tin, nội dung) theo đúng thứ tự tin về bàn trực
TIN_BUOI_SANG = (
    ('2026-12-14 09:00:00', tt.CAN_CUU, 'Cứu, nước tới mái, nhà có 2 cụ già, 0120 000 105'),
    ('2026-12-14 09:10:00', tt.AN_TOAN, 'Nhà 0120000104 an toàn'),
    ('2026-12-14 09:20:00', tt.CAN_CUU, 'khách du lịch 3 người kẹt ở homestay, gọi 0129 777 001'),
    ('2026-12-14 09:40:00', tt.CAN_CUU, 'nước vào sân rồi, nhà có cháu nhỏ, 0120000111'),
    ('2026-12-14 09:50:00', tt.AN_TOAN, 'nhà 0120000120 ổn, cảm ơn'),
    ('2026-12-14 09:58:00', tt.CAN_CUU, 'ai cứu với, nước lên nhanh quá'),
    ('2026-12-14 09:59:00', tt.KET, 'Nhà 0120000107 kẹt trên gác, đường bị chia cắt, 2 cụ tạm ổn'),
)


def _van_ban(dong):
    return ('\n'.join(dong) + '\n').encode('utf-8')


def _dong_bang(d):
    return '%2d | %-6s | %-24s | %-12s | điểm %2d | %5.1f giờ | %s | %s' % (
        d.thu_hang, d.ma_ho, d.chu_ho, d.ten_trang_thai, d.diem, d.gio, d.ly_do, d.doi)


def _bang(cn, luc, chi_hien_can_xu_ly, tim=''):
    return _van_ban([_dong_bang(d) for d in xep_hang.bang_uu_tien(cn, luc, chi_hien_can_xu_ly, tim)])


def _tach_tin():
    cac_tin = [hang[0] for hang in doc_bang(TIN_MAU)[1:]]
    ket_qua = [(i + 1, tin, tach_tin.phan_tich(tin)) for i, tin in enumerate(cac_tin)]
    return _van_ban(['#%02d %s\n    sđt=%s người=%d già=%d trẻ=%d bầu=%d liệt=%d một_mình=%d nguy_cấp=%d điểm=%d' % (
        i, tin, ' '.join(k.sdt) or '-', k.so_nguoi, k.gia, k.tre, k.bau, k.liet, k.mot_minh, k.nguy_cap, k.diem)
        for i, tin, k in ket_qua])


def _doc_tep_ghi_ra(ham_ghi):
    thu_muc = tempfile.mkdtemp()
    duong_dan = os.path.join(thu_muc, 'tep.csv')
    ham_ghi(duong_dan)
    noi_dung = Path(duong_dan).read_bytes()
    shutil.rmtree(thu_muc, True)
    return noi_dung


def _csv(cn, luc):
    return _doc_tep_ghi_ra(lambda duong_dan: bao_cao.ghi_csv(cn, luc, duong_dan))


def _goi_y_doi(cac_doi):
    return _van_ban(['%d. %s | phụ trách: %s | khớp %d hộ' % (i + 1, doi_cuu_ho.mo_ta(d), d.khu_vuc, d.khop)
                     for i, d in enumerate(cac_doi)])


def _cuu_tro(cn, luc):
    return _van_ban(['%2d | %-6s | %-17s | kẹt %d | chờ %4.1f giờ | %d lần%s' % (
        d.thu_hang, d.ma_ho, d.ten_trang_thai, d.ket, d.gio, d.so_lan, ('', ', gần nhất ' + d.lan_cuoi)[int(d.so_lan > 0)])
        for d in cuu_tro.bang(cn, luc)] + [cuu_tro.tom_tat(cn, luc)])


def tao_dau_ra():
    """Chạy kịch bản, trả về các cặp (tên tệp mẫu, nội dung bytes)."""
    cn = csdl.mo(':memory:', T_BAT_DAU)
    csdl.bat_dau_dot_lu(cn, T_BAT_DAU)
    nhap_ds.nhap_tep(cn, str(HO_MAU))
    doi_cuu_ho.nhap_tep_doi(cn, str(DOI_MAU))
    ma_tin = [nhan_tin.ghi_nhan_tin(cn, noi_dung, loai, luc)[0] for luc, loai, noi_dung in TIN_BUOI_SANG]
    nhan_tin.tao_ho_tu_tin(cn, ma_tin[2], '2026-12-14 09:30:00')
    # Người trực chọn H005 (Phường Tây Nha Trang): ô chọn đội xếp đội cùng khu vực lên đầu; giao cho đội đầu tiên.
    h005 = cn.execute("SELECT phuong_xa, thon FROM ho WHERE ma_ho = 'H005'").fetchall()
    goi_y = doi_cuu_ho.danh_sach(cn, h005)
    tt.giao_doi(cn, 'H005', goi_y[0].ten, '2026-12-14 09:45:00')
    sang = (
        ('uu_tien_10h.txt', _bang(cn, LUC_10H, 1)),
        ('tin_chua_khop_10h.txt', _van_ban(['tin %d | %s | điểm %d | sđt %s | %d người | %s' % (
            m.ma_tin, m.thoi_diem, m.diem, m.sdt or '-', m.so_nguoi, m.noi_dung) for m in nhan_tin.tin_chua_khop(cn)])),
        ('bao_cao_zalo_10h.txt', _van_ban([bao_cao.van_ban(cn, LUC_10H, 10)])),
        ('danh_sach_10h.csv', _csv(cn, LUC_10H)),
        ('goi_y_doi_h005.txt', _goi_y_doi(goi_y)),
    )
    cuu_tro.ghi(cn, 'H007', 1, 2, 'Đội Tây Nha Trang 2', '2026-12-14 11:00:00')     # 2 thùng nước cho hộ kẹt
    cuu_tro.ghi(cn, 'H001', 2, 4, 'Đội cơ động', '2026-12-14 11:30:00')             # 4 suất lương thực
    tt.chuyen(cn, 'H005', tt.DA_CUU, '2026-12-14 15:00:00', goi_y[0].ten + ' báo đã đưa ra điểm sơ tán')
    chieu = (
        ('uu_tien_16h.txt', _bang(cn, LUC_16H, 0)),
        ('tim_ben_cu_16h.txt', _bang(cn, LUC_16H, 0, 'ben cu')),
        ('nhat_ky.txt', _van_ban(['%s | %-6s | %s → %s | %s' % dong for dong in reversed(csdl.nhat_ky(cn, 500))])),
        ('cuu_tro_16h.txt', _cuu_tro(cn, LUC_16H)),
        ('nhat_ky_cuu_tro.csv', _doc_tep_ghi_ra(lambda duong_dan: cuu_tro.ghi_csv(cn, duong_dan))),
    )
    nhap = (('nhap_ho.txt', _van_ban([' | '.join(str(o) for o in h) for h in nhap_ds.doc_csv(HO_MAU.read_bytes())])),
            ('tach_tin.txt', _tach_tin()))
    cn.close()
    return nhap + sang + chieu
