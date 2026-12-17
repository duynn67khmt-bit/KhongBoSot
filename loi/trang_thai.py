"""Trạng thái của hộ và bảng chuyển trạng thái.

Không có if/else: được chuyển hay không do bảng DUOC_CHUYEN quyết định
(bảng này được chép vào CSDL, câu SQL tự kiểm tra bằng EXISTS).
"""
from itertools import compress

CHUA_CO_TIN, AN_TOAN, CAN_CUU, DA_GIAO_DOI, DA_CUU = 0, 1, 2, 3, 4
# Kẹt, tạm an toàn: người trực đã xác nhận hộ an toàn TẠI LÚC HỎI nhưng chưa cứu ra được (nước chảy xiết,
# đường bị chia cắt...). Xác nhận đó chỉ có hạn: quá trong_so.GIO_HOI_LAI_KET giờ mà chưa hỏi lại thì hộ
# lên đầu nhóm "Chưa có tin" (xem xep_hang). Mã 5 thêm sau, nên mã cũ trong CSDL giữ nguyên nghĩa.
KET = 5

# (mã, tên, thứ tự trên bảng ưu tiên, có hiện trên bảng ưu tiên hay không)
BANG_TRANG_THAI = (
    (CAN_CUU, 'Cần cứu', 1, 1),
    (CHUA_CO_TIN, 'Chưa có tin', 2, 1),
    (KET, 'Kẹt, tạm an toàn', 3, 1),
    (DA_GIAO_DOI, 'Đã giao đội', 4, 1),
    (AN_TOAN, 'An toàn', 5, 0),
    (DA_CUU, 'Đã cứu', 6, 0),
)

# (từ, đến): những bước chuyển được phép. Về "Chưa có tin" chỉ bằng nút "Bắt đầu đợt lũ mới".
DUOC_CHUYEN = (
    (CHUA_CO_TIN, AN_TOAN), (CHUA_CO_TIN, CAN_CUU), (CHUA_CO_TIN, DA_GIAO_DOI), (CHUA_CO_TIN, DA_CUU),
    (AN_TOAN, AN_TOAN), (AN_TOAN, CAN_CUU), (AN_TOAN, DA_GIAO_DOI),
    (CAN_CUU, AN_TOAN), (CAN_CUU, CAN_CUU), (CAN_CUU, DA_GIAO_DOI), (CAN_CUU, DA_CUU),
    (DA_GIAO_DOI, AN_TOAN), (DA_GIAO_DOI, CAN_CUU), (DA_GIAO_DOI, DA_GIAO_DOI), (DA_GIAO_DOI, DA_CUU),
    (DA_CUU, AN_TOAN), (DA_CUU, CAN_CUU),
    # Ai cũng có thể bị kẹt; từ "Kẹt" đi tiếp được mọi nơi, trừ về "Chưa có tin". Kẹt -> Kẹt là xác nhận lại.
    (CHUA_CO_TIN, KET), (AN_TOAN, KET), (CAN_CUU, KET), (DA_GIAO_DOI, KET), (DA_CUU, KET),
    (KET, KET), (KET, CAN_CUU), (KET, DA_GIAO_DOI), (KET, AN_TOAN), (KET, DA_CUU),
)


def ten(ma):
    """Tên trạng thái để hiện cho người dùng: ten(KET) -> 'Kẹt, tạm an toàn'."""
    return next(compress([b[1] for b in BANG_TRANG_THAI], [b[0] == ma for b in BANG_TRANG_THAI]))


_DUOC_PHEP = ('EXISTS (SELECT 1 FROM chuyen_trang_thai c '
              'WHERE c.tu = ho.trang_thai AND c.den = ?)')


def chuyen(cn, ma_ho, den, thoi_diem, ghi_chu):
    """Đổi trạng thái hộ nếu bảng cho phép. Trả về số hộ đã đổi (0 hoặc 1)."""
    # Ghi nhật ký trước (để giữ trạng thái cũ), rồi mới đổi. Cả hai cùng điều kiện "được phép".
    cn.execute('INSERT INTO nhat_ky (thoi_diem, ma_ho, tu, den, ghi_chu) '
               'SELECT ?, ma_ho, trang_thai, ?, ? FROM ho WHERE ma_ho = ? AND ' + _DUOC_PHEP,
               (thoi_diem, den, ghi_chu, ma_ho, den))
    # Rời "Đã giao đội" (trừ khi đã cứu) thì bỏ tên đội cũ: tên đội còn hiện thì người đọc tưởng đội đang tới.
    con_tro = cn.execute('UPDATE ho SET trang_thai = ?, lan_cuoi = ?, doi = substr(doi, 1, 1000 * (? IN (?, ?))) '
                         'WHERE ma_ho = ? AND ' + _DUOC_PHEP,
                         (den, thoi_diem, den, DA_GIAO_DOI, DA_CUU, ma_ho, den))
    cn.commit()
    return con_tro.rowcount


def giao_doi(cn, ma_ho, doi, thoi_diem):
    """Chuyển hộ sang 'Đã giao đội' và ghi tên đội (chỉ khi bước chuyển được phép)."""
    so = chuyen(cn, ma_ho, DA_GIAO_DOI, thoi_diem, 'giao ' + doi)
    cn.execute('UPDATE ho SET doi = ? WHERE ma_ho = ? AND trang_thai = ?', (doi, ma_ho, DA_GIAO_DOI))
    cn.commit()
    return so
