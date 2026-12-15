"""A4 矢量绘图。CFFI 调用 Cairo、Pango 和 librsvg 的公开 C 接口。"""

from functools import lru_cache
from math import tau
from pathlib import Path

from cffi import FFI

ART = Path(__file__).resolve().parents[2] / "v3.1/art"
W, H = 210 * 72 / 25.4, 297 * 72 / 25.4
S, N = "Noto Serif CJK SC", "Noto Sans CJK SC"
T, L = "Liberation Serif", "Liberation Sans"

ffi = FFI()
ffi.cdef("""
    void *cairo_pdf_surface_create(const char *, double, double);
    void *cairo_create(void *);
    int cairo_status(void *);
    void cairo_destroy(void *);
    void cairo_surface_finish(void *);
    int cairo_surface_status(void *);
    void cairo_surface_destroy(void *);
    const char *cairo_status_to_string(int);
    void cairo_show_page(void *);
    void cairo_set_source_rgb(void *, double, double, double);
    void cairo_set_line_width(void *, double);
    void cairo_move_to(void *, double, double);
    void cairo_line_to(void *, double, double);
    void cairo_rectangle(void *, double, double, double, double);
    void cairo_new_path(void *);
    void cairo_arc(void *, double, double, double, double, double);
    void cairo_stroke(void *);
    void cairo_fill(void *);
    void cairo_save(void *);
    void cairo_restore(void *);

    void *pango_cairo_font_map_get_default(void);
    void *pango_font_map_create_context(void *);
    void pango_cairo_context_set_resolution(void *, double);
    void pango_context_set_round_glyph_positions(void *, int);
    void *pango_language_from_string(const char *);
    void pango_context_set_language(void *, void *);
    void *pango_font_description_new(void);
    void pango_font_description_set_family(void *, const char *);
    void pango_font_description_set_absolute_size(void *, double);
    void pango_font_description_set_weight(void *, int);
    void pango_font_description_free(void *);
    void *pango_layout_new(void *);
    void pango_layout_set_font_description(void *, const void *);
    void pango_layout_set_text(void *, const char *, int);
    void pango_layout_get_size(void *, int *, int *);
    int pango_layout_get_baseline(void *);
    int pango_layout_get_unknown_glyphs_count(void *);
    void pango_cairo_show_layout(void *, void *);
    void g_object_unref(void *);

    typedef struct { double x, y, width, height; } RsvgRectangle;
    void *rsvg_handle_new_from_data(const unsigned char *, size_t, void **);
    int rsvg_handle_render_document(void *, void *, const RsvgRectangle *, void **);
""")
cairo = ffi.dlopen("cairo")
pango = ffi.dlopen("pango-1.0")
pc = ffi.dlopen("pangocairo-1.0")
svg = ffi.dlopen("rsvg-2")
unref = ffi.dlopen("gobject-2.0").g_object_unref

# 以点为单位。关闭字位取整，防止长标题累积舍入偏差。
ctx = ffi.gc(pango.pango_font_map_create_context(pc.pango_cairo_font_map_get_default()), unref)
pc.pango_cairo_context_set_resolution(ctx, 72)
pango.pango_context_set_round_glyph_positions(ctx, False)
pango.pango_context_set_language(ctx, pango.pango_language_from_string(b"zh-cn"))


@lru_cache(maxsize=1200)
def layout(text, size, face, bold):
    line = ffi.gc(pango.pango_layout_new(ctx), unref)
    desc = pango.pango_font_description_new()
    pango.pango_font_description_set_family(desc, face.encode())
    pango.pango_font_description_set_absolute_size(desc, round(size * 1024))
    pango.pango_font_description_set_weight(desc, 700 if bold else 400)
    pango.pango_layout_set_font_description(line, desc)
    pango.pango_font_description_free(desc)
    pango.pango_layout_set_text(line, text.encode(), -1)
    if pango.pango_layout_get_unknown_glyphs_count(line):
        raise ValueError(f"缺少字形，请检查字体：{text}")
    width = ffi.new("int *")
    pango.pango_layout_get_size(line, width, ffi.NULL)
    return line, width[0] / 1024, pango.pango_layout_get_baseline(line) / 1024


def tw(text, size, face=N, bold=False):
    return layout(text, size, face, bold)[1]


class Canvas:
    def __init__(self, path):
        self.surface = cairo.cairo_pdf_surface_create(bytes(path), W, H)
        self.context = cairo.cairo_create(self.surface)
        self.n = 0
        self.bounds = []

    def page(self):
        if self.n:
            cairo.cairo_show_page(self.context)
        self.n += 1

    def close(self):
        status = cairo.cairo_status(self.context)
        cairo.cairo_destroy(self.context)
        cairo.cairo_surface_finish(self.surface)
        status = status or cairo.cairo_surface_status(self.surface)
        cairo.cairo_surface_destroy(self.surface)
        if status:
            raise RuntimeError(ffi.string(cairo.cairo_status_to_string(status)).decode())

    def color(self, hex_rgb):
        cairo.cairo_set_source_rgb(self.context, *(v / 255 for v in bytes.fromhex(hex_rgb)))

    def rect(self, x, y, w, h, color):
        self.color(color)
        cairo.cairo_rectangle(self.context, x, y, w, h)
        cairo.cairo_fill(self.context)

    def line(self, x, y, x2, y2, color, width):
        self.color(color)
        cairo.cairo_set_line_width(self.context, width)
        cairo.cairo_move_to(self.context, x, y)
        cairo.cairo_line_to(self.context, x2, y2)
        cairo.cairo_stroke(self.context)

    def dot(self, x, y, radius, color, outline=0):
        self.color(color)
        cairo.cairo_new_path(self.context)
        cairo.cairo_arc(self.context, x, y, radius, 0, tau)
        if outline:
            cairo.cairo_set_line_width(self.context, outline)
            cairo.cairo_stroke(self.context)
        else:
            cairo.cairo_fill(self.context)

    def img(self, code, x, y, width):
        path = ART / ("concepts" if "-" in code else "parts") / f"{code}.svg"
        data = path.read_bytes()
        icon = svg.rsvg_handle_new_from_data(data, len(data), ffi.NULL)
        if not icon:
            raise ValueError(path)
        viewport = ffi.new("RsvgRectangle *", [x, y, width, width])
        cairo.cairo_save(self.context)
        ok = svg.rsvg_handle_render_document(icon, self.context, viewport, ffi.NULL)
        cairo.cairo_restore(self.context)
        unref(icon)
        if not ok:
            raise ValueError(path)

    def draw(self, text, x, y, size, face=N, bold=False, color="1C2C27", align=0, width=None):
        line, w, baseline = layout(text, size, face, bold)
        if width and w > width + 0.1:
            raise ValueError(f"超出栏宽 {w-width:.2f} pt：{text}")
        left = x - w * align
        self.bounds.append((self.n, text, left, y, w, size))
        self.color(color)
        cairo.cairo_move_to(self.context, left, y - baseline + size * .855)
        pc.pango_cairo_show_layout(self.context, line)
