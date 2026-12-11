"""graphics/weapon_models.py - Cấu trúc HÌNH HỌC 3D (Geometry / Structure) của toàn bộ 15 vũ khí.

File này chỉ quản lý hình khối, kích thước, khớp khóa nòng (bolt), băng đạn (mag), điểm bám tay trái (fore_grip / mag_grab / bolt_grab)
và mắt ngắm (sight_y / ads_z). Toàn bộ màu sơn được truyền vào qua tham số `p` từ graphics/weapon_paints.py.
"""
from graphics.weapon_paints import COMMON_PAINTS, MAT_STD, MAT_GLOW, MAT_METAL


# ==============================================================================
# CÁC BỘ PHẬN HÌNH HỌC DÙNG CHUNG (TAY CẦM, VÒNG CÒ, ĐẠN ĐỒNG, CÁNH TAY)
# ==============================================================================
def add_grip(m, color, x=-0.035, slope=0.035, length=0.115, z_half=0.016, mat=MAT_STD):
    m.extrude(
        [(x - 0.034, -0.02), (x + 0.02, -0.02),
         (x + 0.02 - slope, -0.02 - length), (x - 0.034 - slope, -0.02 - length + 0.01)],
        -z_half, z_half, color, mat,
    )


def add_trigger_guard(m, guard_col, trig_col=None, x=0.0, guard_mat=MAT_STD, trig_mat=MAT_METAL):
    t_col = COMMON_PAINTS["steel"] if trig_col is None else trig_col
    m.extrude([
        (x - 0.008, -0.022), (x - 0.002, -0.050), (x + 0.044, -0.050),
        (x + 0.054, -0.022), (x + 0.046, -0.022), (x + 0.038, -0.043), (x + 0.004, -0.043),
    ], -0.006, 0.006, guard_col, guard_mat)
    m.extrude([
        (x + 0.012, -0.020), (x + 0.021, -0.020), (x + 0.016, -0.040), (x + 0.009, -0.038),
    ], -0.003, 0.003, t_col, trig_mat)


def add_right_hand(m, pistol=False):
    """Dựng tay phải tác chiến riêng vào m.right_arm (tách rời để render icon súng không dính tay)."""
    cp = COMMON_PAINTS
    ra = m.new_right_arm()
    gx0 = -0.090 if pistol else -0.100
    ra.box(gx0, -0.014, -0.108, -0.030, -0.024, 0.028, cp["glove"])
    ra.box(gx0 + 0.008, -0.004, -0.050, -0.026, 0.014, 0.031, cp["glove_pad"], MAT_METAL)
    ra.box(-0.022, 0.018, -0.040, -0.025, 0.005, 0.024, cp["glove"])
    wrist = (-0.084, -0.102, 0.018)
    shoulder = (-0.38, -0.39, 0.17)
    ra.beam(wrist, (-0.13, -0.15, 0.045), 0.056, 0.052, cp["cuff"])
    ra.beam((-0.12, -0.14, 0.04), shoulder, 0.070, 0.064, cp["sleeve"])
    ra.beam((-0.14, -0.16, 0.055), (-0.25, -0.27, 0.11), 0.073, 0.030, cp["sleeve_dark"])


def build_left_arm_model(model_cls, hand_pos):
    """Dựng động cánh tay trái + găng chiến thuật bám theo tọa độ hand_pos."""
    cp = COMMON_PAINTS
    arm = model_cls()
    hx, hy, hz = hand_pos
    shoulder = (-0.34, -0.40, -0.27)
    elbow = (
        (hx + shoulder[0]) * 0.5 - 0.05,
        min(hy, shoulder[1]) * 0.55 + (hy + shoulder[1]) * 0.45 - 0.05,
        (hz + shoulder[2]) * 0.5 - 0.04,
    )
    wrist = (hx - 0.032, hy - 0.025, hz - 0.018)
    arm.beam(shoulder, elbow, 0.068, 0.064, cp["sleeve"])
    arm.beam(elbow, wrist, 0.062, 0.058, cp["sleeve"])
    arm.beam(wrist, (hx - 0.012, hy - 0.01, hz - 0.008), 0.054, 0.050, cp["cuff"])
    arm.box(hx - 0.036, hx + 0.036, hy - 0.030, hy + 0.024, hz - 0.026, hz + 0.024, cp["glove"])
    arm.box(hx - 0.026, hx + 0.028, hy - 0.012, hy + 0.026, hz - 0.031, hz - 0.018, cp["glove_pad"], MAT_METAL)
    arm.box(hx - 0.020, hx + 0.022, hy + 0.002, hy + 0.020, hz - 0.033, hz - 0.026, cp["glove_trim"])
    return arm


def add_mag_bullet(mg, x_center, y_top, col_case=None, col_tip=None):
    c_case = COMMON_PAINTS["brass"] if col_case is None else col_case
    c_tip = COMMON_PAINTS["copper"] if col_tip is None else col_tip
    mg.cyl(x_center - 0.024, x_center + 0.008, y_top + 0.006, 0.0, 0.0065, c_case, n=6, mat=MAT_METAL)
    mg.cyl(x_center + 0.008, x_center + 0.024, y_top + 0.006, 0.0, 0.0062, c_tip, n=6, r1=0.002, mat=MAT_METAL)


