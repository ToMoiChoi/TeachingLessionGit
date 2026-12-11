"""graphics/gun3d.py - Bộ máy dựng hình 3D, tô bóng chất liệu & Cache Sprite cho vũ khí.

Kiến trúc tách lớp rõ ràng:
- graphics/weapon_models.py : Cấu trúc HÌNH HỌC 3D (khung, nòng, khóa nòng, băng đạn, điểm bám tay).
- graphics/weapon_paints.py : Cấu trúc SƠN MÀU & CHẤT LIỆU (bảng màu RGB, MAT_STD / MAT_GLOW / MAT_METAL, màu kính ngắm).
- graphics/gun3d.py         : Lớp Model + Chiếu phối cảnh 3D + Tô bóng + Tự động Cache Sprite giữ vững 60-120+ FPS.
"""
import math
import pygame

from graphics.weapon_paints import (
    MAT_STD,
    MAT_GLOW,
    MAT_METAL,
    COMMON_PAINTS,
    WEAPON_PAINTS,
    get_paint,
    resolve_weapon_key,
)
from graphics.weapon_models import WEAPON_BUILDERS, build_left_arm_model

LIGHT = (-0.42, -0.82, -0.38)
_l = math.sqrt(sum(c * c for c in LIGHT))
LIGHT = tuple(c / _l for c in LIGHT)
AMBIENT = 0.44


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(v):
    ln = math.sqrt(sum(c * c for c in v)) or 1.0
    return (v[0] / ln, v[1] / ln, v[2] / ln)


def _shade(c, k):
    r = int(c[0] * k)
    g = int(c[1] * k)
    b = int(c[2] * k)
    return (
        255 if r > 255 else (0 if r < 0 else r),
        255 if g > 255 else (0 if g < 0 else g),
        255 if b > 255 else (0 if b < 0 else b),
    )


class Model:
    """Lưới đa giác 3D cơ bản (box, taper_x, cyl, extrude, beam) phân tách bolt / mag / shell / right_arm."""
    def __init__(self):
        self.verts = []
        self.faces = []
        self.muzzle = (0.5, 0.0, 0.0)
        self.mag = None
        self.mag_hidden = False
        self.bolt = None
        self.shell = None
        self.right_arm = None
        self.sight_y = 0.06
        self.ads_z = 0.42

        self.fore_grip = (0.26, -0.025, -0.015)
        self.mag_grab = (0.06, -0.13, -0.01)
        self.mag_base = (0.07, -0.21, 0.0)
        self.bolt_grab = (-0.06, 0.055, -0.02)

    def new_mag(self, hidden=False):
        self.mag = Model()
        self.mag_hidden = hidden
        return self.mag

    def new_bolt(self):
        self.bolt = Model()
        return self.bolt

    def new_shell(self):
        self.shell = Model()
        return self.shell

    def new_right_arm(self):
        self.right_arm = Model()
        return self.right_arm

    def _add(self, pts, faces, color, mat=MAT_STD):
        base = len(self.verts)
        self.verts.extend(pts)
        for idx, n in faces:
            self.faces.append((tuple(base + i for i in idx), n, color, mat))

    def box(self, x0, x1, y0, y1, z0, z1, color, mat=MAT_STD):
        pts = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        self._add(pts, [
            ((0, 1, 3, 2), (-1, 0, 0)), ((4, 6, 7, 5), (1, 0, 0)),
            ((0, 4, 5, 1), (0, -1, 0)), ((2, 3, 7, 6), (0, 1, 0)),
            ((0, 2, 6, 4), (0, 0, -1)), ((1, 5, 7, 3), (0, 0, 1)),
        ], color, mat)

    def taper_x(self, x0, x1, y0a, y1a, za, y0b, y1b, zb, color, mat=MAT_STD):
        pts = [
            (x0, y0a, -za), (x0, y0a, za), (x0, y1a, -za), (x0, y1a, za),
            (x1, y0b, -zb), (x1, y0b, zb), (x1, y1b, -zb), (x1, y1b, zb),
        ]
        dx = max(1e-4, abs(x1 - x0))
        ny_top = _norm((-(y1b - y1a), dx, 0.0))
        ny_bot = _norm(((y0b - y0a), -dx, 0.0))
        nz_side = _norm((-(zb - za), 0.0, dx))
        self._add(pts, [
            ((0, 1, 3, 2), (-1, 0, 0)),
            ((4, 6, 7, 5), (1, 0, 0)),
            ((0, 4, 5, 1), ny_bot),
            ((2, 3, 7, 6), ny_top),
            ((0, 2, 6, 4), (nz_side[0], 0.0, -nz_side[2])),
            ((1, 5, 7, 3), nz_side),
        ], color, mat)

    def cyl(self, x0, x1, yc, zc, r, color, n=8, r1=None, mat=MAT_STD):
        r1 = r if r1 is None else r1
        pts = []
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            ca, sa = math.cos(a), math.sin(a)
            pts.append((x0, yc + r * sa, zc + r * ca))
            pts.append((x1, yc + r1 * sa, zc + r1 * ca))
        faces = []
        for i in range(n):
            j = (i + 1) % n
            a = 2 * math.pi * (i + 1) / n
            faces.append(((2 * i, 2 * j, 2 * j + 1, 2 * i + 1), (0, math.sin(a), math.cos(a))))
        faces.append((tuple(2 * i for i in range(n)), (-1, 0, 0)))
        faces.append((tuple(2 * i + 1 for i in range(n)), (1, 0, 0)))
        self._add(pts, faces, color, mat)

    def extrude(self, poly, z0, z1, color, mat=MAT_STD):
        area = sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
        if area < 0:
            poly = poly[::-1]
        m = len(poly)
        pts = [(x, y, z0) for x, y in poly] + [(x, y, z1) for x, y in poly]
        faces = [(tuple(range(m)), (0, 0, -1)), (tuple(range(m, 2 * m)), (0, 0, 1))]
        for i in range(m):
            j = (i + 1) % m
            dx, dy = poly[j][0] - poly[i][0], poly[j][1] - poly[i][1]
            ln = math.hypot(dx, dy) or 1.0
            faces.append(((i, j, m + j, m + i), (dy / ln, -dx / ln, 0)))
        self._add(pts, faces, color, mat)

    def beam(self, p0, p1, w, h, color, mat=MAT_STD):
        d = [p1[i] - p0[i] for i in range(3)]
        ln = math.sqrt(sum(c * c for c in d)) or 1.0
        d = [c / ln for c in d]
        up = (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)
        s = _norm(_cross(d, up))
        u = _cross(s, d)
        pts = []
        for p in (p0, p1):
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                pts.append(tuple(p[i] + s[i] * a * w / 2 + u[i] * b * h / 2 for i in range(3)))
        neg = tuple(-c for c in d)
        faces = [((0, 3, 2, 1), neg), ((4, 5, 6, 7), tuple(d))]
        for n, idx in ((s, (1, 2, 6, 5)), (tuple(-c for c in s), (3, 0, 4, 7)),
                       (u, (2, 3, 7, 6)), (tuple(-c for c in u), (0, 1, 5, 4))):
            faces.append((idx, tuple(n)))
        self._add(pts, faces, color, mat)


