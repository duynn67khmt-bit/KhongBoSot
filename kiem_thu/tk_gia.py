"""Bản giả lập tối thiểu của tkinter để kiểm thử giao diện trên máy không có màn hình.

Mỗi widget soát tên tuỳ chọn theo danh sách hợp lệ của Tk 8.6. Tuỳ chọn sai,
xoá/chọn dòng không tồn tại, hay chèn trùng mã dòng đều bị ghi vào LOI
(trên Tk thật những lỗi này làm chương trình dừng).
Chỉ dùng để kiểm thử; phần mềm thật chạy với tkinter thật.
"""
from itertools import compress

LOI = []

TUY_CHON_PACK = ('side', 'fill', 'expand', 'padx', 'pady', 'ipadx', 'ipady', 'anchor', 'before', 'after')


def _soat(ten, cho_phep, tuy_chon):
    ten_tuy_chon = list(tuy_chon)
    LOI.extend((ten, k) for k in compress(ten_tuy_chon, [k not in cho_phep for k in ten_tuy_chon]))


class _Widget:
    CHO_PHEP = ()

    def __init__(self, cha=None, **tuy_chon):
        _soat(type(self).__name__, self.CHO_PHEP, tuy_chon)
        self.cha = cha
        self.da_dat = list(tuy_chon.items())

    def configure(self, **tuy_chon):
        _soat(type(self).__name__ + '.configure', self.CHO_PHEP, tuy_chon)
        self.da_dat += list(tuy_chon.items())

    def cget(self, ten):
        gia_tri = [v for _, v in self.da_dat]
        return list(compress(gia_tri, [k == ten for k, _ in self.da_dat]))[-1]

    def pack(self, **tuy_chon):
        _soat('pack', TUY_CHON_PACK, tuy_chon)

    def bind(self, su_kien, ham):
        LOI.extend([('bind', su_kien)] * int(su_kien not in ('<KeyRelease>', '<Return>', '<Double-1>',
                                                             '<<TreeviewSelect>>', '<Control-Return>',
                                                             '<<ComboboxSelected>>')))
        self.cac_gan = getattr(self, 'cac_gan', []) + [(su_kien, ham)]
        self.da_gan = self.cac_gan[0]       # sự kiện gắn đầu tiên (bảng: <<TreeviewSelect>>); mọi sự kiện ở cac_gan

    def pack_propagate(self, co):
        self.giu_kich_thuoc = not co


class Tk(_Widget):
    CHO_PHEP = ('menu', 'background')
    MAN_HINH = (1920, 1080)          # cỡ màn hình giả lập; bài kiểm thử đổi để thử màn hình nhỏ

    def __init__(self):
        super().__init__(None)
        self.hen_gio = []
        self.bo_nho_tam = ''
        self.tieu_de = ''

    def title(self, chu):
        self.tieu_de = chu

    def geometry(self, kich_thuoc):
        self.kich_thuoc = kich_thuoc

    def after(self, mili_giay, ham):
        self.hen_gio.append((mili_giay, ham))

    def clipboard_clear(self):
        self.bo_nho_tam = ''

    def clipboard_append(self, chu):
        self.bo_nho_tam += chu

    def mainloop(self):
        return None

    def minsize(self, rong, cao):
        self.nho_nhat = (rong, cao)

    def winfo_screenwidth(self):
        return self.MAN_HINH[0]

    def winfo_screenheight(self):
        return self.MAN_HINH[1]

    def destroy(self):
        self.da_dong = True

    def option_add(self, mau, gia_tri):
        LOI.extend([('option_add', mau)] * int(not mau.startswith('*')))


class Menu(_Widget):
    CHO_PHEP = ('tearoff', 'font', 'background', 'foreground', 'activebackground', 'activeforeground',
                'relief', 'borderwidth')

    def __init__(self, cha=None, **tuy_chon):
        super().__init__(cha, **tuy_chon)
        self.cac_muc = []

    def add_command(self, label, command, **tuy_chon):
        _soat('Menu.add_command', ('accelerator', 'underline', 'state'), tuy_chon)
        self.cac_muc.append((label, command))

    def add_separator(self):
        self.cac_muc.append(('---', None))

    def add_cascade(self, label, menu):
        self.cac_muc.append((label, menu))