# ==============================================================================
# 1. CẤU TRÚC SÚNG LỤC (CLASSIC, GHOST, SHERIFF)
# ==============================================================================
def build_classic(model_cls, p):
    m = model_cls()
    L = 0.165
    m.extrude([(-0.054, 0.004), (L - 0.008, 0.004), (L - 0.022, -0.022), (0.015, -0.026), (-0.054, -0.022)],
              -0.013, 0.013, p["frame"])
    m.box(-0.044, -0.008, -0.010, 0.002, -0.015, 0.015, p["trim"], MAT_METAL)
    m.cyl(-0.01, L + 0.005, 0.017, 0.0, 0.0065, p["trim"], n=6, mat=MAT_METAL)
    m.extrude([(-0.068, 0.008), (-0.054, 0.024), (-0.048, 0.018), (-0.060, -0.002)], -0.004, 0.004, p["trim"], MAT_METAL)

    add_grip(m, p["grip"], x=-0.022, slope=0.036, length=0.112, z_half=0.015)
    for k in range(4):
        gy = -0.042 - k * 0.021
        gx = -0.026 - k * 0.007
        m.box(gx - 0.028, gx + 0.016, gy - 0.006, gy, -0.0165, 0.0165, p["grip_rib"])
    m.extrude([(-0.094, -0.136), (-0.036, -0.126), (-0.050, -0.092)], -0.017, 0.017, p["trim"], MAT_METAL)
    m.extrude([(-0.084, -0.130), (-0.045, -0.123), (-0.055, -0.100)], -0.018, 0.018, p["crystal"], MAT_GLOW)
    add_trigger_guard(m, p["trim"], trig_col=p["trigger"], x=-0.002, guard_mat=MAT_METAL)

    bl = m.new_bolt()
    bl.box(-0.056, 0.016, 0.004, 0.038, -0.015, 0.015, p["slide"], MAT_METAL)
    bl.box(0.056, L, 0.004, 0.038, -0.015, 0.015, p["slide"], MAT_METAL)
    bl.box(0.016, 0.056, 0.004, 0.038, -0.015, 0.003, p["slide"], MAT_METAL)
    bl.extrude([(-0.054, 0.007), (-0.004, 0.007), (-0.050, 0.030)], -0.0158, 0.0158, p["frame"])
    bl.beam((-0.046, 0.013, 0.0165), (-0.014, 0.022, 0.0165), 0.004, 0.004, p["stripe"], MAT_GLOW)
    bl.beam((-0.046, 0.013, -0.0165), (-0.014, 0.022, -0.0165), 0.004, 0.004, p["stripe"], MAT_GLOW)
    bl.box(-0.058, 0.020, 0.035, 0.040, -0.0158, -0.009, p["trim"], MAT_METAL)
    bl.box(-0.058, 0.020, 0.035, 0.040, 0.009, 0.0158, p["trim"], MAT_METAL)
    bl.box(0.068, L + 0.003, 0.035, 0.040, -0.0158, 0.0158, p["trim"], MAT_METAL)
    bl.box(-0.056, L + 0.001, 0.002, 0.007, -0.016, 0.016, p["trim"], MAT_METAL)
    bl.extrude([(L - 0.028, 0.040), (L - 0.004, 0.040), (L - 0.012, 0.050)], -0.004, 0.004, p["trim"], MAT_METAL)
    bl.box(-0.056, -0.040, 0.040, 0.048, -0.011, 0.011, p["trim"], MAT_METAL)

    mg = m.new_mag(hidden=True)
    mg.extrude([(-0.050, -0.025), (-0.008, -0.025), (-0.040, -0.126), (-0.082, -0.122)], -0.011, 0.011, p["grip_rib"])
    mg.box(-0.088, -0.034, -0.136, -0.123, -0.015, 0.015, p["trim"], MAT_METAL)
    add_mag_bullet(mg, -0.026, -0.025)

    add_right_hand(m, pistol=True)
    m.fore_grip = (-0.042, -0.072, -0.024)
    m.mag_grab = (-0.058, -0.115, -0.008)
    m.mag_base = (-0.062, -0.145, 0.0)
    m.bolt_grab = (-0.025, 0.034, -0.012)
    m.sight_y, m.ads_z = 0.066, 0.35
    m.muzzle = (L + 0.005, 0.020, 0.0)
    return m


def build_ghost(model_cls, p):
    m = model_cls()
    L = 0.165
    m.box(-0.062, L, -0.018, 0.016, -0.012, 0.012, p["core"])
    add_grip(m, p["core"], x=-0.026, slope=0.038, length=0.114, z_half=0.015)
    m.extrude([(-0.052, -0.042), (-0.024, -0.042), (-0.052, -0.118), (-0.076, -0.112)], -0.016, 0.016, p["grip_inlay"])
    m.extrude([
        (0.088, 0.012), (0.042, 0.012), (0.012, -0.052), (-0.018, -0.054),
        (-0.014, -0.044), (0.018, -0.040), (0.048, 0.004),
    ], -0.014, 0.014, p["shroud"], MAT_METAL)
    m.box(0.018, 0.078, -0.048, -0.036, -0.011, 0.011, p["core"])
    m.box(-0.002, 0.006, -0.038, -0.018, -0.003, 0.003, p["core"])

    m.taper_x(L - 0.005, L + 0.045, 0.004, 0.030, 0.012, -0.002, 0.034, 0.016, p["collar"], MAT_METAL)
    m.taper_x(L + 0.045, L + 0.205, -0.002, 0.034, 0.016, 0.014, 0.022, 0.004, p["shroud"], MAT_METAL)
    m.beam((L + 0.04, 0.018, 0.0), (L + 0.205, 0.018, 0.0), 0.034, 0.004, p["blade_edge"], MAT_METAL)

    bl = m.new_bolt()
    bl.extrude([
        (-0.058, 0.014), (L + 0.012, 0.014), (L + 0.024, 0.038),
        (L - 0.010, 0.036), (-0.048, 0.038), (-0.064, 0.024),
    ], -0.015, 0.015, p["shroud"], MAT_METAL)
    bl.box(-0.066, -0.046, 0.012, 0.032, -0.014, 0.014, p["core"])
    bl.box(-0.058, -0.048, 0.020, 0.024, -0.015, 0.015, p["led"], MAT_GLOW)

    mg = m.new_mag(hidden=True)
    mg.extrude([(-0.052, -0.025), (-0.010, -0.025), (-0.044, -0.128), (-0.084, -0.124)], -0.011, 0.011, p["core"])
    add_mag_bullet(mg, -0.028, -0.025, col_case=p["bullet_case"], col_tip=p["shroud"])

    add_right_hand(m, pistol=True)
    m.fore_grip = (-0.042, -0.072, -0.024)
    m.mag_grab = (-0.058, -0.115, -0.008)
    m.mag_base = (-0.062, -0.145, 0.0)
    m.bolt_grab = (-0.025, 0.032, -0.012)
    m.sight_y, m.ads_z = 0.058, 0.35
    m.muzzle = (L + 0.205, 0.018, 0.0)
    return m


def build_sheriff(model_cls, p):
    m = model_cls()
    m.box(-0.052, 0.050, -0.022, 0.038, -0.012, 0.012, p["frame"], MAT_METAL)
    m.cyl(0.050, 0.258, 0.024, 0.0, 0.0105, p["barrel"], n=8, mat=MAT_METAL)
    m.box(0.048, 0.256, 0.032, 0.041, -0.006, 0.006, p["barrel"], MAT_METAL)
    m.box(0.050, 0.195, 0.004, 0.015, -0.007, 0.007, p["frame"], MAT_METAL)
    m.box(0.238, 0.252, 0.041, 0.049, -0.0025, 0.0025, p["nickel"], MAT_METAL)
    m.box(-0.046, 0.046, 0.038, 0.045, -0.009, 0.009, p["nickel"], MAT_METAL)

    cyl_mag = m.new_mag(hidden=False)
    cyl_mag.cyl(-0.008, 0.048, 0.013, 0.0, 0.024, p["barrel"], n=8, mat=MAT_METAL)
    cyl_mag.box(0.002, 0.036, 0.010, 0.022, -0.0252, 0.0252, p["flute"], MAT_METAL)
    cyl_mag.cyl(-0.005, -0.002, 0.013, 0.0, 0.0246, p["brass"], n=8, mat=MAT_METAL)

    bl = m.new_bolt()
    bl.extrude([(-0.072, 0.030), (-0.056, 0.052), (-0.044, 0.048), (-0.048, 0.026)], -0.004, 0.004, p["nickel"], MAT_METAL)

    sh = m.new_shell()
    sh.cyl(-0.035, -0.010, 0.013, -0.052, 0.020, p["loader_body"], n=6)
    sh.cyl(-0.010, 0.025, 0.013, -0.052, 0.016, p["brass"], n=6, mat=MAT_METAL)

    m.extrude([
        (-0.054, -0.008), (-0.018, -0.020), (-0.046, -0.082),
        (-0.062, -0.138), (-0.114, -0.132), (-0.092, -0.068),
    ], -0.016, 0.016, p["wood"])
    m.extrude([(-0.056, -0.014), (-0.028, -0.024), (-0.046, -0.052), (-0.068, -0.042)], -0.017, 0.017, p["wood_hi"])
    m.box(-0.074, -0.068, -0.076, -0.070, -0.018, 0.018, p["nickel"], MAT_METAL)
    add_trigger_guard(m, p["nickel"], trig_col=p["barrel"], x=-0.012, guard_mat=MAT_METAL)

    add_right_hand(m, pistol=True)
    m.fore_grip = (-0.048, -0.076, -0.024)
    m.mag_grab = (0.015, 0.005, -0.052)
    m.bolt_grab = (-0.056, 0.044, 0.0)
    m.sight_y, m.ads_z = 0.068, 0.35
    m.muzzle = (0.258, 0.024, 0.0)
    return m