# ==============================================================================
# GHÉP CẤU TRÚC SÚNG (weapon_models) + SƠN MÀU (weapon_paints) & CACHE
# ==============================================================================
_model_cache = {}
_idle_arm_cache = {}
_SPRITE_CACHE = {}

PISTOL_IDS = {"CLASSIC", "GHOST", "SHERIFF"}


def clear_cache():
    """Xóa cache khi thay đổi bảng sơn màu lúc đang chạy game."""
    _model_cache.clear()
    _idle_arm_cache.clear()
    _SPRITE_CACHE.clear()


def get_model(weapon_id, paint_override=None):
    """Ghép hàm dựng cấu trúc (weapon_models) với bảng sơn màu (weapon_paints)."""
    key = resolve_weapon_key(weapon_id)
    if key not in WEAPON_BUILDERS:
        key = "VANDAL"
    if paint_override is not None:
        paint = dict(get_paint(key))
        paint.update(paint_override)
        return WEAPON_BUILDERS[key](Model, paint)
    if key not in _model_cache:
        _model_cache[key] = WEAPON_BUILDERS[key](Model, get_paint(key))
    return _model_cache[key]


def _get_idle_left_arm(weapon_id, model):
    if model.fore_grip is None:
        return None
    key = resolve_weapon_key(weapon_id)
    if key not in _idle_arm_cache:
        _idle_arm_cache[key] = build_left_arm_model(Model, model.fore_grip)
    return _idle_arm_cache[key]


def _matrix(yaw, pitch, roll):
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cr, sr = math.cos(roll), math.sin(roll)
    rz = ((cr, -sr, 0), (sr, cr, 0), (0, 0, 1))
    rx = ((1, 0, 0), (0, cp, -sp), (0, sp, cp))
    ry = ((cy, 0, sy), (0, 1, 0), (-sy, 0, cy))

    def mul(a, b):
        return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(ry, mul(rx, rz))


