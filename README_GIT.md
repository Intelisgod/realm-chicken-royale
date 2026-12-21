# วิธีโหลดและอัปเดตเกม (Git)

Repo นี้เป็น public ใครก็โหลดได้ แต่จะส่งการแก้ไขขึ้นมาได้ต้องได้รับเชิญเป็น collaborator ก่อน

## แค่อยากเล่น (ง่ายสุด)

ไปที่ https://github.com/Intelisgod/realm-chicken-royale/releases/latest
โหลด `RealmChickenRoyale_Windows.zip` → แตกไฟล์ → ดับเบิลคลิก `RealmChickenRoyale.exe`
(อย่าใช้ปุ่ม Code → Download ZIP เพราะไฟล์โมเดล/เสียงจะไม่มาด้วย เกมจึงเปิดไม่ได้)

**อัปเดตในเกม** (ตั้งแต่เวอร์ชัน 2026.12.21c): เปิดเกมแล้วถ้ามีเวอร์ชันใหม่ จะมีกล่อง "มีเวอร์ชันใหม่" มุมขวาบนของหน้าเมนู
กด **อัปเดตเลย** → เกมโหลดไฟล์ใหม่ ปิดตัวเอง แล้วเปิดใหม่ให้เอง ไม่ต้องโหลด zip อีก
(เก็บโฟลเดอร์เกมไว้ที่ที่เขียนไฟล์ได้ เช่น Documents หรือ Desktop อย่าไว้ใน Program Files)

### ออกเวอร์ชันใหม่ (สำหรับคนทำเกม)
1. แก้ `BUILD_VERSION` ใน `realm_chicken_royale/scripts/ui/self_updater.gd` เป็นเวอร์ชันใหม่ (เช่น `2026.12.22`)
2. `tools/export_windows_release.ps1 -PackOnly` → ได้ `build/RealmChickenRoyale.pck` แล้วทำ zip ใหม่
3. สร้าง Release แท็ก `v<BUILD_VERSION>` แนบ **ทั้ง** `RealmChickenRoyale_Windows.zip` และ `RealmChickenRoyale.pck`
   ถ้ารุ่นนั้นต้องเปลี่ยน exe ด้วย ให้ใส่ `[exe-update]` ในคำอธิบาย Release เกมจะพาไปหน้าดาวน์โหลดแทน

## ครั้งแรก: โหลดโปรเจกต์ไว้แก้ไข

**แบบง่ายสุด (GitHub Desktop)**
1. ติดตั้ง GitHub Desktop: https://desktop.github.com แล้ว login ด้วยบัญชี GitHub ของตัวเอง
2. File → Clone repository → เลือก `Intelisgod/realm-chicken-royale` → Clone
   (ไฟล์โมเดล/เสียงเก็บด้วย Git LFS — GitHub Desktop โหลดให้อัตโนมัติ ประมาณ 800 MB)
3. เปิดโฟลเดอร์ที่ clone มา ดับเบิลคลิก `Play_Realm_Chicken_Royale.bat` เพื่อเล่น
   (ครั้งแรก Godot จะ import ไฟล์สักพัก)

**แบบ command line**
```
git lfs install
git clone https://github.com/Intelisgod/realm-chicken-royale.git
```

## อัปเดตเป็นเวอร์ชันล่าสุด

- GitHub Desktop: กด **Fetch origin** → **Pull origin**
- command line: `git pull`

## ส่งการแก้ไขของตัวเองขึ้นไป

- GitHub Desktop: ติ๊กไฟล์ที่แก้ → พิมพ์ข้อความสั้นๆ ช่อง Summary → **Commit to main** → **Push origin**
- command line: `git add -A`, `git commit -m "ข้อความ"`, `git push`

ถ้าสองคนแก้ไฟล์เดียวกันพร้อมกัน ให้ Pull ก่อนแล้วค่อย Push
ไฟล์ .glb / .blend / .png รวมกันไม่ได้ ตกลงกันก่อนว่าใครแก้ไฟล์ไหน

## ไม่ได้อยู่ใน repo (สร้างใหม่เองอัตโนมัติ)

- `realm_chicken_royale/.godot/` ซึ่ง Godot สร้างใหม่ตอนเปิดครั้งแรก
- ไฟล์สำรอง `.blend1` ของ Blender