# ==============================================================================
# 2. CẤU TRÚC SMG (MP5, UMP)
# ==============================================================================
def build_mp5(model_cls, p):
    m = model_cls()
    m.extrude([(-0.12, -0.024), (0.14, -0.024), (0.18, 0.042), (-0.08, 0.046)], -0.020, 0.020, p["pearl"], MAT_METAL)
    m.box(-0.11, 0.16, 0.040, 0.050, -0.021, 0.021, p["gold"], MAT_METAL)
    m.extrude([(0.02, 0.012), (0.055, 0.028), (0.02, 0.042), (-0.015, 0.028)], -0.022, 0.022, p["jade"], MAT_GLOW)

    m.box(0.14, 0.33, -0.018, 0.036, -0.022, 0.022, p["jade"], MAT_GLOW)
    m.extrude([(0.14, 0.036), (0.34, 0.036), (0.355, 0.052), (0.13, 0.048)], -0.024, 0.024, p["gold"], MAT_METAL)
    m.extrude([(0.13, -0.018), (0.33, -0.018), (0.35, -0.038), (0.31, -0.030), (0.14, -0.030)],
              -0.024, 0.024, p["gold"], MAT_METAL)

    m.taper_x(0.35, 0.43, -0.006, 0.034, 0.020, -0.010, 0.038, 0.024, p["jade_deep"], MAT_GLOW)
    m.taper_x(0.43, 0.57, -0.010, 0.038, 0.024, 0.008, 0.022, 0.006, p["jade"], MAT_GLOW)
    m.extrude([(0.40, 0.014), (0.435, 0.028), (0.47, 0.014), (0.435, 0.000)], -0.026, 0.026, p["gold"], MAT_METAL)

    bl = m.new_bolt()
    bl.box(0.20, 0.24, 0.028, 0.046, -0.032, -0.014, p["gold"], MAT_METAL)

    mg = m.new_mag()
    mg.extrude([(0.045, -0.022), (0.105, -0.022), (0.158, -0.195), (0.094, -0.208)], -0.014, 0.014, p["jade"], MAT_GLOW)
    mg.extrude([(0.042, -0.022), (0.064, -0.022), (0.114, -0.205), (0.090, -0.212)], -0.016, 0.016, p["gold"], MAT_METAL)
    mg.box(0.092, 0.162, -0.218, -0.196, -0.017, 0.017, p["gold"], MAT_METAL)
    add_mag_bullet(mg, 0.075, -0.022, col_case=p["gold"], col_tip=p["jade"])

    add_grip(m, p["pearl"], x=-0.035, slope=0.042, length=0.112, z_half=0.016, mat=MAT_METAL)
    m.box(-0.112, -0.052, -0.138, -0.124, -0.018, 0.018, p["gold"], MAT_METAL)
    add_trigger_guard(m, p["gold"], trig_col=p["jade"], guard_mat=MAT_METAL, trig_mat=MAT_GLOW)
    m.cyl(-0.27, -0.11, 0.024, 0.0, 0.008, p["jade_deep"], n=6, mat=MAT_GLOW)
    m.extrude([(-0.26, 0.042), (-0.34, 0.036), (-0.36, -0.078), (-0.31, -0.082), (-0.28, -0.010)],
              -0.019, 0.019, p["gold"], MAT_METAL)
    m.extrude([(-0.27, 0.034), (-0.32, 0.028), (-0.33, -0.056), (-0.29, -0.012)], -0.020, 0.020, p["pearl"], MAT_METAL)

    m.box(-0.04, 0.03, 0.050, 0.068, -0.012, 0.012, p["gold"], MAT_METAL)
    m.box(-0.01, 0.005, 0.062, 0.074, -0.004, 0.004, p["jade"], MAT_GLOW)

    add_right_hand(m)
    m.fore_grip = (0.235, -0.022, -0.018)
    m.mag_grab = (0.095, -0.130, -0.010)
    m.mag_base = (0.125, -0.212, 0.0)
    m.bolt_grab = (0.218, 0.038, -0.028)
    m.sight_y, m.ads_z = 0.088, 0.38
    m.muzzle = (0.57, 0.015, 0.0)
    return m


def build_ump(model_cls, p):
    m = model_cls()
    m.box(-0.18, 0.34, -0.018, 0.040, -0.021, 0.021, p["body"])
    m.box(0.14, 0.36, -0.036, -0.016, -0.019, 0.019, p["pad"])
    m.taper_x(0.34, 0.41, 0.005, 0.034, 0.015, 0.012, 0.032, 0.011, p["slate"], MAT_METAL)
    m.extrude([(0.02, 0.040), (0.31, 0.040), (0.28, 0.066), (0.05, 0.066)], -0.013, 0.013, p["slate"])
    m.box(0.08, 0.25, 0.042, 0.054, -0.015, 0.015, p["slot_dark"])
    m.box(0.26, 0.30, 0.066, 0.076, -0.008, 0.008, p["copper"], MAT_METAL)
    m.box(0.12, 0.19, 0.066, 0.078, -0.012, 0.012, p["body"])

    m.cyl(0.08, 0.16, 0.020, 0.0, 0.025, p["body"], n=8)
    m.cyl(0.09, 0.11, 0.020, 0.0, 0.0268, p["copper"], n=8, mat=MAT_METAL)
    m.cyl(0.13, 0.15, 0.020, 0.0, 0.0268, p["copper"], n=8, mat=MAT_METAL)
    for zs in (-0.0216, 0.0216):
        m.beam((-0.14, 0.020, zs), (0.07, 0.020, zs), 0.005, 0.002, p["neon"], MAT_GLOW)
        m.beam((0.17, 0.020, zs), (0.32, 0.020, zs), 0.005, 0.002, p["neon"], MAT_GLOW)

    bl = m.new_bolt()
    bl.box(0.18, 0.22, 0.028, 0.044, -0.032, -0.015, p["copper"], MAT_METAL)

    mg = m.new_mag()
    mg.box(0.068, 0.116, -0.228, -0.020, -0.014, 0.014, p["body"])
    for k in range(6):
        vy = -0.048 - k * 0.026
        mg.box(0.084, 0.102, vy - 0.004, vy, -0.0155, 0.0155, p["neon"], MAT_GLOW)
    mg.box(0.065, 0.119, -0.240, -0.226, -0.016, 0.016, p["copper"], MAT_METAL)
    add_mag_bullet(mg, 0.092, -0.020, col_case=p["copper"], col_tip=p["neon"])

    add_grip(m, p["pad"], x=-0.036, slope=0.040, length=0.112, z_half=0.016)
    add_trigger_guard(m, p["body"], trig_col=p["copper"], trig_mat=MAT_METAL)
    m.box(-0.36, -0.18, 0.005, 0.042, -0.020, 0.020, p["body"])
    m.beam((-0.16, -0.018, 0.0), (-0.35, -0.065, 0.0), 0.032, 0.022, p["body"])
    m.box(-0.37, -0.33, -0.075, 0.044, -0.021, 0.021, p["pad"])

    add_right_hand(m)
    m.fore_grip = (0.235, -0.026, -0.018)
    m.mag_grab = (0.092, -0.135, -0.010)
    m.mag_base = (0.092, -0.242, 0.0)
    m.bolt_grab = (0.200, 0.036, -0.028)
    m.sight_y, m.ads_z = 0.108, 0.38
    m.muzzle = (0.41, 0.022, 0.0)
    return m