def _shade_material(col, mat, lam, nz, outline):
    if mat == MAT_GLOW:
        rim = ((-nz) ** 3 * 0.16) if nz < 0.0 else 0.0
        fill_c = _shade(col, 0.90 + 0.24 * lam + rim)
        line_c = _shade(fill_c, 0.72) if outline else None
    elif mat == MAT_METAL:
        rim = ((-nz) ** 4 * 0.34) if nz < 0.0 else 0.0
        fill_c = _shade(col, 0.38 + 0.76 * lam + rim)
        line_c = _shade(fill_c, 0.56) if outline else None
    else:
        rim = ((-nz) ** 6 * 0.15) if nz < 0.0 else 0.0
        fill_c = _shade(col, AMBIENT + 0.68 * lam + rim)
        line_c = _shade(fill_c, 0.55) if outline else None
    return fill_c, line_c


def _render_uncached(target_w, target_h, weapon_id, pos, yaw, pitch, roll, mirror, fov_deg,
                     outline, mag_offset, mag_roll, bolt_back, left_hand_pos, shell_offset, include_arms=True):
    model = get_model(weapon_id)
    cx, cy = target_w * 0.5, target_h * 0.5
    f = cx / math.tan(math.radians(fov_deg) * 0.5)
    (a, b, c), (d, e, g), (h, i, j) = _matrix(yaw, pitch, roll)
    px, py, pz = pos
    sx = -1.0 if mirror else 1.0
    lx0, ly0, lz0 = LIGHT

    def to_cam(v):
        bx, by, bz = v[2], -v[1], v[0]
        return (
            sx * (a * bx + b * by + c * bz) + px,
            d * bx + e * by + g * bz + py,
            h * bx + i * by + j * bz + pz,
        )

    parts = [(model, None, 0.0)]
    if model.bolt is not None:
        b_off = (-bolt_back, 0.0, 0.0) if abs(bolt_back) > 1e-4 else None
        parts.append((model.bolt, b_off, 0.0))
    if model.mag is not None and not (model.mag_hidden and mag_offset is None):
        parts.append((model.mag, mag_offset, mag_roll))
    if shell_offset is not None and model.shell is not None:
        parts.append((model.shell, shell_offset, 0.0))

    if include_arms:
        if model.right_arm is not None:
            parts.append((model.right_arm, None, 0.0))
        if model.fore_grip is not None:
            if left_hand_pos is None:
                idle_arm = _get_idle_left_arm(weapon_id, model)
                if idle_arm is not None:
                    parts.append((idle_arm, None, 0.0))
            else:
                parts.append((build_left_arm_model(Model, left_hand_pos), None, 0.0))

    polys = []
    min_x, min_y = target_w, target_h
    max_x, max_y = 0, 0

    for part, off, mr in parts:
        verts = part.verts
        if off is not None:
            cr, sr = math.cos(mr), math.sin(mr)
            ox, oy, oz = off
            if abs(mr) > 1e-4:
                verts = [(x * cr - y * sr + ox, x * sr + y * cr + oy, z + oz) for x, y, z in verts]
            else:
                verts = [(x + ox, y + oy, z + oz) for x, y, z in verts]
        else:
            cr, sr = 1.0, 0.0

        cam = [to_cam(v) for v in verts]
        proj = [(int(cx + x / z * f), int(cy + y / z * f)) if z > 0.02 else None for x, y, z in cam]
        for idx, n, col, mat in part.faces:
            n0, n1 = (n[0] * cr - n[1] * sr, n[0] * sr + n[1] * cr) if abs(mr) > 1e-4 else (n[0], n[1])
            bx, by, bz = n[2], -n1, n0
            nx = sx * (a * bx + b * by + c * bz)
            ny = d * bx + e * by + g * bz
            nz = h * bx + i * by + j * bz
            c0, c1 = cam[idx[0]], cam[idx[2]]
            if nx * (c0[0] + c1[0]) + ny * (c0[1] + c1[1]) + nz * (c0[2] + c1[2]) >= 0.0:
                continue
            pts = [proj[t] for t in idx]
            if None in pts:
                continue
            for vx, vy in pts:
                if vx < min_x:
                    min_x = vx
                if vx > max_x:
                    max_x = vx
                if vy < min_y:
                    min_y = vy
                if vy > max_y:
                    max_y = vy
            lam = nx * lx0 + ny * ly0 + nz * lz0
            if lam < 0.0:
                lam = 0.0
            fill_c, line_c = _shade_material(col, mat, lam, nz, outline)
            avg_z = sum(cam[t][2] for t in idx) / len(idx)
            polys.append((avg_z, pts, fill_c, line_c))

    polys.sort(key=lambda p: -p[0])
    mx, my, mz = to_cam(model.muzzle)
    muz = (int(cx), int(cy)) if mz <= 0.02 else (int(cx + mx / mz * f), int(cy + my / mz * f))
    return polys, (min_x, min_y, max_x, max_y), muz