class Text(_Widget):
    CHO_PHEP = ('height', 'width', 'wrap', 'font', 'padx', 'pady', 'relief', 'borderwidth', 'undo')

    def __init__(self, cha=None, **tuy_chon):
        super().__init__(cha, **tuy_chon)
        self.noi_dung = ''

    def get(self, dau, cuoi):
        return self.noi_dung + '\n'      # Tk luôn thêm một dấu xuống dòng ở cuối

    def delete(self, dau, cuoi):
        self.noi_dung = ''

    def insert(self, vi_tri, chu):
        self.noi_dung += chu


class BooleanVar:
    def __init__(self, master=None, value=False):
        self.gia_tri = bool(value)

    def get(self):
        return self.gia_tri

    def set(self, gia_tri):
        self.gia_tri = bool(gia_tri)


class Frame(_Widget):
    CHO_PHEP = ('padding', 'style', 'width', 'height', 'relief', 'borderwidth', 'cursor', 'takefocus')


class LabelFrame(_Widget):
    CHO_PHEP = ('text', 'padding', 'style', 'labelanchor', 'width', 'height', 'relief', 'borderwidth',
                'underline', 'cursor', 'takefocus')


class Separator(_Widget):
    CHO_PHEP = ('orient', 'style', 'cursor', 'takefocus')


class Label(_Widget):
    CHO_PHEP = ('text', 'textvariable', 'style', 'padding', 'wraplength', 'justify', 'anchor', 'font',
                'foreground', 'background', 'width', 'image', 'compound', 'relief', 'underline')


class Button(_Widget):
    CHO_PHEP = ('text', 'command', 'style', 'width', 'state', 'padding', 'image', 'compound',
                'textvariable', 'underline', 'default', 'takefocus', 'cursor')


class Checkbutton(_Widget):
    CHO_PHEP = ('text', 'variable', 'command', 'onvalue', 'offvalue', 'style', 'state', 'width',
                'padding', 'textvariable', 'underline', 'image', 'compound', 'takefocus', 'cursor')


class Entry(_Widget):
    CHO_PHEP = ('width', 'font', 'textvariable', 'style', 'state', 'justify', 'show', 'validate',
                'validatecommand', 'invalidcommand', 'exportselection', 'takefocus', 'cursor',
                'xscrollcommand')

    def __init__(self, cha=None, **tuy_chon):
        super().__init__(cha, **tuy_chon)
        self.noi_dung = ''

    def insert(self, vi_tri, chu):
        self.noi_dung = chu + self.noi_dung

    def delete(self, dau, cuoi):
        self.noi_dung = ''

    def get(self):
        return self.noi_dung


class Spinbox(Entry):
    """ttk.Spinbox: ô số có nút lên/xuống, đọc ghi như Entry."""
    CHO_PHEP = Entry.CHO_PHEP + ('from_', 'to', 'increment', 'wrap', 'format', 'command', 'values')


class Combobox(_Widget):
    """ttk.Combobox chỉ cho bấm chọn (state='readonly')."""
    CHO_PHEP = ('values', 'state', 'width', 'font', 'style', 'height', 'textvariable', 'justify',
                'postcommand', 'exportselection', 'takefocus', 'cursor')

    def __init__(self, cha=None, **tuy_chon):
        super().__init__(cha, **tuy_chon)
        self.chu = ''

    def gia_tri(self):
        """Danh sách đang có (lần đặt 'values' gần nhất)."""
        return tuple(([()] + list(compress([v for _, v in self.da_dat], [k == 'values' for k, _ in self.da_dat])))[-1])

    def current(self, chi_so=None):
        """Không đối số: vị trí của chữ đang hiện trong danh sách (-1 nếu không có). Có đối số: chọn dòng đó."""
        return (self._vi_tri, self._chon)[int(chi_so is not None)](chi_so)

    def _vi_tri(self, _):
        gia_tri = list(self.gia_tri())
        i = (gia_tri + [self.chu]).index(self.chu)
        return i - (len(gia_tri) + 1) * int(i == len(gia_tri))

    def _chon(self, chi_so):
        gia_tri = list(self.gia_tri())
        LOI.extend([('Combobox.current', 'ngoài danh sách %d' % chi_so)] * int(not 0 <= chi_so < len(gia_tri)))
        self.chu = (gia_tri + [''])[min(max(chi_so, 0), len(gia_tri))]

    def get(self):
        return self.chu

    def set(self, chu):
        self.chu = chu