# ==============================================================================
# 3. CẤU TRÚC SHOTGUN (M014, MAG-7)
# ==============================================================================
def build_m1014(model_cls, p):
    m = model_cls()
    m.cyl(-0.08, 0.52, 0.020, 0.0, 0.016, p["ruby_deep"], n=6, mat=MAT_GLOW)
    m.taper_x(0.48, 0.62, 0.006, 0.034, 0.015, 0.016, 0.026, 0.004, p["ruby"], MAT_GLOW)

    m.beam((-0.14, 0.036, 0.0), (0.48, 0.038, 0.0), 0.034, 0.016, p["bark_light"])
    m.beam((-0.12, -0.012, 0.016), (0.22, 0.026, 0.020), 0.016, 0.018, p["bark_light"])
    m.beam((-0.12, -0.012, -0.016), (0.22, 0.026, -0.020), 0.016, 0.018, p["bark_light"])
    m.beam((0.10, 0.032, 0.018), (0.46, -0.006, 0.014), 0.015, 0.016, p["bark_mid"])
    m.beam((0.10, 0.032, -0.018), (0.46, -0.006, -0.014), 0.015, 0.016, p["bark_mid"])
    m.beam((0.02, -0.024, 0.0), (0.42, -0.018, 0.0), 0.030, 0.016, p["bark_mid"])
    m.beam((0.38, 0.034, 0.0), (0.50, 0.054, 0.0), 0.012, 0.010, p["bark_light"])
    m.beam((0.16, -0.022, 0.0), (0.28, -0.046, 0.0), 0.016, 0.012, p["bark_light"])

    m.beam((-0.10, 0.028, 0.0), (-0.44, -0.024, 0.0), 0.028, 0.020, p["bark_light"])
    m.beam((-0.16, 0.018, 0.0), (-0.42, 0.034, 0.0), 0.020, 0.014, p["bark_mid"])
    m.beam((-0.06, -0.020, 0.0), (-0.22, -0.098, 0.0), 0.026, 0.018, p["bark_mid"])
    m.beam((-0.22, -0.098, 0.0), (-0.44, -0.088, 0.0), 0.022, 0.015, p["bark_light"])
    m.beam((-0.44, -0.024, 0.0), (-0.45, -0.095, 0.0), 0.024, 0.018, p["bark_mid"])

    for lx, ly in ((0.50, -0.006), (0.24, -0.052), (-0.24, -0.112), (-0.36, 0.012)):
        m.extrude([(lx, ly), (lx + 0.022, ly - 0.014), (lx + 0.006, ly - 0.028), (lx - 0.012, ly - 0.012)],
                  -0.003, 0.003, p["leaf"], MAT_GLOW)

    add_trigger_guard(m, p["bark_mid"], trig_col=p["ruby"], trig_mat=MAT_GLOW)

    bl = m.new_bolt()
    bl.box(0.02, 0.11, 0.014, 0.032, 0.016, 0.024, p["bark_light"], MAT_METAL)
    sh = m.new_shell()
    sh.cyl(0.012, 0.068, -0.038, 0.0, 0.010, p["ruby"], n=6, mat=MAT_GLOW)
    sh.cyl(0.000, 0.014, -0.038, 0.0, 0.0105, p["bark_light"], n=6, mat=MAT_METAL)

    add_right_hand(m)
    m.fore_grip = (0.285, -0.022, -0.018)
    m.mag_grab = (0.045, -0.048, -0.010)
    m.bolt_grab = (0.075, 0.026, 0.028)
    m.sight_y, m.ads_z = 0.078, 0.45
    m.muzzle = (0.62, 0.020, 0.0)
    return m


def build_mag7(model_cls, p):
    m = model_cls()
    m.box(-0.14, 0.36, -0.008, 0.040, -0.025, 0.025, p["scale_dark"])
    m.box(-0.08, 0.38, -0.028, -0.005, -0.022, 0.022, p["belly"])
    for i in range(5):
        sx = -0.08 + i * 0.085
        m.extrude([(sx, 0.036), (sx + 0.075, 0.036), (sx + 0.055, 0.055), (sx - 0.010, 0.048)],
                  -0.022, 0.022, p["scale_hi"], MAT_METAL)
        if i in (2, 3):
            m.box(sx + 0.015, sx + 0.045, 0.022, 0.042, -0.026, 0.026, p["lava_fire"], MAT_GLOW)
    for gx in (0.02, 0.20):
        m.extrude([(gx, 0.052), (gx + 0.045, 0.052), (gx + 0.010, 0.078)], -0.006, 0.006, p["horn"])

    m.taper_x(0.36, 0.53, 0.016, 0.052, 0.028, 0.020, 0.044, 0.018, p["scale_dark"], MAT_METAL)
    m.extrude([(0.49, 0.042), (0.53, 0.040), (0.515, 0.072)], -0.006, 0.006, p["horn"])
    m.beam((0.40, 0.048, 0.018), (0.33, 0.074, 0.030), 0.014, 0.012, p["horn"])
    m.beam((0.40, 0.048, -0.018), (0.33, 0.074, -0.030), 0.014, 0.012, p["horn"])
    m.box(0.43, 0.46, 0.034, 0.042, -0.026, 0.026, p["lava_fire"], MAT_GLOW)
    m.taper_x(0.36, 0.51, -0.032, 0.002, 0.024, -0.046, -0.014, 0.016, p["belly"])
    m.box(0.41, 0.50, -0.018, 0.022, -0.016, 0.016, p["lava_deep"], MAT_GLOW)
    for fx in (0.44, 0.48, 0.51):
        m.box(fx, fx + 0.014, 0.008, 0.022, -0.015, 0.015, p["lava_fire"], MAT_GLOW)
        m.box(fx, fx + 0.014, -0.024, -0.008, -0.014, 0.014, p["lava_fire"], MAT_GLOW)

    bl = m.new_bolt()
    bl.beam((0.18, 0.008, 0.024), (0.12, -0.055, 0.032), 0.022, 0.018, p["scale_hi"])
    bl.beam((0.18, 0.008, -0.024), (0.12, -0.055, -0.032), 0.022, 0.018, p["scale_hi"])

    mg = m.new_mag()
    mg.cyl(0.02, 0.16, -0.092, 0.0, 0.068, p["rock"], n=8)
    mg.cyl(0.00, 0.18, -0.092, 0.0, 0.052, p["rock"], n=8)
    mg.beam((0.05, -0.062, 0.054), (0.11, -0.105, 0.054), 0.012, 0.010, p["lava_fire"], MAT_GLOW)
    mg.beam((0.11, -0.105, 0.054), (0.07, -0.132, 0.054), 0.012, 0.010, p["lava_fire"], MAT_GLOW)
    mg.beam((0.05, -0.062, -0.054), (0.11, -0.105, -0.054), 0.012, 0.010, p["lava_fire"], MAT_GLOW)
    mg.beam((0.11, -0.105, -0.054), (0.07, -0.132, -0.054), 0.012, 0.010, p["lava_fire"], MAT_GLOW)
    mg.cyl(0.06, 0.12, -0.026, 0.0, 0.014, p["lava_deep"], n=6, mat=MAT_GLOW)

    add_grip(m, p["scale_dark"], x=-0.040, slope=0.042, length=0.112, z_half=0.017)
    m.beam((-0.02, -0.025, 0.0), (0.05, -0.035, 0.0), 0.014, 0.012, p["horn"])
    m.extrude([
        (-0.14, 0.036), (-0.34, 0.028), (-0.42, -0.015), (-0.40, -0.072),
        (-0.36, -0.042), (-0.30, -0.010), (-0.14, -0.018),
    ], -0.020, 0.020, p["scale_dark"])

    add_right_hand(m)
    m.fore_grip = (0.245, -0.028, -0.024)
    m.mag_grab = (0.090, -0.105, -0.020)
    m.mag_base = (0.090, -0.165, 0.0)
    m.bolt_grab = (0.155, -0.030, -0.030)
    m.sight_y, m.ads_z = 0.096, 0.44
    m.muzzle = (0.52, 0.008, 0.0)
    return m


