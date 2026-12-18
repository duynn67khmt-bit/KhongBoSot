"""Kiểm tra độ ổn định ngay trên máy này: gõ thẳng trong PowerShell hay cửa sổ lệnh, không cần mạng.

Giống "cargo test" / "cargo bench" của Rust, mỗi bước chạy riêng được:
  python kiem_tra.py              chạy tất cả các bước dưới đây, theo thứ tự
  python kiem_tra.py test         bài kiểm thử tự động (gồm cả kiểm tra đầu ra)
  python kiem_tra.py dau_ra       đầu ra của kịch bản cố định khớp bản mẫu đã duyệt
  python kiem_tra.py bench        đo tốc độ với xã giả lập 3.000 hộ, 750 tin, 30 đội, 1.000 lần phát cứu trợ
  python kiem_tra.py quy_tac      quét quy tắc: không if/else, dict, set, JSON, gọi API
  python kiem_tra.py giao_dien    mở cửa sổ thật, bấm thử mọi chức năng rồi tự đóng
Ghép nhiều bước được:  python kiem_tra.py test bench
Cảnh báo của Python cũng tính là lỗi (-W error). Cuối cùng in ĐẠT/LỖI cho từng bước.
Mã thoát: 0 nếu mọi bước đạt, 1 nếu có bước lỗi, 2 nếu gõ sai tên bước (PowerShell: $LASTEXITCODE).
"""
import platform
import sqlite3
import subprocess
import sys
from itertools import compress
from pathlib import Path

GOC = Path(__file__).resolve().parent
sys.path.insert(0, str(GOC))

from cong_cu.ly_do_thoat import ly_do  # noqa: E402  (cần sys.path ở trên)

BUOC = (('test', 'Bài kiểm thử tự động (gồm kiểm tra đầu ra)', ('-m', 'unittest', 'discover', '-s', 'kiem_thu', '-t', '.')),
        ('dau_ra', 'Đầu ra khớp bản mẫu đã duyệt', ('-m', 'kiem_thu.so_dau_ra')),
        ('bench', 'Tốc độ với xã giả lập 3.000 hộ, 750 tin, 1.000 lần phát cứu trợ', ('-m', 'kiem_thu.do_toc_do')),
        ('quy_tac', 'Quét quy tắc: không if/else, dict, set, JSON, API', ('quet_quy_tac.py',)),
        ('giao_dien', 'Giao diện thật: mở cửa sổ, bấm thử mọi chức năng', ('cong_cu/thu_giao_dien_that.py',)))
TEN = tuple(b[0] for b in BUOC)
KET_LUAN = ('LỖI', 'ĐẠT')

# In tiếng Việt được cả khi đầu ra bị chuyển vào tệp. IDLE không có reconfigure thì bỏ qua.
getattr(sys.stdout, 'reconfigure', lambda **_: None)(encoding='utf-8')

chon = sys.argv[1:] or list(TEN)
go_sai = list(compress(chon, (c not in TEN for c in chon)))


def dung_vi_go_sai():
    print('Không có bước: %s' % ', '.join(go_sai))
    print('Các bước: %s. Không ghi tên bước nào thì chạy tất cả.' % ', '.join(TEN))
    sys.exit(2)


(lambda: None, dung_vi_go_sai)[int(len(go_sai) > 0)]()

print('Máy: %s | Python %s (%s) | SQLite %s' % (platform.platform(), platform.python_version(), sys.executable,
                                                sqlite3.sqlite_version))
duoc_chon = list(compress(BUOC, (b[0] in chon for b in BUOC)))
ma_thoat = []
for _, ten, tham_so in duoc_chon:
    print('\n===== %s =====' % ten, flush=True)
    ma_thoat.append(subprocess.run((sys.executable, '-W', 'error', '-X', 'faulthandler') + tham_so,
                                   cwd=str(GOC)).returncode)

print('\n===== KẾT QUẢ =====')
for (_, ten, _), ma in zip(duoc_chon, ma_thoat):
    print('  %s  %s' % (KET_LUAN[int(ma == 0)], ten))
    for dong in compress(('       -> %s' % ly_do(ma),), (ma != 0,)):
        print(dong)
sys.exit(int(any(ma_thoat)))
