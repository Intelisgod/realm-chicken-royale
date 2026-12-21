# Realm Chicken Royale — คู่มือการเล่น

เกมแฟนตาซี 3D Battle Royale & Co-op แรงบันดาลใจจาก **Realm Royale Reforged** และโลกอบอุ่นสไตล์ **Studio Ghibli** (สร้างด้วย Godot 4.8 Vulkan Forward+ + โมเดล 3D CC0 + โมเดลปั้นพิเศษจาก Blender 5.3)

## วิธีเปิดเล่น
- ดับเบิลคลิก **`Play_Realm_Chicken_Royale.bat`** เพื่อเปิดเล่นทันที
- หรือดับเบิลคลิก **`Open_in_Godot_Editor.bat`** เพื่อเปิดดู/ปรับแต่งฉากและโมเดลใน Godot Editor

---

## ปุ่มควบคุมหลัก (Controls)
*(ปรับแต่งปุ่มและเปลี่ยนภาษา ไทย/อังกฤษ ได้ในแท็บ **ตั้งค่า** หรือเมนูพักเกม `Esc`)*

| ปุ่ม | คำสั่ง |
|---|---|
| `W / A / S / D` | เคลื่อนที่ |
| `Space` | กระโดด / กางเครื่องร่อน |
| `คลิกซ้าย` | โจมตี / ยิงอาวุธ |
| `คลิกขวา (ค้าง)` | เล็งซูม (ADS) |
| `Shift` | สกิลเคลื่อนที่ของคลาส (Heroic Leap / Soar / Blink / Dodge Roll) |
| `Q` | สกิลโจมตีของคลาส (Throwing Axe / Fireball / Concussion Bomb / Blast Arrow) |
| `F` | ท่าพิเศษประจำคลาส (`tactical_special`) |
| `C` | สกิลรูน (Rune Ability) |
| `R` | ท่าไม้ตาย Overcharge |
| `Ctrl` | หมอบ / สไลด์สายลม |
| `Z` | เรียกม้า / ลงจากม้า |
| `E` | เปิดหีบสมบัติ / เก็บของ / ใช้เตาหลอม Forge |
| `X` | ย่อยไอเทมบนพื้นเป็น **Shards** |
| `1` / `2` | ดื่มยาเพิ่มพลังชีวิต (HP) / ยาเพิ่มเกราะ (Armor) |
| `B` | กางกองไฟฟื้นฟู *(กดค้าง = ทั่งหลอมพกพา)* |
| `G` | ปักหมุด / เปิดวงล้อสั่งการ (Ping Wheel) |
| `T` | ท่าทาง & อุปกรณ์ (Emote / Utility Wheel) |
| `U` | ประสานพลังคู่หู (Duo Resonance Synergy) |
| `K` | แบ่งเสบียงให้คู่หู |
| `M` หรือ `Tab` | เปิดแผนที่เต็มเกาะ & สมุดตราประทับ (14 POIs) |
| `H` | เปิด/ปิดคู่มือปุ่มด่วน |
| `F9` | โหมดถ่ายภาพ (ซ่อน HUD) |
| `Esc` | หยุดเกม / ตั้งค่า / ปิดหน้าต่าง |

---

## โหมดการเล่น & จุดเด่น
1. **กลายเป็นไก่ (Chicken Mechanic — 3 ชีวิต):** เมื่อพลังชีวิตหมด คุณจะกลายร่างเป็นไก่สวมมงกุฎ! ต้องวิ่งหนีให้รอด **12 วินาที** เพื่อคืนร่างกลับมาสู้ต่อ (สามารถกลายร่างได้สูงสุด 3 ครั้งต่อแมตช์)
2. **เตาหลอม Forge (5 เมืองเตาหลอม / 14 จุดสำคัญบนเกาะ):** เก็บหรือย่อยไอเทมเป็น Shards แล้วเดินไปกด `E` ที่เตาหลอมเพื่อสร้างอาวุธ/รูนระดับ **Legendary**, คัมภีร์วิญญาณ, หรือปลุกพลัง Starforged — เมื่อเริ่มหลอมจะมี **ลำแสงควันสีส้มพุ่งขึ้นฟ้า** ให้ผู้เล่นอื่นเห็น
3. **Cozy Tour & Cozy Tour (2P):** โหมดเดินชมเกาะและซ้อมมือแบบ **ปลอดบอทศัตรู และปลอดวงหมอกบีบ** เรียกม้า `[Z]` ได้ทันที พร้อมเก็บตราประทับครบทั้ง 14 แห่ง และเมนูซ้อมมือ (Practice Sandbox) — เล่นคนเดียวได้จากแท็บ **เล่นเกม** หรือชวนแฟนเดินชมเกาะด้วยกันได้จากปุ่ม **Cozy Tour (2P)** ในแท็บ **LAN 2P**
4. **ชุบชีวิตคู่หู (Duo Co-op):** หากคู่หูถูกกำจัด สามารถนำ Shards 50 ชิ้นมาชุบชีวิตที่เตาหลอม Forge เมืองไหนก็ได้
5. **ห้องแต่งตัว (Ghibli Atelier 2.0):** แฟชั่นกว่า 340 ชิ้น + 21 เซตธีม ปลดล็อกฟรีตั้งแต่เริ่ม และซิงค์ให้เพื่อนเห็นครบทุกชิ้นผ่าน LAN

