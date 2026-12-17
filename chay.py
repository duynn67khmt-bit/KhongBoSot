"""Chạy phần mềm Không Bỏ Sót:  python chay.py

Dữ liệu lưu ở du_lieu/khong_bo_sot.db ngay trong thư mục này (không lên mạng).
"""
import tkinter
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

from giao_dien.cua_so import tao_ung_dung
from loi import csdl

THU_MUC_DU_LIEU = Path(__file__).resolve().parent / 'du_lieu'
THU_MUC_DU_LIEU.mkdir(exist_ok=True)


def bay_gio():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


ket_noi = csdl.mo(str(THU_MUC_DU_LIEU / 'khong_bo_sot.db'), bay_gio())
tao_ung_dung(tkinter, ttk, messagebox, filedialog, simpledialog, ket_noi, bay_gio).goc.mainloop()