# ==============================================================================
# 4. CẤU TRÚC SÚNG TRƯỜNG (VANDAL, AK-47, M416, PHANTOM, GUARDIAN)
# ==============================================================================
def build_vandal(model_cls, p):
    m = model_cls()
    m.box(-0.14, 0.18, -0.026, 0.042, -0.020, 0.020, p["poly"])
    m.cyl(-0.06, 0.16, 0.016, 0.0, 0.011, p["core_steel"], n=6, mat=MAT_METAL)
    m.extrude([(0.16, 0.024), (0.39, 0.018), (0.38, -0.028), (0.15, -0.030)], -0.024, 0.024, p["lime"], MAT_GLOW)
    m.box(0.18, 0.38, 0.018, 0.044, -0.020, 0.020, p["poly"])
    m.cyl(0.38, 0.60, 0.010, 0.0, 0.012, p["lime"], n=8, mat=MAT_GLOW)
    m.cyl(0.58, 0.63, 0.010, 0.0, 0.015, p["lime_glow"], n=8, mat=MAT_GLOW)
    m.cyl(0.38, 0.50, 0.034, 0.0, 0.009, p["exo"], n=6)
    m.extrude([(0.47, 0.042), (0.50, 0.042), (0.49, 0.064)], -0.004, 0.004, p["lime_glow"], MAT_GLOW)

    m.box(-0.11, 0.36, 0.044, 0.054, -0.022, 0.022, p["exo"], MAT_METAL)
    for z_side in (-0.022, 0.022):
        m.beam((-0.09, 0.046, z_side), (0.04, -0.028, z_side), 0.010, 0.010, p["exo"], MAT_METAL)
        m.beam((0.04, -0.028, z_side), (0.18, 0.046, z_side), 0.010, 0.010, p["exo"], MAT_METAL)
        m.beam((0.18, 0.046, z_side), (0.32, 0.018, z_side), 0.009, 0.009, p["exo"], MAT_METAL)
    m.box(0.01, 0.09, 0.054, 0.064, -0.014, 0.014, p["lime_glow"], MAT_GLOW)

    bl = m.new_bolt()
    bl.box(0.03, 0.12, 0.022, 0.040, 0.016, 0.024, p["core_steel"], MAT_METAL)
    bl.box(0.09, 0.11, 0.028, 0.038, 0.022, 0.044, p["exo"])

    mg = m.new_mag()
    mg.extrude([(0.04, -0.026), (0.12, -0.026), (0.172, -0.212), (0.086, -0.226)], -0.014, 0.014, p["poly"])
    mg.extrude([(0.038, -0.026), (0.060, -0.026), (0.110, -0.224), (0.084, -0.228)], -0.016, 0.016, p["lime"], MAT_GLOW)
    for k in range(5):
        by = -0.058 - k * 0.030
        bx = 0.072 + k * 0.011
        mg.box(bx, bx + 0.032, by - 0.006, by, -0.0155, 0.0155, p["lime_glow"], MAT_GLOW)
    mg.box(0.084, 0.176, -0.236, -0.214, -0.017, 0.017, p["exo"])
    add_mag_bullet(mg, 0.082, -0.026, col_case=p["core_steel"], col_tip=p["lime_glow"])

    add_grip(m, p["poly"], x=-0.035, slope=0.038, length=0.114)
    m.extrude([(-0.068, -0.022), (-0.052, -0.022), (-0.090, -0.132), (-0.106, -0.126)], -0.017, 0.017, p["lime"], MAT_GLOW)
    add_trigger_guard(m, p["poly"], trig_col=p["lime_glow"], trig_mat=MAT_GLOW)
    m.box(-0.44, -0.14, 0.012, 0.046, -0.020, 0.020, p["lime"], MAT_GLOW)
    m.beam((-0.14, -0.012, 0.0), (-0.41, -0.088, 0.0), 0.026, 0.020, p["poly"])
    m.beam((-0.43, 0.040, 0.0), (-0.40, -0.092, 0.0), 0.030, 0.022, p["lime"], MAT_GLOW)

    add_right_hand(m)
    m.fore_grip = (0.265, -0.022, -0.016)
    m.mag_grab = (0.115, -0.145, -0.010)
    m.mag_base = (0.130, -0.235, 0.0)
    m.bolt_grab = (0.095, 0.034, 0.035)
    m.sight_y, m.ads_z = 0.098, 0.45
    m.muzzle = (0.63, 0.010, 0.0)
    return m


def build_ak47(model_cls, p):
    m = model_cls()
    m.box(-0.13, 0.18, -0.030, 0.038, -0.021, 0.021, p["receiver"], MAT_METAL)
    m.box(-0.12, 0.16, 0.038, 0.056, -0.018, 0.018, p["dust_cover"], MAT_METAL)
    m.box(0.18, 0.38, -0.028, 0.018, -0.025, 0.025, p["wood"])
    m.box(0.18, 0.36, 0.024, 0.050, -0.021, 0.021, p["wood_hi"])
    m.box(0.22, 0.32, 0.016, 0.025, -0.026, 0.026, p["metal_dark"])
    m.cyl(0.38, 0.61, 0.010, 0.0, 0.0105, p["metal_dark"], mat=MAT_METAL)
    m.cyl(0.36, 0.48, 0.038, 0.0, 0.009, p["receiver"], mat=MAT_METAL)
    m.extrude([(0.55, 0.016), (0.58, 0.016), (0.57, 0.066), (0.555, 0.066)], -0.004, 0.004, p["metal_dark"])
    m.taper_x(0.60, 0.65, 0.000, 0.020, 0.013, -0.002, 0.014, 0.012, p["receiver"], MAT_METAL)
    m.box(0.12, 0.165, 0.056, 0.068, -0.008, 0.008, p["steel"], MAT_METAL)

    bl = m.new_bolt()
    bl.box(0.03, 0.12, 0.024, 0.042, 0.016, 0.023, p["bolt_steel"], MAT_METAL)
    bl.box(0.09, 0.11, 0.030, 0.038, 0.022, 0.045, p["metal_dark"])

    mg = m.new_mag()
    mg.extrude([(0.04, -0.028), (0.12, -0.028), (0.176, -0.214), (0.090, -0.228)], -0.015, 0.015, p["bakelite"])
    mg.box(0.088, 0.178, -0.235, -0.215, -0.017, 0.017, p["receiver"], MAT_METAL)
    add_mag_bullet(mg, 0.082, -0.028)

    add_grip(m, p["wood"], x=-0.035, slope=0.036, length=0.112)
    add_trigger_guard(m, p["receiver"])
    m.extrude([(-0.13, 0.038), (-0.13, -0.030), (-0.43, -0.098), (-0.45, 0.016)], -0.020, 0.020, p["wood"])
    m.box(-0.458, -0.442, -0.098, 0.016, -0.021, 0.021, p["metal_dark"])

    add_right_hand(m)
    m.fore_grip = (0.265, -0.022, -0.016)
    m.mag_grab = (0.115, -0.145, -0.010)
    m.mag_base = (0.132, -0.235, 0.0)
    m.bolt_grab = (0.095, 0.036, 0.035)
    m.sight_y, m.ads_z = 0.098, 0.45
    m.muzzle = (0.65, 0.010, 0.0)
    return m