---

## วิธีเล่น 2 คนกับแฟน (Multiplayer LAN / Wi-Fi)
### 1) อยู่บ้านเดียวกัน / Wi-Fi เดียวกัน (LAN + ค้นหาอัตโนมัติ)
1. **เครื่องที่ 1 (Host):** เปิดเกม -> แท็บ **LAN 2P** -> กด **สร้างห้อง (Host)** ระบบจะประกาศห้องอัตโนมัติผ่าน UDP และแสดงเลข `IP ห้องของคุณ` (กดปุ่ม **คัดลอก IP** ได้)
2. **เครื่องที่ 2 (เพื่อน/แฟน):** เปิดแท็บ **LAN 2P** -> กด **เข้าห้อง (Join)** ระบบจะ **เริ่มสแกนหาห้อง LAN อัตโนมัติทันที** (UDP พอร์ต **7778**) -> คลิกที่ห้องที่พบเพื่อเข้าร่วม หรือกรอกเลข IP แล้วกด **เชื่อมต่อ**
3. **กด Ready & เริ่มเกม:** ทั้งคู่กด **พร้อมลุย! (Ready)** แล้วเครื่อง Host เลือกเริ่มได้ 3 แบบ:
   - **Duo Co-op:** ทีมเดียวกันสู้บอท
   - **Cozy Tour (2P):** เดินชมเกาะชิลล์ๆ ด้วยกัน 2 คน (ไม่มีบอท/ไม่มีวงหมอก)
   - **1v1 Duel (Bo3):** ดวลกันเอง 2 ใน 3
   - *(หากเชื่อมต่อไม่ได้ ให้กด Allow Firewall สำหรับ Godot หรือเปิดพอร์ต **UDP 7777** สำหรับตัวเกม และ **UDP 7778** สำหรับระบบค้นหาห้องอัตโนมัติ)*

### 2) อยู่คนละบ้าน (เล่นออนไลน์ผ่าน VPN)
- ติดตั้ง **Radmin VPN** หรือ **Tailscale** ทั้ง 2 เครื่องให้อยู่ในวงเดียวกัน จากนั้นนำเลข IP จากโปรแกรมมากรอกในช่อง **Join** ได้ทันที

---

## English Quick-Start

**Realm Chicken Royale** is a cozy 3D fantasy Battle Royale & 2P Co-op game inspired by *Realm Royale Reforged* and *Studio Ghibli*, built with Godot 4.8.

- **Launch:** Double-click `Play_Realm_Chicken_Royale.bat` (or `Open_in_Godot_Editor.bat` for the editor).
- **Switch Language:** Open the **Settings** tab (or press `Esc` in-match) and choose **`[EN] English`**.
- **Core Controls:** `WASD` Move · `Space` Jump/Glider · `LMB` Attack · `RMB` Aim · `Shift` Movement Skill · `Q` Combat Skill · `F` Class Special · `C` Rune · `R` Overcharge · `Z` Mount · `E` Interact/Forge · `X` Disenchant · `1/2` HP/Armor Potions · `B` Campfire (Hold: Anvil) · `G` Ping Wheel · `T` Emote Wheel · `U` Duo Synergy · `M/Tab` Map & 14-POI Stamp Book · `F9` Photo Mode.
- **Key Mechanics:**
  - **Chicken Survival:** Drop to 0 HP to turn into a chicken; survive **12 seconds** to revive (up to 3 times).
  - **Forges & World:** **5 Forge villages / 14 POIs** to explore and stamp. Spend 50 Shards at any Forge to resurrect a fallen Duo partner.
  - **Cozy Tour & Cozy Tour (2P):** Zero enemy bots, zero storm, instant `[Z]` mount, and a Practice Sandbox — solo from **Play**, or together from **LAN 2P**.
- **2P LAN / Wi-Fi Setup:**
  1. **Host:** Go to **LAN 2P** → **Host Room**.
  2. **Join:** Go to **LAN 2P** → **Join Room** — UDP auto-discovery starts automatically (or enter the Host's IP, e.g. `192.168.1.15`).
  3. **Start:** Ready up and launch **Duo Co-op**, **Cozy Tour (2P)**, or **1v1 Duel (Bo3)**. Allow **UDP 7777** (gameplay) and **UDP 7778** (LAN auto-discovery) through Windows Firewall. For online play across different networks, use **Radmin VPN** or **Tailscale**.
