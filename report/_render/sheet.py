import sys, pymupdf
src, out, first, last = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
d = pymupdf.open(src); last = min(last, len(d)); n = last - first + 1
W, H = d[0].rect.width, d[0].rect.height; s = 0.42; cols = 4; rows = (n + cols - 1) // cols
o = pymupdf.open(); pg = o.new_page(width=W*s*cols + 10*(cols+1), height=H*s*rows + 10*(rows+1))
for k, i in enumerate(range(first - 1, last)):
    r = pymupdf.Rect(10 + (k % cols)*(W*s + 10), 10 + (k // cols)*(H*s + 10), 0, 0); r.x1 = r.x0 + W*s; r.y1 = r.y0 + H*s
    pg.show_pdf_page(r, d, i); pg.draw_rect(r, color=(.6,.6,.6), width=.5)
pg.get_pixmap(dpi=110).save(out)