def build_m416(model_cls, p):
    m = model_cls()
    m.box(-0.16, 0.18, -0.024, 0.048, -0.022, 0.022, p["obsidian"])
    m.box(-0.14, 0.36, 0.046, 0.056, -0.016, 0.016, p["obsidian"], MAT_METAL)
    for zs in (-0.022, 0.022):
        m.beam((-0.12, 0.044, zs), (0.36, 0.044, zs), 0.008, 0.006, p["bronze"], MAT_METAL)
    m.extrude([(-0.08, 0.048), (0.03, 0.048), (0.01, 0.078), (-0.06, 0.082)], -0.021, 0.021, p["obsidian"], MAT_METAL)
    m.beam((-0.07, 0.078, 0.0), (0.02, 0.072, 0.0), 0.044, 0.007, p["bronze"], MAT_METAL)
    m.box(-0.05, -0.01, 0.056, 0.070, -0.023, 0.023, p["hellfire"], MAT_GLOW)
    m.box(-0.08, 0.14, 0.008, 0.016, -0.0235, 0.0235, p["ember"], MAT_GLOW)

    for i in range(4):
        px = 0.16 + i * 0.052
        m.extrude([(px, -0.026), (px + 0.048, -0.022), (px + 0.056, 0.044), (px + 0.008, 0.044)],
                  -0.025, 0.025, p["plate"], MAT_METAL)
    m.extrude([(0.06, -0.022), (0.15, -0.022), (0.14, -0.052), (0.04, -0.046)], -0.024, 0.024, p["bronze"], MAT_METAL)

    m.taper_x(0.37, 0.46, -0.022, 0.040, 0.022, -0.028, 0.036, 0.020, p["bronze"], MAT_METAL)
    m.box(0.39, 0.43, 0.014, 0.030, -0.023, 0.023, p["hellfire"], MAT_GLOW)
    m.taper_x(0.46, 0.68, -0.024, 0.036, 0.020, -0.008, 0.034, 0.014, p["obsidian"], MAT_METAL)

    bl = m.new_bolt()
    bl.box(-0.165, -0.125, 0.040, 0.054, -0.024, 0.024, p["bronze"], MAT_METAL)
    bl.box(0.02, 0.09, 0.018, 0.038, 0.019, 0.024, p["plate"], MAT_METAL)

    mg = m.new_mag()
    mg.extrude([(0.03, -0.028), (0.11, -0.028), (0.132, -0.198), (0.048, -0.208)], -0.015, 0.015, p["obsidian"])
    for k in range(4):
        sy = -0.055 - k * 0.036
        mg.box(0.042, 0.124, sy - 0.012, sy, -0.017, 0.017, p["plate"], MAT_METAL)
    mg.box(0.095, 0.122, -0.175, -0.055, -0.016, 0.016, p["ember"], MAT_GLOW)
    add_mag_bullet(mg, 0.070, -0.028, col_case=p["bronze"], col_tip=p["hellfire"])

    add_grip(m, p["obsidian"], x=-0.036, slope=0.040, length=0.114)
    add_trigger_guard(m, p["bronze"], trig_col=p["obsidian"], guard_mat=MAT_METAL)
    m.extrude([
        (-0.16, 0.044), (-0.42, 0.040), (-0.45, -0.015), (-0.42, -0.088),
        (-0.34, -0.080), (-0.28, -0.015), (-0.16, -0.020),
    ], -0.021, 0.021, p["obsidian"])
    m.beam((-0.18, 0.038, 0.0), (-0.41, 0.034, 0.0), 0.044, 0.014, p["bronze"], MAT_METAL)
    m.box(-0.39, -0.33, -0.052, 0.016, -0.022, 0.022, p["ember"], MAT_GLOW)

    add_right_hand(m)
    m.fore_grip = (0.265, -0.020, -0.018)
    m.mag_grab = (0.078, -0.135, -0.010)
    m.mag_base = (0.088, -0.215, 0.0)
    m.bolt_grab = (-0.145, 0.048, -0.015)
    m.sight_y, m.ads_z = 0.114, 0.44
    m.muzzle = (0.68, 0.014, 0.0)
    return m


def build_phantom(model_cls, p):
    m = model_cls()
    m.box(-0.14, 0.16, -0.022, 0.048, -0.021, 0.021, p["titan"], MAT_METAL)
    m.box(-0.12, 0.36, 0.026, 0.052, -0.022, 0.022, p["silver"], MAT_METAL)
    m.box(0.16, 0.38, -0.028, 0.026, -0.024, 0.024, p["titan"])
    m.box(-0.08, 0.34, 0.020, 0.027, -0.025, 0.025, p["cyan"], MAT_GLOW)
    m.box(-0.03, 0.065, 0.052, 0.060, -0.019, 0.019, p["titan"], MAT_METAL)
    m.box(-0.02, 0.055, 0.060, 0.065, -0.015, 0.015, p["cyan"], MAT_GLOW)
    m.cyl(0.38, 0.45, 0.012, 0.0, 0.012, p["collar"], n=8, mat=MAT_METAL)
    m.cyl(0.44, 0.69, 0.012, 0.0, 0.021, p["titan"], n=10, mat=MAT_METAL)
    m.cyl(0.50, 0.52, 0.012, 0.0, 0.0225, p["cyan"], n=10, mat=MAT_GLOW)

    bl = m.new_bolt()
    bl.box(-0.155, -0.125, 0.040, 0.054, -0.024, 0.024, p["silver"], MAT_METAL)
    bl.box(0.01, 0.08, 0.014, 0.034, 0.019, 0.023, p["silver"], MAT_METAL)

    mg = m.new_mag()
    mg.extrude([(0.022, -0.024), (0.092, -0.024), (0.114, -0.200), (0.044, -0.210)], -0.015, 0.015, p["titan"])
    mg.box(0.062, 0.082, -0.180, -0.055, -0.016, 0.016, p["cyan"], MAT_GLOW)
    mg.box(0.040, 0.116, -0.220, -0.200, -0.017, 0.017, p["silver"], MAT_METAL)
    add_mag_bullet(mg, 0.058, -0.024, col_case=p["bullet_case"], col_tip=p["cyan"])

    add_grip(m, p["titan"])
    add_trigger_guard(m, p["silver"], trig_col=p["cyan"], guard_mat=MAT_METAL, trig_mat=MAT_GLOW)
    m.cyl(-0.34, -0.14, 0.024, 0.0, 0.015, p["titan"])
    m.extrude([(-0.42, 0.052), (-0.27, 0.052), (-0.27, 0.0), (-0.31, -0.072), (-0.42, -0.076)],
              -0.020, 0.020, p["silver"], MAT_METAL)

    add_right_hand(m)
    m.fore_grip = (0.265, -0.020, -0.018)
    m.mag_grab = (0.068, -0.145, -0.010)
    m.mag_base = (0.078, -0.225, 0.0)
    m.bolt_grab = (-0.145, 0.048, -0.015)
    m.sight_y, m.ads_z = 0.094, 0.44
    m.muzzle = (0.69, 0.012, 0.0)
    return m


