"""Quét toàn bộ dự án theo quy tắc: không if/else, không dict/set, không JSON, không API.

Chạy:  python quet_quy_tac.py
"""
import sys
from pathlib import Path

from cong_cu.kiem_tra_quy_tac import chay

# In tiếng Việt được cả khi đầu ra bị chuyển vào tệp. IDLE không có reconfigure thì bỏ qua.
getattr(sys.stdout, 'reconfigure', lambda **_: None)(encoding='utf-8')
sys.exit(min(chay(Path(__file__).resolve().parent), 1))
