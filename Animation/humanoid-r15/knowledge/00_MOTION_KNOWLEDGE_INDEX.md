# Motion & Choreography Knowledge Base (`Animation/humanoid-r15/knowledge/`)

Kho dữ liệu tổng hợp toàn bộ kiến thức động tác, tư thế, góc khớp, timing 60fps/30fps và sinh cơ học (biomechanics) đã học từ **Anime Sakuga & Manga *Blue Lock***, ***Ao Ashi***, ***Captain Tsubasa***, **Pro 120fps Slow-Mo**, ***REMATCH* (Sloclap)** và ***Blue Lock: Rivals* / *Azure Latch***.

> **Cách dùng cho AI Agent:** Trước khi tạo bất kỳ animation người (Humanoid / Native R15) mới nào — bóng đá, hành động, thể thao tốc độ cao, sút, chuyền, đỡ bóng, rê bóng, xoạc, thủ môn, ăn mừng, Awakening — **đọc file tương ứng trong thư mục `knowledge/` này** để lấy đúng góc khớp (Pelvis, Spine, Chest, Shoulder, Elbow, Hip, Knee, Ankle), silhouette, anticipation/hitstop/follow-through và timing law.

---

## Danh Mục Tài Liệu Kiến Thức

| # | File | Dung Lượng | Nội Dung Trọng Tâm |
| :---: | :--- | :---: | :--- |
| **01** | [`01_BLUE_LOCK_ANIME_MANGA_FOOTBALL_BIBLE.md`](01_BLUE_LOCK_ANIME_MANGA_FOOTBALL_BIBLE.md) | 39.8 KB | **Kinh Thánh Animation Bóng Đá Đa Nguồn:** Bảng góc khớp R15/Motor6D đã kiểm chứng bằng mắt thật cho toàn bộ 26 frame *Blue Lock* + 28 frame đa nguồn (`ms01..ms28`), quy luật timing, chống lỗi Wave 1 và index frame gốc. |
| **02** | [`02_BLUE_LOCK_ANIME_FRAME_STUDY.md`](02_BLUE_LOCK_ANIME_FRAME_STUDY.md) | 16.4 KB | **Phân Tích 26 Frame Anime Sakuga & Manga *Blue Lock*:** Sút đứng có đà (cánh cung & xoắn lưng), sút khi đang chạy, Volley / Direct Shot, sút xoáy lòng trong, nhận bóng trái/phải & nhảy đỡ ngực Nagi, rê cắt hướng/feint/Rainbow Flick/bị bẻ mắt cá, xoạc 2 nhịp, thủ môn bay cản phá. |
| **03** | [`03_MULTI_SOURCE_FOOTBALL_FRAME_STUDY.md`](03_MULTI_SOURCE_FOOTBALL_FRAME_STUDY.md) | 23.4 KB | **Phân Tích 28 Frame Đa Nguồn (*Ao Ashi*, *Captain Tsubasa*, Pro 120fps, *REMATCH*):** 8 kiểu sút phân biệt hoàn toàn (Power, StrideDrive, Volley, Curve, Trivela, Knuckle, Chip, Backheel), đỡ bóng lệch trục/đỡ đùi, chuyền sệt vs chuyền bổng, ngả bàn đèn 3 pha (Bicycle Kick) & đánh đầu, giả sút ngoặt bóng, tì vai phòng ngự, GK W-Catch / đấm xà ngang / Side-Volley & góc camera sau lưng *REMATCH*. |
| **04** | [`04_BLUE_LOCK_RIVALS_ANIMATION_BLUEPRINT.md`](04_BLUE_LOCK_RIVALS_ANIMATION_BLUEPRINT.md) | 82.7 KB | **Bản Thiết Kế Toàn Hệ Thống (~88 Clip — 9 Nhóm):** Danh mục đầy đủ 9 nhóm động tác (Locomotion, Shooting, Passing, Receiving/Trapping, Dribbling/Skills, Defending/Tackling, Goalkeeper, Hit-Reactions/Ankle-Broken, Awakening/Flow/Celebration), phân tích chi tiết từng frame (60 FPS) cho 12 động tác trọng tâm, trigger & blending laws. |

---

## Quy Luật Cốt Lõi Khi Áp Dụng Vào Blender → Native R15

1. **Tư thế cánh cung & xoắn trục thân (Torso Twist + Counter-Arm Balance):** Không bao giờ đá bằng chân cứng đơ với thân thẳng đứng; luôn có đối trọng vai-hông (counter-rotation) và tay đối diện mở rộng giữ thăng bằng.
2. **Silhouette đọc được từ góc nhìn sau lưng (3rd-Person Rear Camera — bài học *REMATCH*):** Góc giơ chân, nghiêng thân (`35°–42°` khi nước rút/FlowDash), mở tay và trục vai phải rõ ràng ngay cả khi nhìn từ phía sau lưng nhân vật.
3. **4 Pha Động Học & Timing 1:1:** `Anticipation` (nén lực) → `Strike / Apex` (bùng nổ) → `Contact / Hitstop` (chốt lực) → `Follow-through & Recovery` (xả lực tự nhiên). Chạy đúng tốc độ authored (`~0.94×–1.02×`) với crossfade chỉ ở lúc chuyển clip (`blend = 1.0` ở steady state).
4. **Retarget lên Native Roblox R15 Avatar:** Toàn bộ động tác authoring trên rig Blender đều bake ra `ClipsV3` int16 và chạy trực tiếp lên 15 khớp `AnimationConstraint | Motor6D` thật của người chơi (xem [`../references/01_BLENDER_TO_NATIVE_R15_CLIPSV3_PIPELINE.md`](../references/01_BLENDER_TO_NATIVE_R15_CLIPSV3_PIPELINE.md)).
