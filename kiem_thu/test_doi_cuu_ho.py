"""Đội cứu hộ: nhập danh sách đội từ CSV và gợi ý đội cho hộ đang chọn.

Thứ tự gợi ý chỉ để người trực chọn nhanh: đội phụ trách khu vực đang khoanh vùng lên đầu (gần thì tới
nhanh), cùng mức thì đội đang giữ ít hộ hơn lên trước (chia đều, không dồn một đội), rồi theo tên đội.
Người trực vẫn là người quyết định đội nào đi.
"""
import os
import unittest

from loi import doi_cuu_ho
from loi import trang_thai as tt
from kiem_thu.mau import csdl_mau, thu_muc_tam

T9 = '2026-12-14 09:00:00'
TEP_DOI = ('Tên đội,Số điện thoại,Phương tiện,Phụ trách (phường/xã),Ghi chú\n'
           'Đội Tây 1,0129000201,xuồng máy,Phường Tây Nha Trang,\n'
           'Đội Bắc 1,0129000202,ca nô,"Phường Bắc Nha Trang; Phường Tây Nha Trang",trực đêm\n'
           'Đội Nam 1,0129000203,xe cao gầm,Phường Nam Nha Trang,\n')


def nhap(cn, van_ban):
    return doi_cuu_ho.nhap_doi(cn, doi_cuu_ho.doc_csv_doi(van_ban.encode('utf-8')))


class TestDocTepDoi(unittest.TestCase):
    def test_doc_tieu_de_va_nhieu_khu_vuc_trong_mot_o(self):
        cac_doi = doi_cuu_ho.doc_csv_doi(TEP_DOI.encode('utf-8'))
        self.assertEqual(cac_doi[1], ('Đội Bắc 1', '0129000202', 'ca nô', 'trực đêm',
                                      ('Phường Bắc Nha Trang', 'Phường Tây Nha Trang')))
        self.assertEqual([d[0] for d in cac_doi], ['Đội Tây 1', 'Đội Bắc 1', 'Đội Nam 1'])

    def test_khu_vuc_cach_nhau_bang_dau_phay_hoac_cham_phay_va_bo_o_trong(self):
        cac_doi = doi_cuu_ho.doc_csv_doi('Tên đội,Phụ trách\nĐội X,"Tổ Bến Cũ, Tổ 2;; "\n'.encode('utf-8'))
        self.assertEqual(cac_doi[0][4], ('Tổ Bến Cũ', 'Tổ 2'))

    def test_excel_dau_cham_phay_va_dong_khong_ten_bi_bo(self):
        cac_doi = doi_cuu_ho.doc_csv_doi('Tên đội;SĐT;Khu vực\nĐội Y;0129 000 209;Phường Nha Trang\n;;\n'
                                         .encode('utf-8'))
        self.assertEqual(cac_doi, [('Đội Y', '0129000209', '', '', ('Phường Nha Trang',))])


class TestNhapDoi(unittest.TestCase):
    def setUp(self):
        self.cn = csdl_mau(self)

    def test_nhap_tep_thay_ca_danh_sach_cu(self):
        self.assertEqual(nhap(self.cn, TEP_DOI), 3)
        self.assertEqual(nhap(self.cn, 'Tên đội,Phụ trách\nĐội Mới,Phường Nha Trang\n'), 1)
        self.assertEqual([d.ten for d in doi_cuu_ho.danh_sach(self.cn)], ['Đội Mới'])

    def test_nhap_tu_tep_tren_dia(self):
        duong_dan = os.path.join(thu_muc_tam(self), 'doi.csv')
        with open(duong_dan, 'wb') as tep:
            tep.write(TEP_DOI.encode('utf-8-sig'))
        self.assertEqual(doi_cuu_ho.nhap_tep_doi(self.cn, duong_dan), 3)

    def test_hai_dong_cung_ten_thi_gop_khu_vuc(self):
        nhap(self.cn, 'Tên đội,Phụ trách\nĐội Z,Phường Nha Trang\nĐội Z,Phường Nam Nha Trang\n')
        self.assertEqual([(d.ten, d.khu_vuc) for d in doi_cuu_ho.danh_sach(self.cn)],
                         [('Đội Z', 'Phường Nha Trang; Phường Nam Nha Trang')])

    def test_them_mot_doi_giu_nguyen_cac_doi_khac(self):
        nhap(self.cn, TEP_DOI)
        doi_cuu_ho.them_doi(self.cn, 'Đội quân đội', 'Phường Tây Nha Trang; Phường Nam Nha Trang')
        doi_cuu_ho.them_doi(self.cn, 'Đội tình nguyện', '')
        self.assertEqual(len(doi_cuu_ho.danh_sach(self.cn)), 5)

    def test_them_doi_trung_ten_giu_so_dien_thoai_va_gop_khu_vuc(self):
        # Soát chéo 17/12/2026: "Thêm một đội…" trùng tên từng xoá trắng số điện thoại, phương tiện của đội.
        nhap(self.cn, 'Tên đội,Số điện thoại,Phương tiện,Phụ trách\nĐội A,0129000001,xuồng,Phường Nha Trang\n')
        doi_cuu_ho.them_doi(self.cn, 'Đội A', 'Phường Nam Nha Trang')
        doi = doi_cuu_ho.danh_sach(self.cn)[0]
        self.assertEqual((doi.ten, doi.sdt, doi.phuong_tien), ('Đội A', '0129000001', 'xuồng'))
        self.assertEqual(doi.khu_vuc, 'Phường Nha Trang; Phường Nam Nha Trang')