class Scrollbar(_Widget):
    CHO_PHEP = ('orient', 'command', 'style', 'takefocus', 'cursor')

    def set(self, dau, cuoi):
        return None


class Notebook(_Widget):
    CHO_PHEP = ('padding', 'style', 'width', 'height', 'takefocus', 'cursor')

    def __init__(self, cha=None, **tuy_chon):
        super().__init__(cha, **tuy_chon)
        self.cac_trang = []

    def add(self, con, text='', **tuy_chon):
        _soat('Notebook.add', ('padding', 'sticky', 'state', 'image', 'compound', 'underline'), tuy_chon)
        self.cac_trang.append([con, text])

    def tab(self, con, text, **tuy_chon):
        _soat('Notebook.tab', ('state', 'image', 'compound', 'underline'), tuy_chon)
        LOI.extend([('Notebook.tab', 'không có trang')] * int(con not in [t[0] for t in self.cac_trang]))
        self.cac_trang = [[t[0], (t[1], text)[int(t[0] is con)]] for t in self.cac_trang]

    def ten_trang(self, con):
        return list(compress([t[1] for t in self.cac_trang], [t[0] is con for t in self.cac_trang]))[0]


class Treeview(_Widget):
    CHO_PHEP = ('columns', 'show', 'height', 'selectmode', 'style', 'displaycolumns', 'padding',
                'yscrollcommand', 'xscrollcommand', 'takefocus', 'cursor')

    def __init__(self, cha=None, **tuy_chon):
        super().__init__(cha, **tuy_chon)
        self.dong = []          # [mã dòng, giá trị, thẻ]
        self.dang_chon = ()

    def heading(self, cot, **tuy_chon):
        _soat('Treeview.heading', ('text', 'anchor', 'command', 'image'), tuy_chon)

    def column(self, cot, **tuy_chon):
        _soat('Treeview.column', ('width', 'minwidth', 'stretch', 'anchor'), tuy_chon)

    def tag_configure(self, the, **tuy_chon):
        _soat('Treeview.tag_configure', ('background', 'foreground', 'font', 'image'), tuy_chon)

    def yview(self, *tham_so):
        return None

    def get_children(self, cha=''):
        return tuple(d[0] for d in self.dong)

    def exists(self, ma_dong):
        return ma_dong in self.get_children()

    def insert(self, cha, vi_tri, iid, values=(), tags=()):
        LOI.extend([('Treeview.insert', 'trùng mã dòng ' + iid)] * int(self.exists(iid)))
        self.dong.append([iid, tuple(values), tuple(tags)])
        return iid

    def delete(self, *cac_ma):
        LOI.extend(('Treeview.delete', 'không có dòng ' + m) for m in
                   compress(cac_ma, [not self.exists(m) for m in cac_ma]))
        self.dong = list(compress(self.dong, [d[0] not in cac_ma for d in self.dong]))

    def selection(self):
        return self.dang_chon

    def selection_set(self, *cac_ma):
        LOI.extend(('Treeview.selection_set', 'không có dòng ' + m) for m in
                   compress(cac_ma, [not self.exists(m) for m in cac_ma]))
        self.dang_chon = tuple(cac_ma)

    def gia_tri(self, ma_dong):
        return list(compress([d[1] for d in self.dong], [d[0] == ma_dong for d in self.dong]))[0]

    def the(self, ma_dong):
        return list(compress([d[2] for d in self.dong], [d[0] == ma_dong for d in self.dong]))[0]


