"""graphics/weapon_paints.py - Cấu trúc SƠN MÀU & CHẤT LIỆU (Paint / Skin Palettes) tách riêng khỏi cấu trúc hình học súng.

Muốn đổi màu skin hoặc thêm bảng màu mới cho bất kỳ khẩu súng nào:
- Chỉ cần sửa bảng màu RGB & chất liệu (MAT_STD / MAT_GLOW / MAT_METAL) ngay trong file này.
- Không cần đụng vào tọa độ 3D hay cấu trúc hình học ở graphics/weapon_models.py!
"""

# ==============================================================================
# 1. CHẾ ĐỘ CHẤT LIỆU TÔ BÓNG 3D (MATERIAL SHADERS)
# ==============================================================================
MAT_STD = 0     # Vật liệu nhám / polymer / gỗ / vải chuẩn
MAT_GLOW = 1    # Tự phát sáng (pha lê, nham thạch, mắt quỷ, neon)
MAT_METAL = 2   # Kim loại ánh bóng (vàng kim, bạc, thép xanh, đồng cổ)

# ==============================================================================
# 2. BẢNG MÀU CHUNG (KIM LOẠI, ĐẠN ĐỒNG & GĂNG TAY TÁC CHIẾN)
# ==============================================================================
COMMON_PAINTS = {
    "metal": (62, 66, 74),
    "metal_dark": (32, 34, 40),
    "steel": (148, 154, 166),
    "silver": (214, 220, 232),
    "gold": (232, 186, 62),
    "champagne": (216, 186, 132),
    "copper": (208, 138, 68),
    "brass": (224, 180, 64),
    "shell_red": (212, 42, 48),
    "glove": (28, 31, 38),
    "glove_pad": (52, 58, 70),
    "glove_trim": (78, 86, 102),
    "sleeve": (42, 54, 72),
    "sleeve_dark": (28, 36, 48),
    "cuff": (34, 40, 52),
}

# ==============================================================================
# 3. CẤU TRÚC SƠN MÀU CHO TỪNG KHẨU SÚNG (15 VŨ KHÍ — KHỚP 100% SKIN GỐC)
# ==============================================================================
WEAPON_PAINTS = {
    # --- PISTOLS ---
    "CLASSIC": {
        "skin_name": "Prime Classic",
        "slide": (224, 230, 240),
        "trim": (238, 190, 52),
        "frame": (34, 36, 44),
        "grip": (94, 58, 146),
        "grip_rib": (68, 40, 108),
        "crystal": (146, 212, 255),
        "trigger": (132, 92, 188),
        "stripe": (214, 220, 232),
    },
    "GHOST": {
        "skin_name": "Sovereign Blade Ghost",
        "shroud": (176, 188, 206),
        "blade_edge": (218, 226, 240),
        "core": (26, 28, 34),
        "grip_inlay": (40, 44, 52),
        "collar": (118, 128, 144),
        "led": (230, 242, 255),
        "bullet_case": (214, 220, 232),
    },
    "SHERIFF": {
        "skin_name": "Neo Frontier Western Revolver",
        "barrel": (46, 50, 58),
        "frame": (78, 72, 68),
        "flute": (74, 78, 88),
        "nickel": (192, 196, 204),
        "wood": (102, 56, 38),
        "wood_hi": (132, 78, 52),
        "brass": (224, 180, 64),
        "loader_body": (32, 34, 40),
    },

    # --- SMGS ---
    "MP5": {
        "skin_name": "Jade Crystal Spectre",
        "jade": (88, 232, 132),
        "jade_deep": (46, 178, 96),
        "pearl": (230, 234, 240),
        "gold": (212, 180, 124),
    },
    "UMP": {
        "skin_name": "ARC Obsidian-Violet SMG",
        "body": (34, 32, 44),
        "slate": (54, 48, 68),
        "slot_dark": (18, 18, 24),
        "copper": (218, 152, 72),
        "neon": (206, 102, 255),
        "pad": (76, 72, 66),
    },

    # --- SHOTGUNS ---
    "M014": {
        "skin_name": "Gaia's Vengeance Shotgun",
        "bark_light": (192, 200, 214),
        "bark_mid": (146, 156, 174),
        "ruby": (238, 38, 56),
        "ruby_deep": (176, 20, 36),
        "leaf": (196, 34, 42),
    },
    "MAG-7": {
        "skin_name": "Elderflame Dragon Judge",
        "scale_dark": (62, 58, 78),
        "scale_hi": (88, 82, 108),
        "belly": (96, 78, 68),
        "horn": (182, 164, 142),
        "lava_fire": (255, 192, 42),
        "lava_deep": (242, 112, 24),
        "rock": (52, 48, 52),
    },

    # --- RIFLES ---
    "VANDAL": {
        "skin_name": "RGX 11z Pro Vandal",
        "lime": (146, 214, 58),
        "lime_glow": (176, 244, 78),
        "exo": (32, 36, 42),
        "poly": (76, 82, 88),
        "core_steel": (214, 220, 232),
    },
    "AK-47": {
        "skin_name": "Classic Tactical AK-47",
        "wood": (146, 62, 34),
        "wood_hi": (176, 84, 46),
        "receiver": (44, 48, 56),
        "dust_cover": (56, 60, 70),
        "bakelite": (168, 76, 32),
        "metal_dark": (32, 34, 40),
        "steel": (148, 154, 166),
        "bolt_steel": (214, 220, 232),
    },
    "M416": {
        "skin_name": "Obsidian Demon Rifle",
        "obsidian": (44, 44, 52),
        "plate": (64, 64, 74),
        "bronze": (152, 132, 110),
        "hellfire": (255, 86, 26),
        "ember": (196, 42, 22),
    },
    "PHANTOM": {
        "skin_name": "Spec-Ops Cyber Phantom",
        "titan": (36, 42, 52),
        "silver": (196, 206, 220),
        "cyan": (64, 218, 255),
        "collar": (148, 154, 166),
        "bullet_case": (214, 220, 232),
    },
    "GUARDIAN": {
        "skin_name": "Basalt & Amethyst Guardian",
        "basalt": (58, 58, 66),
        "basalt_hi": (86, 86, 96),
        "amethyst": (226, 82, 246),
        "amethyst_deep": (164, 46, 198),
        "amethyst_hi": (250, 165, 255),
    },

    # --- SNIPERS ---
    "M24": {
        "skin_name": "Dark Raven Marshal",
        "wood": (66, 48, 42),
        "slate": (68, 74, 92),
        "skull_hood": (88, 96, 116),
        "feather": (42, 68, 118),
        "claw_gold": (224, 184, 88),
        "bullet_tip": (214, 220, 232),
    },
    "AWM": {
        "skin_name": "Imperium Jade Dragon Operator",
        "jade": (42, 198, 152),
        "jade_deep": (24, 132, 104),
        "gold": (232, 190, 88),
        "silk": (192, 34, 44),
    },

    # --- MELEE ---
    "KNIFE": {
        "skin_name": "Tactical Serrated Knife",
        "blade": (214, 220, 232),
        "fuller": (24, 26, 32),
        "guard": (148, 154, 166),
        "handle": (40, 42, 50),
    },
}