def build_guardian(model_cls, p):
    m = model_cls()
    m.taper_x(-0.16, 0.75, 0.008, 0.036, 0.016, 0.014, 0.032, 0.009, p["amethyst"], MAT_GLOW)
    m.taper_x(0.42, 0.66, -0.016, 0.004, 0.012, -0.006, 0.006, 0.005, p["amethyst_deep"], MAT_GLOW)

    m.extrude([(0.16, -0.026), (0.48, -0.018), (0.45, 0.022), (0.14, 0.026)], -0.025, 0.025, p["basalt"])
    m.extrude([(0.20, 0.030), (0.50, 0.028), (0.47, 0.050), (0.24, 0.052)], -0.020, 0.020, p["basalt_hi"], MAT_METAL)
    m.extrude([(-0.16, -0.022), (0.12, -0.028), (0.14, 0.024), (-0.14, 0.042)], -0.024, 0.024, p["basalt"])
    m.box(-0.08, 0.14, 0.038, 0.056, -0.018, 0.018, p["basalt_hi"], MAT_METAL)
    m.extrude([(-0.06, 0.054), (-0.02, 0.054), (-0.035, 0.076)], -0.012, 0.012, p["basalt_hi"])
    m.box(0.66, 0.70, 0.042, 0.054, -0.006, 0.006, p["amethyst"], MAT_GLOW)

    bl = m.new_bolt()
    bl.box(0.03, 0.12, 0.020, 0.040, 0.018, 0.026, p["amethyst"], MAT_GLOW)
    bl.box(0.09, 0.115, 0.026, 0.038, 0.022, 0.044, p["basalt_hi"])

    mg = m.new_mag()
    mg.extrude([(0.025, -0.022), (0.102, -0.022), (0.092, -0.156), (0.012, -0.148)], -0.015, 0.015, p["amethyst"], MAT_GLOW)
    mg.extrude([(0.045, -0.030), (0.075, -0.030), (0.068, -0.148), (0.038, -0.144)], -0.017, 0.017, p["amethyst_hi"], MAT_GLOW)
    add_mag_bullet(mg, 0.062, -0.022, col_case=p["basalt_hi"], col_tip=p["amethyst"])

    add_grip(m, p["basalt"], x=-0.042, slope=0.040, length=0.112)
    add_trigger_guard(m, p["basalt_hi"], trig_col=p["amethyst"], trig_mat=MAT_GLOW)
    m.extrude([
        (-0.16, 0.040), (-0.44, 0.036), (-0.47, -0.015), (-0.44, -0.096),
        (-0.38, -0.092), (-0.40, -0.030), (-0.28, 0.005), (-0.16, -0.015),
    ], -0.022, 0.022, p["basalt"])
    for sx, sy in ((-0.32, 0.002), (-0.37, -0.015), (-0.41, -0.035)):
        m.beam((sx, sy, 0.0), (sx - 0.055, sy - 0.042, 0.0), 0.016, 0.014, p["amethyst"], MAT_GLOW)

    add_right_hand(m)
    m.fore_grip = (0.295, -0.018, -0.018)
    m.mag_grab = (0.060, -0.105, -0.010)
    m.mag_base = (0.055, -0.160, 0.0)
    m.bolt_grab = (0.102, 0.034, 0.034)
    m.sight_y, m.ads_z = 0.112, 0.48
    m.muzzle = (0.75, 0.022, 0.0)
    return m


# ==============================================================================
# 5. CẤU TRÚC SÚNG TỈA (M24, AWM)
# ==============================================================================
def build_m24(model_cls, p):
    m = model_cls()
    m.cyl(0.18, 0.85, 0.014, 0.0, 0.012, p["wood"], r1=0.009)
    m.box(0.32, 0.64, 0.020, 0.032, -0.014, 0.014, p["slate"], MAT_METAL)
    m.extrude([(0.78, 0.022), (0.83, 0.022), (0.80, 0.042)], -0.003, 0.003, p["claw_gold"], MAT_METAL)
    m.extrude([(-0.14, -0.024), (0.36, -0.020), (0.32, 0.030), (-0.12, 0.038)], -0.022, 0.022, p["slate"], MAT_METAL)
    m.extrude([(0.24, -0.020), (0.35, -0.020), (0.31, -0.052), (0.27, -0.044)], -0.020, 0.020, p["slate"], MAT_METAL)
    m.box(0.28, 0.31, -0.058, -0.046, -0.008, 0.008, p["claw_gold"], MAT_METAL)

    m.cyl(-0.08, 0.20, 0.088, 0.0, 0.019, p["slate"], n=8, mat=MAT_METAL)
    m.extrude([(-0.10, 0.098), (0.16, 0.102), (0.04, 0.128), (-0.12, 0.112)], -0.022, 0.022, p["skull_hood"], MAT_METAL)
    for fx, fy in ((0.06, 0.072), (0.01, 0.062), (-0.04, 0.054), (-0.28, -0.038)):
        m.extrude([(fx, fy), (fx + 0.075, fy + 0.012), (fx + 0.045, fy - 0.018), (fx - 0.015, fy - 0.012)],
                  -0.024, 0.024, p["feather"], MAT_METAL)

    bl = m.new_bolt()
    bl.cyl(-0.08, 0.03, 0.026, 0.005, 0.009, p["slate"], n=6, mat=MAT_METAL)
    bl.beam((-0.045, 0.026, 0.014), (-0.055, 0.005, 0.052), 0.010, 0.010, p["claw_gold"], MAT_METAL)

    mg = m.new_mag(hidden=True)
    mg.box(0.02, 0.09, -0.095, -0.024, -0.013, 0.013, p["slate"])
    add_mag_bullet(mg, 0.055, -0.024, col_case=p["claw_gold"], col_tip=p["bullet_tip"])

    m.extrude([
        (-0.01, -0.022), (0.05, -0.022), (-0.05, -0.108), (-0.13, -0.138),
        (-0.15, -0.126), (-0.07, -0.092),
    ], -0.007, 0.007, p["slate"], MAT_METAL)
    m.box(0.010, 0.020, -0.045, -0.022, -0.003, 0.003, p["claw_gold"], MAT_METAL)
    m.extrude([(-0.12, 0.028), (-0.14, -0.036), (-0.45, -0.068), (-0.46, 0.018)], -0.020, 0.020, p["wood"])
    m.extrude([(-0.34, 0.032), (-0.48, 0.030), (-0.49, -0.092), (-0.44, -0.088), (-0.44, 0.010)],
              -0.022, 0.022, p["slate"], MAT_METAL)

    add_right_hand(m)
    m.fore_grip = (0.305, -0.022, -0.018)
    m.mag_grab = (0.055, -0.085, -0.010)
    m.mag_base = (0.055, -0.115, 0.0)
    m.bolt_grab = (-0.055, 0.010, 0.048)
    m.sight_y, m.ads_z = 0.092, 0.50
    m.muzzle = (0.85, 0.014, 0.0)
    return m