class TestGoiYDoi(unittest.TestCase):
    def setUp(self):
        self.cn = csdl_mau(self)
        nhap(self.cn, TEP_DOI)

    def thu_tu(self, khu_vuc):
        return [(d.ten, d.khop, d.dang_giu) for d in doi_cuu_ho.danh_sach(self.cn, khu_vuc)]

    def test_doi_phu_trach_khu_vuc_len_dau(self):
        # H002 ở Phường Tây Nha Trang: hai đội phụ trách Tây lên trước đội Nam.
        self.assertEqual(self.thu_tu([('Phường Tây Nha Trang', 'Thôn Đồng Cát')]),
                         [('Đội Bắc 1', 1, 0), ('Đội Tây 1', 1, 0), ('Đội Nam 1', 0, 0)])

    def test_cung_khu_vuc_thi_doi_dang_giu_it_ho_hon_len_truoc(self):
        tt.giao_doi(self.cn, 'H001', 'Đội Bắc 1', T9)
        tt.giao_doi(self.cn, 'H004', 'Đội Bắc 1', T9)
        self.assertEqual(self.thu_tu([('Phường Tây Nha Trang', '')]),
                         [('Đội Tây 1', 1, 0), ('Đội Bắc 1', 1, 2), ('Đội Nam 1', 0, 0)])

    def test_ho_da_cuu_hoac_doi_khong_vao_duoc_khong_tinh_la_dang_giu(self):
        tt.giao_doi(self.cn, 'H001', 'Đội Nam 1', T9)
        tt.giao_doi(self.cn, 'H004', 'Đội Nam 1', T9)
        tt.chuyen(self.cn, 'H001', tt.DA_CUU, T9, 'đã cứu')
        tt.chuyen(self.cn, 'H004', tt.KET, T9, 'đội chưa vào được')
        self.assertEqual(self.thu_tu(()), [('Đội Bắc 1', 0, 0), ('Đội Nam 1', 0, 0), ('Đội Tây 1', 0, 0)])

    def test_chon_nhieu_ho_thi_doi_khop_nhieu_ho_hon_len_truoc(self):
        khu_vuc = [('Phường Bắc Nha Trang', ''), ('Phường Tây Nha Trang', ''), ('Phường Tây Nha Trang', '')]
        self.assertEqual(self.thu_tu(khu_vuc)[0], ('Đội Bắc 1', 3, 0))

    def test_ten_khu_vuc_so_khop_khong_dau_khong_phan_biet_tien_to(self):
        for ten in ('tay nha trang', 'P. Tây Nha Trang', '  PHƯỜNG   TÂY NHA TRANG '):
            self.assertEqual(doi_cuu_ho.ten_khu_vuc(ten), doi_cuu_ho.ten_khu_vuc('Phường Tây Nha Trang'), ten)
        # "Nha Trang" là một phường riêng: không được khớp nhầm với Bắc/Tây/Nam Nha Trang.
        self.assertNotEqual(doi_cuu_ho.ten_khu_vuc('Phường Nha Trang'), doi_cuu_ho.ten_khu_vuc('Phường Bắc Nha Trang'))
        self.assertEqual(self.thu_tu([('Phường Nha Trang', '')]),
                         [('Đội Bắc 1', 0, 0), ('Đội Nam 1', 0, 0), ('Đội Tây 1', 0, 0)])

    def test_doi_phu_trach_theo_to_dan_pho_cung_khop(self):
        doi_cuu_ho.them_doi(self.cn, 'Đội Tổ Bến Cũ', 'Tổ Bến Cũ')
        self.assertEqual(self.thu_tu([('Phường Bắc Nha Trang', 'Tổ Bến Cũ')])[:2],
                         [('Đội Bắc 1', 1, 0), ('Đội Tổ Bến Cũ', 1, 0)])

    def test_mo_ta_doi_de_chon(self):
        tt.giao_doi(self.cn, 'H001', 'Đội Tây 1', T9)
        cac_doi = doi_cuu_ho.danh_sach(self.cn, [('Phường Tây Nha Trang', '')])
        self.assertEqual([doi_cuu_ho.mo_ta(d) for d in cac_doi],
                         ['Đội Bắc 1 · cùng khu vực · giữ 0 hộ', 'Đội Tây 1 · cùng khu vực · giữ 1 hộ', 'Đội Nam 1 · giữ 0 hộ'])

    def test_mo_ta_ngan_cho_o_doi_phat_cuu_tro(self):
        # Ở tab Cứu trợ, số hộ đội đang giữ (việc cứu người) không cần, bỏ cho ô chọn đủ chỗ.
        cac_doi = doi_cuu_ho.danh_sach(self.cn, [('Phường Tây Nha Trang', '')])
        self.assertEqual([doi_cuu_ho.mo_ta_ngan(d) for d in cac_doi],
                         ['Đội Bắc 1 · cùng khu vực', 'Đội Tây 1 · cùng khu vực', 'Đội Nam 1'])
