import os
from PIL import Image

SHEETS_DIR = r"C:\Users\intel\.gemini\antigravity\brain\4a64dd5f-1241-4ba4-96d2-4caf085701eb"
OUT_DIR = r"C:\Users\intel\Documents\Project Antigravity\checiken Game\realm_chicken_royale\assets\ui\icons"

SHEET_MAP = {
    "sheet_1_warrior_mage_v3_1797314799530.jpg": [
        "skill_warrior_leap.png",
        "skill_warrior_axe.png",
        "skill_mage_soar.png",
        "skill_mage_fireball.png",
    ],
    "sheet_2_assassin_hunter_1797314736155.jpg": [
        "skill_assassin_blink.png",
        "skill_assassin_bomb.png",
        "skill_hunter_dodge.png",
        "skill_hunter_blast.png",
    ],
    "sheet_3_weapons_1797314737673.jpg": [
        "weapon_warrior.png",
        "weapon_mage.png",
        "weapon_assassin.png",
        "weapon_hunter.png",
    ],
    "sheet_4_utility_potions_v2_1797314755439.jpg": [
        "skill_mount.png",
        "skill_ping.png",
        "item_potion_hp.png",
        "item_potion_armor.png",
    ],
    "sheet_5_forge_1797314739219.jpg": [
        "item_shard.png",
        "item_forge_anvil.png",
        "item_ability_scroll.png",
        "item_revive_phoenix.png",
    ],
}


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    # Use a 4.5% inset inside each quadrant to trim out grid divider gaps cleanly
    inset_frac = 0.045
    count = 0
    for sheet_name, icon_names in SHEET_MAP.items():
        path = os.path.join(SHEETS_DIR, sheet_name)
        img = Image.open(path).convert("RGBA")
        w, h = img.size
        hw, hh = w / 2.0, h / 2.0
        quads = [
            (0.0, 0.0, hw, hh),
            (hw, 0.0, float(w), hh),
            (0.0, hh, hw, float(h)),
            (hw, hh, float(w), float(h)),
        ]
        for (x0, y0, x1, y1), out_name in zip(quads, icon_names):
            qw, qh = x1 - x0, y1 - y0
            cx0 = int(round(x0 + qw * inset_frac))
            cy0 = int(round(y0 + qh * inset_frac))
            cx1 = int(round(x1 - qw * inset_frac))
            cy1 = int(round(y1 - qh * inset_frac))
            crop = img.crop((cx0, cy0, cx1, cy1))
            cw, ch = crop.size
            side = min(cw, ch)
            left = (cw - side) // 2
            top = (ch - side) // 2
            crop = crop.crop((left, top, left + side, top + side))
            out_img = crop.resize((256, 256), Image.Resampling.LANCZOS)
            out_path = os.path.join(OUT_DIR, out_name)
            out_img.save(out_path, "PNG")
            print(f"SAVED ICON: {out_path} ({out_img.size})")
            count += 1
    print(f"ALL {count} ICONS SLICED CLEANLY!")


if __name__ == "__main__":
    main()