def build_awm(model_cls, p):
    m = model_cls()
    m.cyl(0.20, 0.82, 0.018, 0.0, 0.013, p["jade"], r1=0.011, mat=MAT_GLOW)
    m.taper_x(0.76, 0.94, 0.006, 0.030, 0.016, 0.010, 0.026, 0.010, p["gold"], MAT_METAL)
    m.cyl(0.70, 0.75, 0.018, 0.0, 0.0145, p["silk"], n=8)

    m.extrude([(-0.18, 0.002), (0.34, 0.006), (0.30, 0.046), (-0.16, 0.042)], -0.023, 0.023, p["jade"], MAT_GLOW)
    m.box(-0.16, 0.24, -0.016, 0.012, -0.024, 0.024, p["jade_deep"])
    m.extrude([
        (-0.08, -0.012), (0.32, 0.004), (0.35, -0.036), (0.16, -0.032),
        (0.10, -0.072), (-0.04, -0.056),
    ], -0.022, 0.022, p["gold"], MAT_METAL)
    m.box(0.02, 0.055, -0.010, 0.048, -0.025, 0.025, p["silk"])

    m.cyl(-0.14, 0.23, 0.102, 0.0, 0.020, p["jade"], n=10, mat=MAT_GLOW)
    m.cyl(0.19, 0.24, 0.102, 0.0, 0.025, p["gold"], n=10, r1=0.027, mat=MAT_METAL)
    m.cyl(-0.15, -0.12, 0.102, 0.0, 0.024, p["gold"], n=10, mat=MAT_METAL)
    m.cyl(0.02, 0.045, 0.102, 0.0, 0.023, p["gold"], n=10, mat=MAT_METAL)
    m.beam((0.14, 0.042, 0.0), (0.04, 0.096, 0.0), 0.015, 0.015, p["gold"], MAT_METAL)
    m.beam((-0.05, 0.042, 0.0), (-0.08, 0.096, 0.0), 0.015, 0.015, p["gold"], MAT_METAL)
    m.extrude([(-0.19, 0.044), (-0.11, 0.044), (-0.13, 0.072), (-0.21, 0.068)], -0.012, 0.012, p["gold"], MAT_METAL)

    bl = m.new_bolt()
    bl.cyl(-0.08, 0.03, 0.026, 0.005, 0.009, p["gold"], n=6, mat=MAT_METAL)
    bl.beam((-0.045, 0.026, 0.014), (-0.055, 0.005, 0.054), 0.010, 0.010, p["gold"], MAT_METAL)
    bl.box(-0.065, -0.045, -0.004, 0.014, 0.048, 0.064, p["jade"], MAT_GLOW)

    mg = m.new_mag()
    mg.extrude([(0.025, -0.042), (0.105, -0.042), (0.100, -0.126), (0.020, -0.118)], -0.014, 0.014, p["jade"], MAT_GLOW)
    mg.box(0.018, 0.104, -0.134, -0.118, -0.016, 0.016, p["gold"], MAT_METAL)
    add_mag_bullet(mg, 0.062, -0.042, col_case=p["gold"], col_tip=p["jade"])

    add_grip(m, p["gold"], x=-0.042, slope=0.038, length=0.112, mat=MAT_METAL)
    m.box(-0.082, -0.024, -0.095, -0.052, -0.0175, 0.0175, p["silk"])
    add_trigger_guard(m, p["gold"], trig_col=p["gold"], guard_mat=MAT_METAL, trig_mat=MAT_METAL)
    m.extrude([
        (-0.16, 0.042), (-0.48, 0.048), (-0.51, -0.015), (-0.48, -0.098),
        (-0.36, -0.088), (-0.30, -0.022), (-0.16, -0.018),
    ], -0.022, 0.022, p["jade"], MAT_GLOW)
    m.extrude([(-0.32, -0.018), (-0.49, -0.010), (-0.50, -0.104), (-0.38, -0.095)], -0.024, 0.024, p["gold"], MAT_METAL)
    m.box(-0.46, -0.42, 0.018, 0.052, -0.024, 0.024, p["silk"])

    add_right_hand(m)
    m.fore_grip = (0.305, -0.020, -0.018)
    m.mag_grab = (0.062, -0.098, -0.010)
    m.mag_base = (0.060, -0.136, 0.0)
    m.bolt_grab = (-0.055, 0.010, 0.048)
    m.sight_y, m.ads_z = 0.104, 0.52
    m.muzzle = (0.94, 0.018, 0.0)
    return m


# ==============================================================================
# 6. CẤU TRÚC DAO CẬN CHIẾN (KNIFE)
# ==============================================================================
def build_knife(model_cls, p):
    cp = COMMON_PAINTS
    m = model_cls()
    m.extrude([
        (0.030, -0.010), (0.160, -0.012), (0.245, 0.004),
        (0.290, 0.022), (0.195, 0.030), (0.030, 0.028),
    ], -0.0032, 0.0032, p["blade"], MAT_METAL)
    m.extrude([(0.045, 0.006), (0.205, 0.010), (0.235, 0.020), (0.045, 0.022)], -0.0042, 0.0042, p["fuller"])
    for i in range(6):
        tx = 0.055 + i * 0.021
        m.extrude([(tx, 0.028), (tx + 0.015, 0.028), (tx + 0.007, 0.037)], -0.003, 0.003, p["blade"], MAT_METAL)
    m.box(0.014, 0.032, -0.026, 0.046, -0.013, 0.013, p["guard"], MAT_METAL)
    m.extrude([
        (-0.115, 0.024), (0.014, 0.028), (0.014, -0.008),
        (-0.025, -0.014), (-0.065, -0.010), (-0.115, -0.018),
    ], -0.013, 0.013, p["handle"])
    m.cyl(-0.138, -0.114, 0.004, 0.0, 0.014, p["blade"], n=8, mat=MAT_METAL)

    ra = m.new_right_arm()
    ra.box(-0.105, -0.005, -0.036, 0.012, -0.026, 0.026, cp["glove"])
    ra.box(-0.085, -0.015, -0.012, 0.018, 0.016, 0.030, cp["glove_pad"], MAT_METAL)
    ra.beam((-0.075, -0.02, 0.0), (-0.40, -0.32, 0.14), 0.072, 0.066, cp["sleeve"])

    m.fore_grip = None
    m.muzzle = (0.290, 0.022, 0.0)
    return m


# Bảng ánh xạ tên súng -> hàm dựng cấu trúc hình học 3D
WEAPON_BUILDERS = {
    "CLASSIC": build_classic,
    "GHOST": build_ghost,
    "SHERIFF": build_sheriff,
    "MP5": build_mp5,
    "UMP": build_ump,
    "M014": build_m1014,
    "MAG-7": build_mag7,
    "AK-47": build_ak47,
    "VANDAL": build_vandal,
    "M416": build_m416,
    "PHANTOM": build_phantom,
    "GUARDIAN": build_guardian,
    "M24": build_m24,
    "AWM": build_awm,
    "KNIFE": build_knife,
}