class Style:
    CHO_PHEP = ('font', 'rowheight', 'padding', 'background', 'foreground', 'fieldbackground',
                'borderwidth', 'relief', 'anchor', 'bordercolor', 'lightcolor', 'darkcolor')

    def __init__(self, goc=None):
        self.chu_de = ''

    def theme_use(self, ten):
        LOI.extend([('Style.theme_use', ten)] * int(ten not in ('clam', 'alt', 'default', 'classic')))
        self.chu_de = ten

    def configure(self, kieu, **tuy_chon):
        _soat('Style.configure', self.CHO_PHEP, tuy_chon)

    def map(self, kieu, query_opt=None, **tuy_chon):
        _soat('Style.map', ('foreground', 'background', 'font', 'relief'), tuy_chon)
        # Giống Tk 8.6.9: map mặc định có mục ('!disabled', '!selected') làm mất màu thẻ.
        return [('!disabled', '!selected', '#000000'), ('selected', '#4a6984')]


class ttk:
    """Thay cho module tkinter.ttk."""
    Frame = Frame
    LabelFrame = LabelFrame
    Separator = Separator
    Label = Label
    Button = Button
    Checkbutton = Checkbutton
    Entry = Entry
    Combobox = Combobox
    Spinbox = Spinbox
    Scrollbar = Scrollbar
    Notebook = Notebook
    Treeview = Treeview
    Style = Style


class HopThoaiGia:
    """Thay cho tkinter.messagebox."""
    def __init__(self):
        self.tra_loi = True
        self.da_bao = []
        self.da_bao_loi = []
        self.da_hoi = []
        self.cac_tra_loi = []       # trả lời lần lượt cho từng câu hỏi; hết thì dùng tra_loi
        self.nut_mac_dinh = []      # nút được chọn sẵn của từng câu hỏi Có/Không (tkinter mặc định là 'yes')

    def askyesno(self, tieu_de, noi_dung, default='yes', **tuy_chon):
        _soat('askyesno', ('icon', 'parent', 'detail'), tuy_chon)
        self.da_hoi.append(noi_dung)
        self.nut_mac_dinh.append(default)
        return (self.cac_tra_loi or [self.tra_loi]).pop(0)

    def showinfo(self, tieu_de, noi_dung):
        self.da_bao.append(noi_dung)

    def showerror(self, tieu_de, noi_dung):
        self.da_bao_loi.append(noi_dung)


class HopNhapGia:
    """Thay cho tkinter.simpledialog. cac_tra_loi: trả lời lần lượt cho từng lần hỏi; hết thì dùng tra_loi."""
    def __init__(self):
        self.tra_loi = None
        self.cac_tra_loi = []
        self.da_hoi = []

    def askstring(self, tieu_de, loi_nhac, **tuy_chon):
        _soat('askstring', ('initialvalue', 'parent', 'show'), tuy_chon)
        self.da_hoi.append(loi_nhac)
        tra_loi = (self.cac_tra_loi + [self.tra_loi])[0]
        self.cac_tra_loi = self.cac_tra_loi[1:]
        return tra_loi


class ChonTepGia:
    """Thay cho tkinter.filedialog."""
    CHO_PHEP = ('title', 'filetypes', 'defaultextension', 'initialdir', 'initialfile', 'parent')

    def __init__(self):
        self.duong_dan_mo = ''
        self.duong_dan_luu = ''

    def askopenfilename(self, **tuy_chon):
        _soat('askopenfilename', self.CHO_PHEP, tuy_chon)
        return self.duong_dan_mo

    def asksaveasfilename(self, **tuy_chon):
        _soat('asksaveasfilename', self.CHO_PHEP, tuy_chon)
        return self.duong_dan_luu