# ==============================================================================
# 4. BẢNG SƠN MÀU KÍNH NGẮM SCOPE / HOLOGRAPHIC (ĐỒNG BỘ TỪNG SKIN)
#    (loại_kính, màu_vỏ_ngoài, màu_viền_nhấn, màu_tâm_laser, màu_kính_RGBA)
# ==============================================================================
OPTIC_THEMES = {
    "AWM": ("SNIPER", (226, 186, 84), (42, 198, 152), (72, 255, 168), (24, 110, 95, 26)),
    "M24": ("SNIPER", (74, 82, 104), (218, 180, 86), (255, 68, 68), (36, 58, 108, 24)),
    "GUARDIAN": ("ACOG", (56, 56, 66), (222, 84, 246), (250, 95, 255), (85, 35, 105, 18)),
    "VANDAL": ("HOLO", (34, 38, 46), (152, 224, 62), (175, 255, 75), (45, 85, 35, 16)),
    "AK-47": ("HOLO", (38, 42, 48), (156, 68, 38), (255, 62, 58), (40, 55, 65, 16)),
    "M416": ("HOLO", (44, 44, 52), (162, 138, 112), (255, 92, 34), (75, 35, 25, 16)),
    "PHANTOM": ("HOLO", (38, 46, 58), (64, 218, 255), (80, 235, 255), (25, 75, 98, 18)),
    "MP5": ("HOLO", (212, 182, 126), (88, 232, 132), (95, 255, 145), (30, 88, 55, 16)),
    "UMP": ("HOLO", (38, 34, 48), (218, 152, 72), (218, 112, 255), (65, 35, 88, 16)),
    "CLASSIC": ("REFLEX", (40, 42, 52), (236, 190, 56), (146, 220, 255), (35, 65, 95, 14)),
    "GHOST": ("REFLEX", (34, 38, 46), (182, 194, 212), (135, 235, 255), (40, 65, 85, 14)),
    "SHERIFF": ("REFLEX", (48, 46, 46), (196, 168, 96), (255, 72, 62), (65, 50, 38, 12)),
    "M014": ("REFLEX", (156, 166, 184), (238, 42, 58), (255, 64, 78), (85, 24, 34, 14)),
    "MAG-7": ("REFLEX", (58, 54, 74), (255, 186, 42), (255, 205, 52), (85, 52, 20, 14)),
}

_ALIAS = {"M1014": "M014", "MAG7": "MAG-7", "AK47": "AK-47"}


def resolve_weapon_key(weapon_id):
    k = str(weapon_id).upper()
    return _ALIAS.get(k, k)


def get_paint(weapon_id):
    """Lấy bảng sơn màu (dict) cho khẩu súng weapon_id."""
    key = resolve_weapon_key(weapon_id)
    return WEAPON_PAINTS.get(key, WEAPON_PAINTS["VANDAL"])


def get_optic_theme(weapon_id):
    """Lấy cấu hình màu kính ngắm Scope/Holographic cho weapon_id."""
    key = resolve_weapon_key(weapon_id)
    return OPTIC_THEMES.get(
        key, ("HOLO", (40, 44, 54), (90, 210, 255), (255, 70, 70), (35, 65, 85, 16))
    )
