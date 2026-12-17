"""Trọng số ưu tiên. Gom về một chỗ để dễ giải thích và dễ chỉnh."""

NGUY_CAP = 4      # tin có dấu hiệu nguy hiểm tức thời (ngập mái, cô lập, sạt lở...)
# Bà bầu, người liệt hay có bệnh được ưu tiên ngang người già và trẻ em (tác giả quyết định ngày 17/12/2026).
LIET = 2          # người liệt, khuyết tật, bệnh nặng
BAU = 2           # bà bầu, sản phụ
TRE = 2           # trẻ nhỏ
GIA = 2           # người già
MOT_MINH = 3      # người già ở một mình (cộng thêm, ngoài điểm người già)
DONG_NGUOI = 1    # tin báo từ 5 người trở lên
VUNG = 1          # nhân với mức nguy cơ của vùng (1, 2, 3) trong danh sách hộ

GIO_HOI_LAI = 6   # hộ báo an toàn quá số giờ này thì hiện lại để hỏi lại
GIO_HOI_LAI_KET = 1.5   # hộ kẹt, tạm an toàn: quá số giờ này mà chưa hỏi lại thì coi như chưa có tin
GIO_HOI_LAI_GIAO_DOI = 1.5   # hộ đã giao đội: quá số giờ này chưa có tin thì lên đầu nhóm "Chưa có tin", hỏi lại đội