def render_side_icon(weapon_id, canvas_w=640, canvas_h=240):
    """Kết xuất ảnh mặt ngang của khẩu súng 3D (không kèm cánh tay) để làm Icon Shop/HUD/Súng rơi sắc nét."""
    polys, (min_x, min_y, max_x, max_y), _ = _render_uncached(
        canvas_w, canvas_h, weapon_id,
        pos=(0.08, -0.02, 2.35),
        yaw=math.radians(-88.0),
        pitch=math.radians(3.0),
        roll=math.radians(-2.0),
        mirror=False,
        fov_deg=28.0,
        outline=True,
        mag_offset=None,
        mag_roll=0.0,
        bolt_back=0.0,
        left_hand_pos=None,
        shell_offset=None,
        include_arms=False,
    )
    if not polys or max_x <= min_x or max_y <= min_y:
        return None
    pad = 6
    bx0, by0 = max(0, min_x - pad), max(0, min_y - pad)
    bx1, by1 = min(canvas_w, max_x + pad), min(canvas_h, max_y + pad)
    surf = pygame.Surface((bx1 - bx0, by1 - by0), pygame.SRCALPHA)
    draw_poly = pygame.draw.polygon
    for _, pts, fill_c, line_c in polys:
        shifted = [(vx - bx0, vy - by0) for vx, vy in pts]
        draw_poly(surf, fill_c, shifted)
        if line_c is not None:
            draw_poly(surf, line_c, shifted, 1)
    return surf


def render(screen, weapon_id, pos, yaw=0.0, pitch=0.0, roll=0.0, mirror=False, fov_deg=58.0,
           outline=True, mag_offset=None, mag_roll=0.0, bolt_back=0.0,
           left_hand_pos=None, shell_offset=None, offset_px=(0, 0)):
    """Vẽ súng 3D với tự động Cache Sprite tư thế tĩnh (đạt 60-120+ FPS)."""
    sw, sh = screen.get_size()
    ox_px, oy_px = int(offset_px[0]), int(offset_px[1])

    is_static_parts = (
        mag_offset is None
        and left_hand_pos is None
        and shell_offset is None
        and abs(bolt_back) < 0.002
    )

    if is_static_parts:
        key = (
            sw, sh, str(weapon_id).upper(), mirror, round(fov_deg, 1), outline,
            round(pos[0], 3), round(pos[1], 3), round(pos[2], 3),
            round(yaw, 2), round(pitch, 2), round(roll, 2),
        )
        cached = _SPRITE_CACHE.get(key)
        if cached is None:
            if len(_SPRITE_CACHE) > 96:
                _SPRITE_CACHE.clear()
            polys, (min_x, min_y, max_x, max_y), muz = _render_uncached(
                sw, sh, weapon_id, pos, yaw, pitch, roll, mirror, fov_deg,
                outline, None, 0.0, 0.0, None, None, include_arms=True,
            )
            pad = 4
            bx0 = max(0, min_x - pad)
            by0 = max(0, min_y - pad)
            bx1 = min(sw, max_x + pad)
            by1 = min(sh, max_y + pad)
            if bx1 > bx0 and by1 > by0 and polys:
                surf = pygame.Surface((bx1 - bx0, by1 - by0), pygame.SRCALPHA)
                draw_poly = pygame.draw.polygon
                for _, pts, fill_c, line_c in polys:
                    shifted = [(vx - bx0, vy - by0) for vx, vy in pts]
                    draw_poly(surf, fill_c, shifted)
                    if line_c is not None:
                        draw_poly(surf, line_c, shifted, 1)
                cached = (surf, bx0, by0, muz)
            else:
                cached = (None, 0, 0, muz)
            _SPRITE_CACHE[key] = cached

        surf, bx0, by0, muz = cached
        if surf is not None:
            screen.blit(surf, (bx0 + ox_px, by0 + oy_px))
        return (muz[0] + ox_px, muz[1] + oy_px)

    polys, _, muz = _render_uncached(
        sw, sh, weapon_id, pos, yaw, pitch, roll, mirror, fov_deg,
        outline, mag_offset, mag_roll, bolt_back, left_hand_pos, shell_offset, include_arms=True,
    )
    draw_poly = pygame.draw.polygon
    for _, pts, fill_c, line_c in polys:
        shifted = [(vx + ox_px, vy + oy_px) for vx, vy in pts] if (ox_px or oy_px) else pts
        draw_poly(screen, fill_c, shifted)
        if line_c is not None:
            draw_poly(screen, line_c, shifted, 1)
    return (muz[0] + ox_px, muz[1] + oy_px)
