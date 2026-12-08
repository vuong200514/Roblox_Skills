# Bản Phân Tích & Thiết Kế Hệ Thống Animation Chuẩn Blue Lock: Rivals cho GoalBreak

> [!IMPORTANT]
> **Phạm vi lượt này:** Chỉ nghiên cứu, kiểm kê thực trạng GoalBreak, đối chiếu nguồn **Blue Lock: Rivals** (Roblox), **Azure Latch**, **Blue Lock anime/manga** & sinh cơ học bóng đá thực tế, rồi phân tích đầy đủ danh sách animation phải có và thiết kế chi tiết từng frame. **Chưa chỉnh sửa bất kỳ script, rig hay asset nào.**

---

## 1. Chẩn Đoán Thực Trạng GoalBreak: Tại Sao Animation Hiện Tại Vẫn Chưa Đạt?

Qua kiểm kê trực tiếp Roblox Studio `GOALBREAK` (`placeId: 105948202461444`) và soi thẳng bằng mắt các bảng render QA của Wave 1 v2 ([qa_Kick.png](file:///d:/GoalBreak/assets/anim/qa/qa_Kick.png), [qa_Dribble.png](file:///d:/GoalBreak/assets/anim/qa/qa_Dribble.png), [qa_Slide.png](file:///d:/GoalBreak/assets/anim/qa/qa_Slide.png), [qa_Run.png](file:///d:/GoalBreak/assets/anim/qa/qa_Run.png)), có **2 nguyên nhân gốc** khiến animation hiện tại trông cứng, thiếu lực và chưa ra chất bóng đá anime:

### 1.1. Lỗi hình thể & chuyển động ngay trong từng clip Wave 1 (VERIFIED từ QA renders)

| Clip hiện tại | Lỗi nhìn thấy trực tiếp trên QA render | Hậu quả khi vào game |
| :--- | :--- | :--- |
| **`Kick`** ([qa_Kick.png](file:///d:/GoalBreak/assets/anim/qa/qa_Kick.png), [build_wave1.py](file:///d:/GoalBreak/scripts/anim/build_wave1.py#L763-L885)) | • Thân ngửa/nghiêng quá mức sang trái, **tay trái văng vút thẳng lên trời** như vẫy tay chứ không giang đối trọng.<br>• Chân sút vung thấp (đùi chưa vượt mốc `-120°`), trên rig hộp R15 bị **dính lẫn vào silhouette thân**, không thấy rõ cú quất chân.<br>• Không có bước lấy đà khi sút nhanh (giả định luôn nối từ `KickCharge` đứng im); frame cuối đứng đơ thẳng lại mất quán tính. | Cảm giác như nhân vật trượt ngã nhẹ sang một bên rồi gẩy bóng, thiếu uy lực "sấm sét" kiểu Blue Lock. |
| **`Dribble`** ([qa_Dribble.png](file:///d:/GoalBreak/assets/anim/qa/qa_Dribble.png), [build_wave1.py](file:///d:/GoalBreak/scripts/anim/build_wave1.py#L893-L995)) | • Ở nhịp nhử (`0.14–0.19s`), **tay phải giơ thẳng ra trước mặt** gần như đóng băng 3 frame liên tiếp.<br>• Khi cắt sang phải, hai tay giang cứng ngang kiểu đi trên dây, **không có chuyển động chân đảo/chạm đẩy bóng rõ ràng**. | Trông giống động tác lắc vai bị khựng hơn là cú đảo người qua hậu vệ. |
| **`Slide`** ([qa_Slide.png](file:///d:/GoalBreak/assets/anim/qa/qa_Slide.png), [build_wave1.py](file:///d:/GoalBreak/scripts/anim/build_wave1.py#L1007-L1125)) | • Mông ngồi bệt với **cả 2 chân cùng co hướng ra trước như ngồi cầu trượt**.<br>• Chân xoạc không duỗi hết cỡ sát mặt cỏ, chân gập không thu gót xuống dưới đùi, **tay ngoài giơ lên trời thay vì chống mặt cỏ giữ trục trượt**. | Nhìn như bị ngã ngửa ngồi xuống sân thay vì cú xoạc cắt bóng sắc bén. |
| **`Run`** ([qa_Run.png](file:///d:/GoalBreak/assets/anim/qa/qa_Run.png), [build_wave1.py](file:///d:/GoalBreak/scripts/anim/build_wave1.py#L551-L625)) | • Cánh tay gập còng sát ngực kiểu "T-Rex", biên độ đánh tay trước–sau hẹp.<br>• Chân sau đẩy ra sau chưa duỗi thẳng tạo **đường thẳng lực đẩy (Triple Extension)**, sải chân ngắn. | Chạy thiếu cảm giác lao vút tới trước như Chigiri/Isagi và không phân biệt được lúc **chạy không bóng** vs **chạy dẫn bóng**. |

### 1.2. Lỗi thiếu hụt hệ thống clip ngữ cảnh (VERIFIED từ Studio `ActionAnimations`, `LocomotionMath`, `InputController`)

Hiện tại GoalBreak đang đăng ký **39 clip** (trong đó **26 clip là Thủ môn**, **3 clip là `Vessel`**, **3 clip là `AerialBicycle`**), dẫn đến cầu thủ trên sân (Outfield) chỉ có vỏn vẹn **7–10 clip chung** cho mọi tình huống:
- **Thiếu hoàn toàn hệ thống Nhận bóng & Đỡ bước 1 (`Receive` / `Trap`):** Không có đỡ bóng sệt từ trái/phải, không có rướn người chạm bóng lệch trái/phải, không có nhảy lên đỡ ngực/đùi/chân.
- **Thiếu hoàn toàn hệ thống Chuyền bóng (`Pass`):** Không có chuyền má trong trái/phải, chuyền chọc khe, tạt bổng, đánh gót hay giơ tay xin bóng.
- **Sút bóng gộp chung 1 clip `Kick`:** Đứng sút có đà, đang chạy nước rút sút, sút 1 chạm volley, sút cứa lòng, thậm chí `Flick` (`InputController:949`) cũng dùng lại đúng 1 clip `Kick`!
- **Không có Đánh đầu (`Header`):** Thiếu đứng đánh đầu, nhảy cao đánh đầu, bay người đánh đầu và đẩy bóng trên đầu (`Header Dribble`).
- **Locomotion quá mỏng:** `LocomotionMath.classifyDirection` đã tính đủ `Forward / Backward / StrafeLeft / StrafeRight`, nhưng Outfield **chỉ có đúng `Idle / Walk / Run`**, không có chạy lùi, lết ngang phòng ngự, phanh đổi hướng hay chạy dẫn bóng riêng.
- **Dribble & Phòng ngự 1 chiều:** Chỉ có 1 clip `Dribble` lệch một bên và 1 clip `Slide`; không có cắt trái/cắt phải riêng, không có đảo chân/roulette/gắp bóng cầu vồng, không có cướp bóng đứng (`Standing Steal`) hay cắt đường chuyền trái/phải.
- **7/8 Style chưa có animation kỹ năng riêng:** `StyleDefinitions` có 8 Style (`VoltStriker`, `IronVanguard`, `BlazeStriker`, `PhantomWing`, `AegisKeeper`, `TitanWall`, `PrismWarden`, `Vessel`) nhưng hiện mới có 3 clip của `Vessel`.

---

## 2. Nghiên Cứu Nguồn Chuẩn: Blue Lock: Rivals, Azure Latch & Frame Truyện/Anime Blue Lock

### 2.1. Tổng hợp cơ chế & ngôn ngữ animation từ Blue Lock: Rivals & Blue Lock Anime/Manga

| Nguồn tham chiếu | Cơ chế / Cảnh chuẩn cần học | Đặc trưng chuyển động cần chuyển thể sang R15 GoalBreak |
| :--- | :--- | :--- |
| **Blue Lock: Rivals (Roblox)** | `M1` giữ lực/nhả sút, `Volley` sút ngay khi nhận chuyền (0 wind-up), `Pass` + `Overhead Pass` (nhảy + chuyền), `R` xin bóng, `E` Dribble / Steal, `Space` Rainbow Flick & Header / Header Dribble (tối đa 4 nhịp), `Slide` + Slide Turn, `Feint Shot`, `Ankle Breaker`, `GK` (`Space` jump block, `Q` / `A+Q` / `D+Q` dive, `T` super throw), Awakening & Cutscene. | Phản hồi input **cực nhanh (`0.05–0.12s` tới impact)**, phân biệt rõ nhịp **nhử chậm -> cắt bùng nổ -> khóa dáng**, có animation phản ứng rõ rệt cho đối thủ bị lừa (`AnkleBroken`) và cảm giác bóng dính/tách đúng frame chạm. |
| **Isagi Yoichi — Direct Shot & Two-Gun Volley** (Manga/Anime) | Sút 1 chạm không đỡ bước 1; bản nâng cấp giơ chân phải dọa rồi quất ngay bằng chân trái trên không. | Trọng tâm hạ thấp nhanh, hông mở rộng cực gọn, **thân xoay chéo cắt ngang mặt bóng**, mắt khóa chết bóng từ lúc bóng còn trên không, chân sút quất thành cung chéo mạnh + khóa cổ chân vuông góc. |
| **Nagi Seishiro — Black Hole Trap / Jumping Turn** (Manga/Anime) | Triệt tiêu 100% động năng của bóng rơi cao bằng mu bàn chân, ngực, đùi hoặc gót lưng trên không. | **Nguyên lý đảo ngược cú sút (`Impulse Cushioning`):** Ngay frame chạm bóng, bộ phận tiếp xúc (chân/ngực/đùi) **rút lùi đồng tốc theo hướng bóng rơi** rồi hạ trọng tâm mềm như lò xo — tạo tương phản "bóng tốc độ cao -> đứng yên tuyệt đối". |
| **Itoshi Rin — Curve Shot / Trivela / Opposite Dribble** (Manga/Anime) | Sút xoáy má trong vòng qua hàng rào; sút má ngoài Trivela; xoay người lừa ngược chiều hậu vệ. | Thân trên **nghiêng đối trọng rõ `20°–30°`** khỏi chân sút, hông quấn chặt rồi vung chân theo cung tròn quét ngang từ ngoài vào trong (má trong) hoặc chém vẩy cổ chân ra ngoài (Trivela). |
| **Michael Kaiser — Kaiser Impact** (Manga) | Tốc độ vung cẳng chân nhanh nhất thế giới — lấy đà nén cực gọn rồi bùng nổ chỉ trong vài frame. | **Tương phản tốc độ cực đoan:** Pha co chân + kéo hông chậm rõ nét (`10–14f`), sau đó pha duỗi gối quất bóng chỉ **`3–4f @ 60fps`** (như lò xo bật) + 2–3 frame overshoot mạnh. |
| **Meguru Bachira & Itoshi Sae — Elastic / Technical Dribble** (Manga/Anime) | Rê bóng nhịp lệch (staggered rhythm), hạ vai giả, đảo chân nhanh, cắt hướng bất ngờ. | Vai & đầu **đổ mạnh sang hướng giả trước chân 2–3 frame** để đánh lừa mắt người nhìn, sau đó chân trụ đạp đất bứt tốc sang hướng ngược lại với biên độ thân nghiêng sắc. |
| **Barou Shoei — Chop Dribble & King Shot** (Manga/Anime) | Chặt bóng ngang gắt 90° sau chân trụ + cú sút nã đại bác chạy đà thẳng. | Dáng thân nặng, áp lực lớn, tiếp đất dứt khoát (`heavy weight`), chân chặt bóng đánh mạnh từ gót/má trong đổi hướng tức thì kèm vai đẩy che bóng. |
| **Shidou Ryusei — Dragon Drive & Aerial Header** (Manga/Anime) | Ngả người vặn xoắn không tưởng trên không; đánh đầu bật cao uốn cong người hình cánh cung. | Cột sống (`LowerTorso -> UpperTorso -> Head`) uốn cong rõ hình **chữ C ngược (extension)** trước khi gập bật mạnh về trước như cánh cung nhả tên. |
| **Gagamaru Gin — Instinct GK Dive** (Manga/Anime) | Bay người ngang hết sải tay chạm góc chữ A, phản xạ bò cạp / vồ bóng thấp. | Đẩy bùng nổ từ chân phía gần bóng (`push-off leg`), **toàn thân từ mũi chân tới đầu ngón tay tạo 1 đường cung dài liền mạch**, không co rúm tay khi bay. |

### 2.2. Nguồn ảnh, video & tài liệu khuyến nghị để đối chiếu từng frame khi sản xuất

Để lúc vào giai đoạn dựng animation (các lượt sau) bám chuẩn từng frame mà không bị "tự bịa", danh sách nguồn đối chiếu tốt nhất chia làm 3 lớp:
1. **Lớp Video Game Reference (Timing & Readability trong Roblox R15):**
   - Tìm YouTube: `"Blue Lock Rivals all animations showcase"`, `"Blue Lock Rivals all styles moveset 60fps"`, `"Azure Latch all animations showcase"` — dùng tua từng frame (phím `,` và `.` trên YouTube) để đếm chính xác số frame `startup -> contact -> follow-through`.
2. **Lớp Frame Truyện & Anime Sakuga (Silhouette & Line of Action):**
   - **Blue Lock Manga (Yusuke Nomura):** Ch. 23–28 (Isagi Direct Shot đầu tiên), Ch. 49–55 (Nagi Jumping Turn & Trap), Ch. 78–86 (Rin Curve Shot & Bachira Dribble), Ch. 130–140 (Shidou Dragon Drive & U-20 Gagamaru Save), Ch. 161–165 (Kaiser Impact), Ch. 257–258 (Isagi Two-Gun Volley).
   - **Sakugabooru / YouTube Sakuga:** Tìm `"Blue Lock sakuga breakdown"` và `"Blue Lock U-20 match sakuga"` để xem smear/impact timing.
3. **Lớp Sinh Cơ Học Bóng Đá Thực Tế 240 FPS (Trọng lượng & Chân trụ chuẩn không trượt):**
   - Kênh YouTube slow-motion bóng đá: *Unisport*, *7mlc*, *Become Elite*, *EA Sports FC HyperMotion animation reel* — đặc biệt xem các clip slow-mo: *Running Instep Shot*, *Stationary Free Kick*, *First Touch Directional Control Left/Right*, *Chest Trap Cushion*, *Inside Foot Pass*, *Goalkeeper Top-Corner Dive*.

### 2.3. 6 Luật Vàng Chuyển Động Chuẩn Blue Lock Trên Rig R15 (Bắt Buộc Áp Dụng Khi Làm)

1. **Chuỗi Động Lực 15 Khớp — Không Xoay Đồng Bộ Kiểu Robot (`Proximal-to-Distal Kinetic Chain`):**
   - Mọi cú sút/chuyền/đánh đầu đều phát lực theo thứ tự trễ pha: **Chân trụ cắm đất -> Hông (`LowerTorso`) xoay trước `2–3f` -> Ngực (`UpperTorso`) kéo theo -> Đùi vung lên trong khi gối vẫn gập (`whip lag`) -> Gối bung thẳng cực nhanh + cổ chân khóa cứng chạm bóng -> Tay & vai quét tiếp `2–3f` sau va chạm**.
2. **Tương Phản Tốc Độ Nhanh–Chậm Cực Rõ (`Fast-Slow Pacing Envelope`):**
   - Một cú đá mượt và có lực **không bao giờ chạy đều tốc độ**. Tỷ lệ vàng trên 60 FPS:
     - **Nén / Lấy đà (`Anticipation`):** ~35–40% thời lượng (easing `EaseOut` chậm dần ở đỉnh nén để mắt kịp đọc rõ dáng vung).
     - **Bùng nổ (`Explosive Snap`):** chỉ **4–6 frame (`65–100ms`)** quét hết góc vung (easing `EaseInExpo` / `Linear` dốc đứng).
     - **Khóa lực + Vượt biên (`Impact Hitstop + Overshoot`):** giữ lực/giảm tốc 2–3 frame rồi **vượt góc xoay thân thêm `+6°..+10°`** (đây là bí quyết lớn nhất giúp cú đá có trọng lượng thật!).
     - **Xả đà & Hồi dáng (`Follow-through & Recovery`):** ~35–40% thời lượng (easing `EaseOutCubic` mềm, bước tiếp đất tự nhiên).
3. **Biên Độ Rõ Ràng Cho Rig Khối R15 (Tuân Thủ [pose-recipes.md](file:///d:/GoalBreak/.agents/skills/animation-and-vfx-sync/references/roblox-animation/pose-recipes.md)):**
   - Chân sút mạnh phải vung `UpperLeg.X` **vượt quá `-115°..-132°`** ở pha chạm/theo đà (nếu thấp hơn `-95°`, chân bị dính vào silhouette thân khối R15).
   - **Ngả người và xoắn thân dồn chủ yếu vào `UpperTorso`**, giữ tổng góc xoắn `LowerTorso + UpperTorso <= 55°` (quá sẽ trông như đang ngã).
   - **Tay đối trọng khi sút:** Tay phía chân trụ giang chéo ra trước–ngoài (`Shoulder X ≈ -35..-45°, Z ≈ +38..+46°, Elbow ≈ -50°`), tay phía chân sút quét thấp ra sau (`Shoulder X ≈ +38..+48°, Z ≈ -28..-34°`). Tuyệt đối không đưa tay vểnh thẳng lên trời như `qa_Kick` cũ.
4. **Chống Trượt Chân Trụ & Bù Cổ Chân (`Zero Foot-Slide`):**
   - Chân trụ phải tính ngược cổ chân theo công thức `Foot.X ≈ -(UpperLeg.X + LowerLeg.X)` để lòng bàn chân dán phẳng xuống mặt sân; gối chân trụ khuỵu nhẹ `12°–22°` hấp thụ trọng lực.
5. **Khóa Mắt Vào Bóng (`Head Counter-Stabilization`):**
   - Dù hông và vai xoay mạnh `40°–50°` khi lấy đà hay cắt bóng, khớp `Neck` luôn bù ngược để **đầu & ánh mắt khóa vào quả bóng** (khi sút/nhận bóng) hoặc **nhìn vào khung thành/đồng đội** (khi chuyền/chạy chỗ). Đây là chi tiết tạo "thần thái cầu thủ thật".
6. **Trái–Phải Đầy Đủ & Đồng Bộ Chạm Bóng 1:1:**
   - Mọi động tác bất đối xứng (nhận bóng trái/phải, bóng lệch trái/phải, chuyền trái/phải, rê cắt trái/phải, xoạc trái/phải, bay người GK trái/phải) phải có **cả 2 chiều Left & Right** (tác giả 1 bên chuẩn 100% rồi mirror chuẩn 15 khớp cho bên còn lại) và gắn `KeyframeMarker` chính xác ngay frame tiếp xúc bóng.

---

## 3. Danh Mục Toàn Bộ Animation Phải Có cho GoalBreak (~88 Clip — 9 Nhóm)

> Ký hiệu trạng thái: **`LÀM LẠI`** = đã có trong GoalBreak nhưng chưa đạt chuẩn | **`MỚI`** = chưa có, cần bổ sung mới | **`NÂNG CẤP`** = đã có bản nền nhưng cần tinh chỉnh mượt + đồng bộ chuẩn mới.
> Mức ưu tiên: **`P0`** (Cốt lõi — chơi vào thấy mượt ngay), **`P1`** (Hoàn thiện mọi tình huống bóng đá như Blue Lock: Rivals), **`P2`** (Style riêng, Awakening & Cutscene).

### Nhóm A — Di Chuyển Không Bóng & Có Bóng (Locomotion — 14 clip)

| # | Tên clip đề xuất | Trạng thái | Ưu tiên | Vai trò & khác biệt trực quan |
| :-: | :--- | :-: | :-: | :--- |
| A1 | `Idle_Ready` | LÀM LẠI | P0 | Tư thế sẵn sàng thấp trọng tâm kiểu striker (nhịp thở ngực + nhún nhẹ chân + xoay đầu quan sát nhẹ, không đứng đơ). |
| A2 | `Idle_WithBall` | MỚI | P0 | Đứng giữ bóng trong chân (1 chân đặt nhẹ cạnh/trên bóng, thân hơi nghiêng che bóng, sẵn sàng bứt hoặc chuyền). |
| A3 | `Idle_Exhausted` | MỚI | P1 | Khi stamina `< 15%`: hơi cúi lưng chống tay gần đùi, thở dốc gấp — tăng rõ feedback chiến thuật. |
| A4 | `Walk_OffBall` | LÀM LẠI | P0 | Đi bộ/chạy bước nhỏ di chuyển không bóng (gối nâng tự nhiên, tay đánh mềm đối nghịch vai–hông). |
| A5 | `Run_OffBall_Sprint` | LÀM LẠI | P0 | Chạy nước rút Blue Lock (`Predator Sprint`): thân đổ `22°–28°`, tay mở mạnh không bó T-Rex, chân sau duỗi hết lực đẩy. |
| A6 | `Dribble_Jog` | MỚI | P0 | **Chạy chậm dẫn bóng:** Trọng tâm thấp hơn `Walk`, thân hơi cúi nhìn bóng, tay mở rộng giữ thăng bằng, nhịp chân có micro-tap đẩy bóng mỗi 2 bước. |
| A7 | `Dribble_Sprint` | MỚI | P0 | **Chạy nước rút dẫn bóng:** Khác `Run_OffBall` — sải gọn hơn 1 chút, gối hạ thấp kiểm soát bóng, chân phải/trái có nhịp đẩy bóng dài về trước. |
| A8 | `Move_Backpedal` | MỚI | P0 | **Chạy lùi phòng ngự:** Đổ nhẹ người về trước, bước giật gót nhanh, 2 tay giữ cân bằng (khớp `LocomotionMath.Backward`). |
| A9 | `Move_StrafeLeft` | MỚI | P0 | **Lết ngang kèm người sang Trái (`Jockey`):** Trọng tâm thấp, gối khuỵu, chân trượt ngang không chéo vấp (khớp `StrafeLeft`). |
| A10 | `Move_StrafeRight` | MỚI | P0 | **Lết ngang kèm người sang Phải (`Jockey`):** Đối xứng chuẩn của A9 (khớp `StrafeRight`). |
| A11 | `Move_SharpBrakeTurn` | MỚI | P1 | **Phanh gấp & xoay người đổi hướng (`180°` / `90°`):** Khi đang sprint mà đổi ngược hướng đột ngột — hạ mông cắm gót phanh rồi bật xoay hông. |
| A12 | `Jump_Takeoff` | LÀM LẠI | P0 | Bật nhảy lên không (nhún gối sâu `0.06s` rồi bung duỗi thẳng toàn thân + đánh 2 tay kéo lên). |
| A13 | `Air_FallLoop` | MỚI | P0 | Treo/rơi trên không tự nhiên (2 tay mở nhẹ cân bằng, 1 gối hơi cao hơn gối kia — thay vì giữ cứng frame cuối của `Jump`). |
| A14 | `Land_SoftAndHeavy` | LÀM LẠI | P0 | Tiếp đất nhún 2 gối hấp thụ lực rồi bật ngay về tư thế chạy (tránh cảm giác rơi bịch đơ cứng). |

---

### Nhóm B — Nhận Bóng, Đỡ Bước 1 & Bóng Lệch Trái/Phải (Receiving & Traps — 10 clip)

> Đây là nhóm **đắt giá nhất** Owner nhắc trực tiếp ("nhận truyền bóng từ trái từ phải, nhảy lên đỡ bóng, bóng lệch trái lệch phải"). Có nhóm này game sẽ thoát hẳn cảm giác "bóng dính nam châm vào chân" mà sống động như bóng đá thật & Blue Lock!

| # | Tên clip đề xuất | Trạng thái | Ưu tiên | Ngữ cảnh kích hoạt & bản chất chuyển động |
| :-: | :--- | :-: | :-: | :--- |
| B1 | `ReceiveGround_FromLeft` | MỚI | P0 | **Nhận chuyền sệt từ bên Trái:** Quay đầu + mở hông trái đón hướng bóng, chân trái (hoặc má trong chân phải) mở ra hãm mềm lực rồi kéo bóng vào nhịp chạy trước mặt. |
| B2 | `ReceiveGround_FromRight` | MỚI | P0 | **Nhận chuyền sệt từ bên Phải:** Mở hông phải đón bóng từ bên phải, hãm mềm lực và xoay thân dẫn bóng tiếp. |
| B3 | `ReceiveGround_FrontTrap` | MỚI | P0 | **Nhận bóng sệt trực diện (`Sole/Inside Cushion`):** Nâng nhẹ bàn chân đón bóng, ngay khoảnh khắc chạm rút chân lùi theo quán tính bóng để triệt tiêu lực hoàn toàn. |
| B4 | `ReceiveBack_HalfTurn` | MỚI | P1 | **Nhận bóng quay lưng khung thành & xoay nửa người:** Tay sau đưa ra che hậu vệ, chân trong mở góc `90°` đẩy bước 1 xoay thoát áp lực. |
| B5 | `ReachTouch_BallLeft` | MỚI | P0 | **Bóng lệch Trái (đang chạy/đứng mà bóng ở lệch sang trái trục thân):** Thân nghiêng mạnh sang trái `20°–25°`, chân trái rướn dài ra ngoài dùng má ngoài/mũi giày kéo hoặc đẩy bóng trở lại đường chạy. |
| B6 | `ReachTouch_BallRight` | MỚI | P0 | **Bóng lệch Phải (bóng ở lệch sang phải trục thân):** Thân nghiêng mạnh sang phải, chân phải rướn dài chạm/kéo bóng về trục kiểm soát. |
| B7 | `JumpTrap_Chest` | MỚI | P0 | **Nhảy lên đỡ bóng bằng ngực:** Bật nhảy đón bóng tầm ngực–vai -> lúc bóng chạm **ưỡn ngực đón rồi lập tức hõm ngực + đổ nhẹ vai sau** để bóng rơi mềm xuống ngay trước chân khi tiếp đất. |
| B8 | `JumpTrap_Thigh` | MỚI | P1 | **Nhảy/Nâng đùi đỡ bóng tầm hông:** Nâng đùi song song mặt đất đón bóng rơi, hạ đùi xuống ngay khoảnh khắc tiếp xúc để hãm bóng nảy nhẹ. |
| B9 | `JumpTrap_AirFoot` | MỚI | P0 | **Nhảy lên đỡ bóng bằng chân trên không (kiểu Nagi Black Hole Trap):** Bật chân đón bóng trên cao bằng mu bàn chân duỗi mềm, rút cổ chân + hạ hông đồng nhịp với trọng lực — hãm chết bóng giữa không trung! |
| B10 | `Trap_HeelSpin` | MỚI | P2 | **Đỡ bóng bằng gót xoay người (Style/High-skill Trap):** Bóng đi hơi quá sau lưng -> đánh gót chạm nhẹ trên không đồng thời xoay người 180° đón bóng rơi trước mặt. |

---

### Nhóm C — Chuyền Bóng Theo Hướng & Cự Ly (Passing — 7 clip)

| # | Tên clip đề xuất | Trạng thái | Ưu tiên | Ngữ cảnh & bản chất chuyển động |
| :-: | :--- | :-: | :-: | :--- |
| C1 | `PassGround_Right` | MỚI | P0 | **Chuyền sệt má trong sang Phải/Thẳng (chân phải):** Cắm chân trụ chĩa mũi giày về mục tiêu, mở khớp hông phải `45°–60°` đẩy phẳng lòng bàn chân gọn và sắc, ít giật thân trên. |
| C2 | `PassGround_Left` | MỚI | P0 | **Chuyền sệt má trong sang Trái/Thẳng (chân trái):** Đối xứng chuẩn cho hướng chuyền lệch trái hoặc chân thuận trái. |
| C3 | `PassDriven_Long` | MỚI | P1 | **Chuyền chọc khe / Chuyền dài tốc độ cao:** Sải lấy đà lớn hơn chuyền ngắn, khóa cổ chân thấp chém bằng mu trong cho bóng đi căng sệt mặt cỏ. |
| C4 | `PassLob_Cross` | MỚI | P0 | **Chuyền bổng / Tạt cánh (`Overhead Pass`):** Thân ngả ra sau `15°–20°`, mũi giày xúc sâu dưới đáy bóng rồi hất cao theo cung mở — phân biệt hẳn với chuyền sệt. |
| C5 | `Pass_Backheel` | MỚI | P1 | **Chuyền giật gót (khi mục tiêu ở sau lưng):** Bước chân trụ qua bóng rồi giật mạnh gót chân sau ngược lại + ngoái đầu nhẹ nhìn góc chuyền. |
| C6 | `Pass_FirstTouchRedirect` | MỚI | P1 | **Chuyền 1 chạm đổi hướng (Wall Pass / Tiki-Taka):** Không dừng bóng — xoay nhanh cổ chân đệm 1 chạm ngay khi bóng vừa tới từ trái/phải. |
| C7 | `CallForPass_Overlay` | MỚI | P1 | **Giơ tay xin bóng (phím `R` như Blue Lock: Rivals):** Animation **Upper-body overlay** (chạy đè chỉ lên vai–tay–đầu để vừa chạy nước rút vừa giơ tay chỉ khoảng trống xin chuyền!). |

---

### Nhóm D — Sút Bóng Theo Ngữ Cảnh (Contextual Shooting — 11 clip)

> Giải quyết trọn vẹn yêu cầu của Owner: *"sút lúc chạy lúc đứng có đà hay j đó"*, bóng lệch trái/phải, sút 1 chạm, sút xoáy, nhử sút!

| # | Tên clip đề xuất | Trạng thái | Ưu tiên | Ngữ cảnh & bản chất chuyển động |
| :-: | :--- | :-: | :-: | :--- |
| D1 | `ShotStationary_Charge` | LÀM LẠI | P0 | **Gồng lực sút đứng có đà:** Hạ trọng tâm chéo `35°` sang trái bóng, kéo chân sút về sau cao + vặn vai/hông tích lực (`coiled spring`), có nhịp rung cơ nhẹ ở đỉnh giữ lực. |
| D2 | `ShotStationary_PowerKick` | LÀM LẠI | P0 | **Sút đứng có đà (Planted Power Shot):** Có nhịp bước dấn cắm chân trụ cạnh bóng -> xoay hông mạnh -> quất mu bàn chân cao vượt `-125°` -> bật nhẹ khỏi đất + tiếp đất về trước bằng chân sút (`scissor landing`). |
| D3 | `ShotRunning_Charge` | MỚI | P0 | **Gồng lực khi đang chạy đà (Running Wind-Up):** Nhân vật **KHÔNG đứng khựng lại**! Giữ nhịp bước chạy lao tới trong khi cánh tay mở rộng và chân sút kéo nhanh hơn ở bước cuối. |
| D4 | `ShotRunning_StrideDrive` | MỚI | P0 | **Sút khi đang chạy nước rút (`Stride-to-Strike`):** Chuyển hóa trực tiếp vận tốc chạy thẳng thành lực đá: 1 bước dài cắm chân trụ nghiêng phanh + thân đổ về trước đè bóng đi căng sát đất/góc xa + lao vút tiếp 2 bước sau khi sút. |
| D5 | `ShotVolley_DirectRight` | MỚI | P0 | **Sút 1 chạm / Volley bóng sống (Isagi Direct Shot — bóng bên phải/trước):** Gần như 0 wind-up dài, nghiêng thân ngang mặt đất, chân phải quất chéo ngang như lưỡi kéo chặt giữa không trung! |
| D6 | `ShotVolley_DirectLeft` | MỚI | P1 | **Sút 1 chạm / Volley bên trái (hoặc chân trái):** Đối xứng cho đường chuyền tạt từ bên phải sang hoặc bóng lệch trái. |
| D7 | `Shot_HalfVolley` | MỚI | P1 | **Sút nửa nảy (bóng vừa chạm đất bật lên):** Gối chân trụ khuỵu rất sâu, thân trên gập đè chặt trên bóng để bóng không bay vọt xà, quất cẳng chân siêu nhanh. |
| D8 | `ShotCurve_InsideBend` | MỚI | P0 | **Sút cứa lòng má trong (Rin Curve Shot — kích hoạt khi có `KickCurve`):** Tiếp cận góc nghiêng lớn `45°`, thân ngả ngược đối trọng rõ, vung chân quét vòng cung từ ngoài vào trong quấn xoáy vào bóng. |
| D9 | `ShotCurve_Trivela` | MỚI | P1 | **Sút má ngoài (Trivela — khi bóng lệch sang ngoài chân thuận):** Chạy gần bóng, gập cổ chân vào trong rồi vẩy má ngoài hất ngang cực gắt — silhouette rất "Blue Lock". |
| D10 | `Shot_ChipLob` | MỚI | P1 | **Sút lốp bóng / Chích mũi qua đầu GK:** Bước phanh gấp sát bóng, dừng follow-through ngắn đột ngột (`stab & stop`), mũi giày chích xuống gầm bóng. |
| D11 | `Shot_FeintCancel` | MỚI | P1 | **Nhử sút (Shot Feint — khi bấm `KickCancel` sau khi đã gồng):** Vung mạnh chân dọa sút tới sát bóng rồi phanh cứng giữa chừng, kéo bóng ngang bằng gầm/má trong đổi hướng làm GK/hậu vệ đổ người sớm! |

*(Cộng thêm 3 clip **Aerial Bicycle** `AerialBicycleCharge`, `AerialBicycleKick`, `AerialBicycleStrike` đã có — cần **NÂNG CẤP** biên độ uốn cong lưng & vòng xoay 360° chuẩn Shidou Dragon Drive.)*

---

### Nhóm E — Đánh Đầu & Không Chiến (Headers & Aerial — 4 clip)

| # | Tên clip đề xuất | Trạng thái | Ưu tiên | Ngữ cảnh & bản chất chuyển động |
| :-: | :--- | :-: | :-: | :--- |
| E1 | `Header_Standing` | MỚI | P1 | **Đánh đầu tại chỗ / Đánh đầu nhẹ:** Nhún chân tại chỗ, ngả nhẹ cổ + vai rồi đẩy trán dứt khoát điều hướng bóng. |
| E2 | `Header_JumpPower` | MỚI | P0 | **Nhảy bật cao đánh đầu (Power Jump Header):** Bật cao thu chân, **uốn cong lưng + ưỡn ngực hình cánh cung + 2 tay kéo sau**, rồi **gập bụng & giáng trán mạnh xuống** kèm 2 tay quật về sau. |
| E3 | `Header_Diving` | MỚI | P1 | **Bay người đánh đầu (Diving Header — khi bóng thấp & xa trước mặt):** Phóng toàn thân song song mặt cỏ, đánh trán đập bóng rồi chống 2 tay trượt ngực tiếp đất. |
| E4 | `Header_DribbleTap` | MỚI | P1 | **Đẩy bóng liên tiếp trên đầu (`Header Dribble` kiểu Blue Lock: Rivals):** Nhảy nhịp ngắn liên tục, đầu ngẩng + cổ gật nảy bóng đều lên trên trước mặt. |

---

### Nhóm F — Rê Bóng, Kỹ Thuật Qua Người & Phản Ứng (Dribbling & Reactions — 8 clip)

| # | Tên clip đề xuất | Trạng thái | Ưu tiên | Ngữ cảnh & bản chất chuyển động |
| :-: | :--- | :-: | :-: | :--- |
| F1 | `Dribble_CutLeft` | LÀM LẠI | P0 | **Nhử phải – Cắt sang Trái (`Shoulder Drop Cut Left`):** Đổ vai & đầu sang phải mạnh để lừa, cắm chân phải đạp đất rồi dùng má trong/ngoài đẩy bóng cắt vút sang trái. |
| F2 | `Dribble_CutRight` | MỚI | P0 | **Nhử trái – Cắt sang Phải (`Shoulder Drop Cut Right`):** Đối xứng hoàn hảo của F1 — chọn theo phím `A/D` người chơi đang nhấn! |
| F3 | `Dribble_Stepover` | MỚI | P1 | **Đảo chân nhanh (`Stepover / Scissors`):** Chân đảo vòng nhanh quanh trước bóng trong khi vai đổ lệch hướng, rồi bứt tốc bằng chân còn lại. |
| F4 | `Dribble_ChopCut` | MỚI | P1 | **Chặt bóng gắt kiểu Barou (`Ronaldo/Barou Chop`):** Nhảy nhấc nhẹ 1 nhịp, dùng má trong chân sau chặt bóng chéo sau chân trụ đổi hướng 90° cực gắt. |
| F5 | `Dribble_Roulette` | MỚI | P2 | **Xoay người Marseille Roulette 360°:** Giẫm gầm chân kéo bóng -> xoay lưng che hậu vệ -> chân kia kéo bóng thoát ra trước. |
| F6 | `Flick_Rainbow` | MỚI | P0 | **Gắp bóng cầu vồng (`Rainbow Flick` — thay thế chỗ `InputController:949` đang mượn tạm clip `Kick`!):** Kẹp bóng giữa gót chân trước và má trong chân sau -> gẩy vọt qua đầu trong 1 cú nhún nhảy gọn. |
| F7 | `React_AnkleBroken` | MỚI | P0 | **Bị lừa gãy chân (`Ankle Breaker`):** Mất trọng tâm đổ ngang -> trượt chân trụ khuỵu 1 gối chống 1 tay xuống cỏ -> ngẩng đầu nhìn theo đầy bất lực rồi bật dậy. |
| F8 | `React_Stunned` | LÀM LẠI | P0 | **Choáng / Bị xoạc hoặc va chạm mạnh:** Giật ngửa thân trên ra sau theo hướng lực, bước lùi loạng choạng 2 nhịp, 2 tay vung mất cân bằng rồi lấy lại thế đứng. |

---

### Nhóm G — Phòng Ngự & Tranh Chấp (Defending — 6 clip)

| # | Tên clip đề xuất | Trạng thái | Ưu tiên | Ngữ cảnh & bản chất chuyển động |
| :-: | :--- | :-: | :-: | :--- |
| G1 | `SlideTackle_Right` | LÀM LẠI | P0 | **Xoạc bóng trượt dài (chân phải duỗi):** Chân phải duỗi thẳng hết cỡ mũi chân móc ngang sát cỏ, chân trái gập sát dưới đùi làm điểm trượt, tay trái chống mặt cỏ giữ thân nghiêng `45°`, cuối clip chống tay bật dậy mượt. |
| G2 | `SlideTackle_Left` | MỚI | P1 | **Xoạc bóng trượt dài (chân trái duỗi):** Đối xứng cho tình huống trượt bên trái. |
| G3 | `Steal_StandingPoke` | MỚI | P0 | **Cướp bóng đứng (`Standing Steal`):** Không cần nằm sân — lao 1 bước dài thấp người, thọc thẳng mũi chân cướp bóng + tay vươn giữ thăng bằng. |
| G4 | `Defend_ShoulderCheck` | MỚI | P1 | **Cài vai tranh chấp:** Hạ vai trong, khép khuỷu tay sát sườn húc lực ngang vào đối thủ để chiếm không gian bóng. |
| G5 | `Intercept_LungeLeft` / `Right` | MỚI | P1 | **Rướn người cắt đường chuyền Trái / Phải (2 clip):** Bay/xoạc nửa người sang ngang chọc mũi chân cắt đường chuyền đi sượt qua. |
| G6 | `Block_ShotIntercept` | MỚI | P1 | **Nhảy quay lưng/chắn cú sút:** Bật chân giơ cao chân chắn hoặc khép tay xoay hông lao ra che góc sút. |

---

### Nhóm H — Thủ Môn (Goalkeeper — Nâng Cấp & Chuẩn Hóa 14 clip cốt lõi)

GoalBreak hiện đã có tới 26 clip GK trong `GoalkeeperDivePackData`, `GoalkeeperThrowPackData`, `GoalkeeperLocoCatchPackData` (dung lượng rất nặng ~740KB Luau). Khi làm lại theo chuẩn mới cần **nâng chất lượng silhouette & tốc độ bùng nổ** cho bộ cốt lõi:
- **Di chuyển trong vòng cấm (`6 clip`):** `GK_ReadyIdle` (gối sâu, 2 tay mở sẵn tầm ngực), `GK_ShuffleLeft`, `GK_ShuffleRight`, `GK_MoveBackward` + `GK_HoldBallIdle` / `GK_HoldBallMove`.
- **Bay người cứu thua (`6 clip` — nâng cấp mạnh):** `GK_GroundDiveLeft/Right` (duỗi sát mặt cỏ, tay dưới đỡ sau bóng, tay trên khóa bóng), `GK_AerialDiveLeft/Right` (bật đẩy cực bốc, cơ thể uốn thành đường bay dài như Gagamaru, vươn tới góc chữ A), `GK_DiveForward` (lao vồ smother dưới chân tiền đạo), `GK_AirborneFallLeft/Right` + `GK_DiveRecoveryLeft/Right` (chống tay lăn bật đứng dậy cực nhanh).
- **Bắt & Đẩy bóng (`4 clip`):** `GK_CatchStanding` (ôm khóa vào bụng), `GK_CatchHigh` (nhảy giơ 2 tay chữ W bắt bóng bổng + 1 gối nâng lên bảo vệ), `GK_CatchLow` (khuỵu 1 gối lùa bóng sệt lên ngực), `GK_ParryDeflect` (**MỚI** — đấm/gạt bóng bay vọt xà khi bóng quá căng không bắt dính được!).
- **Phát bóng (`4 clip`):** `GK_ThrowCharge`, `GK_ThrowHold`, `GK_ThrowRelease` (ném vòng tay dài từ vai như bowling/baseball sling — nâng cấp lực vặn thân), và `GK_PuntKick` (**MỚI** — thả bóng đá vô-lê phát bóng dài từ tay).

---

### Nhóm I — 8 Style Chữ Ký của GoalBreak, Awakening & Ăn Mừng (~18 clip — P2)

Map trực tiếp vào **8 Style thật** đang tồn tại trong `StyleDefinitions` của GoalBreak (VERIFIED từ Studio):

| Style (Role) | Kỹ năng hiện có | Animation chữ ký đề xuất (chuẩn Blue Lock feel) |
| :--- | :--- | :--- |
| **`VoltStriker`** (Outfield — Speed/Electric, cảm hứng Chigiri/Bachira) | `VoltDash`, `ArcPulse` | • `VoltDash`: Nén cực thấp kiểu xuất phát chạy 100m rồi lao ngang thân nghiêng `35°` chớp giật.<br>• `ArcPulse`: Xoay trục 1 chân đạp mạnh mặt cỏ tạo xung điện tỏa tròn (vung 2 tay bung mạnh từ ngực). |
| **`IronVanguard`** (Outfield — Power/King, cảm hứng Barou/Kunigami) | `BreakerCharge`, `QuakeStomp` | • `BreakerCharge`: Đổ vai hạ đầu kiểu húc xe tăng, bước chân nện nặng đẩy văng hậu vệ.<br>• `QuakeStomp`: Nhấc gối cao quá thắt lưng rồi giậm thẳng gót xuống đất kèm 2 nắm đấm kéo xuống. |
| **`BlazeStriker`** (Outfield — Sharp Cut/Flame, cảm hứng Rin/Barou) | `FlareCut`, `EmberRing` | • `FlareCut`: Chặt bóng ngang tốc độ cực cao + thân nghiêng thấp vệt lửa cắt xéo.<br>• `EmberRing`: Xoay tròn 360° quét chân thấp tạo vòng lửa hất văng bóng khỏi chân đối phương. |
| **`PhantomWing`** (Outfield — Trickster/Illusion, cảm hứng Bachira/Sae/Nagi) | `MirageStep`, `VoidWave` | • `MirageStep`: Bước trượt giả thân nghiêng mượt không trọng lượng rồi lướt biến sang hướng ngược lại.<br>• `VoidWave`: Vẩy má ngoài chân tạo đường cung liềm không khí cực gọn, lạnh lùng. |
| **`Vessel`** (Outfield — Power Striker, đã có 3 clip) | `CleavingRush`, `Awakening`, `FurnaceStrike` | Nâng cấp 3 clip sẵn có lên chuẩn 60-FPS Kinetic Chain & Hitstop để đồng bộ mặt bằng chất lượng mới. |
| **`AegisKeeper`** (GK) | `AegisBurst`, `VaultStep` | • `AegisBurst`: Đập chéo 2 cẳng tay trước ngực rồi bung ngang đẩy sóng phòng ngự.<br>• `VaultStep`: Bước bật ngang bùng nổ không trượt trên vạch vôi. |
| **`TitanWall`** (GK) | `BastionPush`, `IronFootwork` | • `BastionPush`: Đứng tấn vững đẩy 2 lòng bàn tay ra trước tạo bức tường xung kích.<br>• `IronFootwork`: Chuỗi bước lết tốc độ cực cao giữ trọng tâm siêu thấp. |
| **`PrismWarden`** (GK) | `PrismFlash`, `LightShift` | • `PrismFlash`: Bật tay vươn cao chói sáng cướp/phá bóng trong vòng 5m50.<br>• `LightShift`: Nhún biến bước chớp sáng dịch chuyển ngang tức thì. |
| **Chung (`Flow / Match`)** | `Awakening_Transform`, `Goal_Celebration` (2–3 kiểu) | • `Awakening_FlowPose`: Hạ thấp người, siết nắm tay kéo sát hông, ngẩng đầu bùng hào quang Ego.<br>• `Goal_KneeSlide` / `Goal_EgoPoint` / `Goal_Roar`: Ăn mừng trượt gối, chỉ tay kiêu ngạo kiểu Blue Lock. |

---

## 4. Phân Tích Chi Tiết Từng Frame (60 FPS) cho 12 Động Tác Trọng Tâm

> Quy ước tọa độ khớp R15 dùng chung cho toàn bộ bảng bên dưới (khớp Roblox & [pose-recipes.md](file:///d:/GoalBreak/.agents/skills/animation-and-vfx-sync/references/roblox-animation/pose-recipes.md)):
> - **Thời gian chuẩn:** `60 FPS` (`1 frame = 16.67ms`).
> - **Trục thân:** `Pitch` (`+` cúi trước / `-` ngửa sau), `Yaw` (`+` xoay phải / `-` xoay trái), `Roll` (`+` nghiêng phải / `-` nghiêng trái).
> - **Chân/Tay:** Ghi rõ hành động sinh học (`gập gối`, `duỗi hết`, `khóa cổ chân`, `mở hông`) kèm góc tham chiếu để khi bước vào code/Blender không bị sai hướng dấu.

---

### 4.1. `Run_OffBall_Sprint` (Chạy nước rút — `0.48s` / `29f` loop) vs `Dribble_Sprint` (Chạy dẫn bóng — `0.50s` / `30f` loop)

| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Chân Trái & Chân Phải | Hai Cánh Tay | Điểm khác giữa **Không Bóng** vs **Dẫn Bóng** |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00`** (`0.00s`) | Đẩy bùng nổ (Right Push-off) | Trọng tâm thấp `Y=-0.22`, hông xoay nhẹ phải `+10°`. | Ngực đổ trước **`24°`**, xoắn ngược vai `-12°`, đầu ngẩng bù nhìn thẳng. | **Phải (sau):** duỗi thẳng `170°` từ hông–gối–mũi giày (Triple Extension).<br>**Trái (trước):** gối nâng cao `65°`, cẳng chân gập gọn chuẩn bị đạp xuống. | **Phải (trước):** đánh lên ngang cằm (khuỷu `85°`, tách khỏi ngực, KHÔNG bó T-Rex).<br>**Trái (sau):** vung thẳng ra sau hông (khuỷu mở `125°`). | **Dẫn bóng:** Ngực đổ `18°` nhưng **đầu hơi cúi `12°` nhìn xuống bóng**; tay mở rộng sang 2 bên hơn `+12°` để giữ thăng bằng & che hậu vệ. |
| **`f05`** (`0.08s`) | Bay giữa không (`Flight Apex`) | Trọng tâm nhấc cao nhất `Y=+0.08`, hông gần về `0°`. | Ngực giữ `22°`, vai chuẩn bị đổi pha. | Cả 2 chân rời mặt đất: chân trái bắt đầu vươn cẳng xuống mặt sân, chân phải gập gót cao lên mông (`heel recovery`). | Hai tay quét nhanh ngang hông theo chiều ngược lại. | **Dẫn bóng:** Độ cao `Flight` thấp hơn `50%` (`Y=+0.01`) để luôn sẵn sàng đổi hướng tức thì. |
| **`f08`** (`0.13s`) | Chạm đất & Đỡ lực (`Left Contact`) | Trọng tâm tụt nhẹ `Y=-0.18` hấp thụ chấn động. | Ngực ổn định, vai xoay đối trọng `+8°`. | **Trái:** đáp bằng mũi/ức bàn chân ngay dưới trọng tâm, gối khuỵu `25°`.<br>**Phải:** đùi kéo nhanh về trước, gót sát mông. | Tay trái đánh lên trước, tay phải vung ra sau. | **Dẫn bóng (Touch Beat):** Ngay nhịp này hoặc `f10`, **mu bàn chân phải khẽ vẩy đẩy bóng về trước** (`DribbleTouch` marker). |
| **`f14`** (`0.23s`) | Đẩy bùng nổ (Left Push-off) | Đối xứng hoàn hảo của `f00` (hông `-10°`). | Vai xoắn `+12°`, mắt khóa mục tiêu. | **Trái (sau):** duỗi thẳng đẩy lực.<br>**Phải (trước):** nâng gối cao `65°`. | **Trái (trước)** đánh ngang cằm, **Phải (sau)** mở rộng. | Nhịp đối xứng giữ vòng lặp `frame[0] == frame[N]` sai số `< 2e-3`. |
| **`f22–f28`** | Bay & Chạm chân phải -> về `f00` | Mượt liên tục, không giật ở biên loop. | Ổn định đầu không rung lắc dọc quá mạnh. | Chân phải tiếp đất rồi đẩy sang `f00`. | Đánh tay biên độ lớn, rõ silhouette ở mọi góc camera. | **Dẫn bóng:** Mỗi chu kỳ có 1 chạm bóng rõ (`Foot-to-Ball` sync) nên nhìn bóng như được cầu thủ thực sự đẩy đi chứ không tự trôi! |

---

### 4.2. `ShotStationary_PowerKick` (Sút Đứng Có Đà — `0.75s` / `45f`, có đà thật dù không cần giữ Charge, hoặc nối mượt từ `Charge`)

| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Chân Trụ (Trái) & Chân Sút (Phải) | Hai Cánh Tay | Cảm giác lực & Marker |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00–f08`** (`0.00–0.13s`) | **Chậm — Bước lấy đà chéo `35°`** | Hạ trọng tâm `Y=-0.25`, dời nhẹ sang trái `-0.25 st`. | Ngực cúi `10°`, bắt đầu vặn vai sang phải `-20°`, mắt nhìn chết vào bóng. | **Trái:** nhấc bước dài chéo sang bên trái bóng.<br>**Phải:** làm điểm đẩy bước đà. | Tay trái bắt đầu mở ngang, tay phải thu gần hông. | Tạo **đà thật** thay vì đứng 1 chỗ vẩy chân. |
| **`f09–f17`** (`0.15–0.28s`) | **Nén tối đa (`Plant & Peak Coil`)** | Hông xoắn mở sang phải **`-34°`**, hạ sâu `Y=-0.38`. | `UpperTorso` xoắn thêm `-18°` (tổng X-Factor cực căng), đầu bù nhìn thẳng bóng. | **Trái (Trụ):** **cắm chặt phẳng xuống đất** cách bóng `15–20cm`, gối khuỵu `24°`, cổ chân khóa phẳng.<br>**Phải (Sút):** đùi kéo cao ra sau `+36°`, **gối gập sát `105°`** (gót gần mông — như kéo cung!). | **Tay trái:** giang rộng chéo trước–trái (`X=-42°, Z=+44°`).<br>**Tay phải:** mở nhẹ ra sau giữ thăng bằng. | **`PlantFoot` @ `f12`**.<br>Giữ chậm 2–3 frame ở `f15–f17` để người xem thấy rõ tư thế nén lò xo! |
| **`f18–f20`** (`0.30–0.33s`) | **Hông dẫn roi (`Hip Whip`)** | **Hông nổ xoay sang trái trước tiên** (`-34° -> +12°` trong 3f!). | Ngực nghiêng nhẹ trái `-14°` đối trọng (không ngửa đổ!). | **Trái:** giữ cứng làm bản lề xoay.<br>**Phải:** đùi phóng vọt ra trước nhưng **cẳng chân vẫn còn gập trễ phía sau (`knee lag`)**! | Tay trái bắt đầu kéo thu xuống mạnh để tăng mô-men xoắn. | Đây là bí mật của cú sút **có lực roi** (whip effect), khác hẳn việc xoay 1 cục chân thẳng đuột! |
| **`f21–f23`** (`0.35–0.38s`) | **BÙNG NỔ CHẠM BÓNG (`IMPACT`)** | Hông `+24°`, nhấc nhẹ `Y=-0.15` do lực bung. | Ngực xoắn **`+30°`**, hơi nghiêng trái `-18°` (vừa đủ mở không gian chân sút), đầu vẫn nhìn điểm chạm bóng. | **Trái:** duỗi thẳng bật lên mũi giày.<br>**Phải:** **gối bung nổ từ `90° -> 8°` chỉ trong 3 frame!** Cổ chân **khóa cứng duỗi thẳng mũi giày xuống (`plantarflexion`)**, đập mu bàn chân chính tâm bóng (`UpperLeg.X ≈ -115°`). | **Tay trái:** kéo gập mạnh xuống sườn trái.<br>**Tay phải:** quét mạnh ra sau (`X=+42°, Z=-30°`) đối trọng. | **`KickContact` @ `f22`**.<br>Client kích **Hitstop `50ms` (`speed=0.12`) + VFX shockwave + Camera punch**! |
| **`f24–f31`** (`0.40–0.52s`) | **Vượt biên & Nhảy theo đà (`Overshoot + Scissor Hop`)** | Cả người **bật nhẹ rời mặt đất `Y=+0.18`** lao về trước, hông vượt biên **`+34°`** (`+10°` overshoot). | Ngực xoay tiếp **`+42°`**, mắt ngước theo quỹ đạo bóng bay vào lưới! | **Phải:** tiếp tục **vung cao vượt `-130°` chéo qua trục thân** (silhouette sắc lẹm trên rig R15!).<br>**Trái:** rời mặt sân gấp nhẹ ra sau. | Hai tay mở thả lỏng theo đà xoay hông. | **`KickFollowThrough` @ `f27`**.<br>Cảm giác lực sút mạnh đến mức kéo bổng cả cơ thể lên không! |
| **`f32–f45`** (`0.53–0.75s`) | **Tiếp đất bằng chân sút & Hồi dáng** | Hạ trọng tâm `Y=-0.30` rồi êm dần về `-0.18`. | Thân thẳng dần về tư thế sẵn sàng. | **Phải:** hạ xuống **tiếp đất trước** ở phía trước (bước xả đà tự nhiên), chân trái bước nối theo sau. | Hai tay thu mềm về thế `Idle_Ready`. | **`RecoveryEnd` @ `f43`** — không khựng, sẵn sàng nối thẳng sang `Run`! |

---

### 4.3. `ShotRunning_StrideDrive` (Sút Khi Đang Chạy Nước Rút — `0.55s` / `33f`)

> **Khác biệt cốt tử so với Sút Đứng (`4.2`):** Không dừng lại gồng, không ngửa lưng! Thời gian tới bóng ngắn hơn gần một nửa (`f10` đã chạm bóng = `0.17s`), tận dụng hoàn toàn quán tính đang chạy lao về trước để đè bóng đi căng như tên bắn.

| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Chân Trụ & Chân Sút | Hai Cánh Tay | Cảm giác lực & Marker |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00–f05`** (`0.00–0.08s`) | **Nối trực tiếp từ nhịp `Run`** | Giữ tốc độ tiến, hạ trọng tâm `Y=-0.30`, hông chỉ mở gọn `-22°`. | Ngực **đổ trước mạnh `26°`** (không ngả sau — đè bóng sát mặt sân!), mắt khóa bóng. | **Trái:** phóng bước cuối dài cắm chéo phanh tốc độ cạnh bóng.<br>**Phải:** thu gót nhanh sát mông (compact backswing `28°` chứ không kéo dài như sút đứng). | Tay trái giang nhanh sang ngang thấp, tay phải kéo sát sau hông. | Vào động tác **ngay lập tức**, cảm giác input responsive 100% khi đang phản công tốc độ cao! |
| **`f06–f10`** (`0.10–0.17s`) | **Cắm phanh -> BÙNG NỔ CHẠM BÓNG** | Hông nổ từ `-22° -> +20°`, trục thân lao xiên về trước. | Ngực đè thấp `20°`, xoắn `+26°`, nghiêng trái `-12°`. | **Trái:** gối khuỵu sâu `30°` chịu toàn bộ lực phanh.<br>**Phải:** bung gối cực nhanh trong `3f` quất mu bàn chân đè ngang tâm bóng (`UpperLeg.X ≈ -105°`, bóng bay thấp căng!). | Tay trái giật gọn về sườn, tay phải vung thấp ra sau. | **`KickContact` @ `f10` (`0.17s`)**.<br>Hitstop ngắn sắc `40ms`. |
| **`f11–f18`** (`0.18–0.30s`) | **Lao vọt theo bóng (`Forward Drive`)** | Nhấc nhẹ trọng tâm theo chiều chạy tiến (`Z` forward). | Ngực vẫn nghiêng tiến `18°`, xoắn vượt `+32°`. | **Phải:** vung qua trước mặt `-122°` rồi lập tức **hạ xuống bước sải dài đầu tiên** của nhịp chạy tiếp theo! | Hai tay xoay chuyển trực tiếp vào chu kỳ đánh tay chạy. | Không bị "dừng hình" sau khi sút — cầu thủ chạy lướt qua điểm sút cực mượt! |
| **`f19–f33`** (`0.32–0.55s`) | **2 bước hãm đà / nối chạy** | Chuyển tiếp mượt sang `Run` hoặc `Idle`. | Đầu dõi theo bóng. | Phải tiếp đất -> Trái bước nối. | Mềm mại về thế chạy. | Có thể **cancel sang `Run`/`Dribble`** từ `f22` trở đi! |

---

### 4.4. `ShotVolley_DirectRight` (Sút 1 Chạm / Volley Giữa Không Trung — Chuẩn Isagi Direct Shot — `0.58s` / `35f`)

| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Chân Trụ & Chân Sút | Hai Cánh Tay | Cảm giác lực & Marker |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00–f06`** (`0.00–0.10s`) | **Khóa mục tiêu & Mở hông chớp nhoáng** | Trọng tâm hạ nhanh `Y=-0.28`, hông **xoay mở ngang `-40°`** đón bóng rơi ngang tầm đầu gối–hông. | Thân trên **nghiêng ngang sang trái `-24°`** để giải phóng trục xoay cho chân phải vung ngang! Mắt khóa chết bóng trên không. | **Trái (Trụ):** cắm vững xoay mũi chân chéo ngoài.<br>**Phải:** nhấc ngang hông (abduction), gối gập gọn sẵn sàng chém ngang. | Tay trái mở thấp xuống gần mặt cỏ giữ cân bằng, tay phải gập trước ngực. | **0 wind-up dài** đúng chất Direct Shot Blue Lock: đọc vị trí xong là vung ngay! |
| **`f07–f11`** (`0.12–0.18s`) | **CHÉM NGANG TRÊN KHÔNG (`SIDE VOLLEY SNAP`)** | Hông quật ngang cực gắt `-40° -> +30°`, trục thân gần như **nghiêng `35°` chéo không trung**. | Ngực xoắn gắt `+34°`, đầu khóa giữ thẳng mặt hướng khung thành. | **Phải:** vung **ngang từ ngoài vào trong** (không phải thẳng đứng từ dưới lên!) ở độ cao ngang hông, cổ chân khóa phẳng mu bàn chân quất ngang bóng như lưỡi dao!<br>**Trái:** xoay trên mũi giày bật nhẹ khỏi cỏ. | Tay trái kéo giật lên cao, tay phải quét mạnh ngang sau lưng. | **`KickContact` @ `f10`**.<br>Silhouette hình chữ X chéo cực đẹp — nhìn từ mọi góc camera đều nhận ra ngay là **Direct Volley**! |
| **`f12–f20`** (`0.20–0.33s`) | **Xoay trọn vòng đà (`Pivot Follow-Through`)** | Bật xoay thân `110°` trên không, trọng tâm `Y=+0.12`. | Ngực hoàn tất vòng xoắn `+44°`. | Chân phải vung hết cung ngang sang tận bên trái thân. | Hai tay bung mở hình chữ V chéo. | Khoảnh khắc "hero frame" đậm chất anime Blue Lock! |
| **`f21–f35`** (`0.35–0.58s`) | **Tiếp đất xoay hãm** | Rơi xuống chân phải/trái gối khuỵu sâu rồi đứng thẳng. | Về hướng khung thành. | Tiếp đất vững 2 bước nhỏ. | Thu gọn tự nhiên. | Sẵn sàng nối ngay sang chạy ăn mừng hoặc tranh bóng bật ra. |

---

### 4.5. `ShotCurve_InsideBend` (Sút Cứa Lòng Má Trong — Chuẩn Rin Curve Shot — `0.68s` / `41f`)

| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Chân Trụ & Chân Sút | Hai Cánh Tay | Điểm khác với Power Shot |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00–f14`** | **Đà chéo sâu `45°` & Mở lòng chân** | Dời thân hẳn sang trái bóng (`-0.38 st`), hông mở `-32°`. | Ngực **ngả nghiêng sang trái `-22°`** sớm hơn và rõ hơn sút thẳng. | Chân trụ cắm xa bóng hơn 1 chút; chân phải mở khớp hông xoay mũi giày ra ngoài (lộ má trong). | Tay trái giang rộng ngang vai như cánh chim giữ góc nghiêng. | Nhìn góc tiếp cận đã đoán được ngay cầu thủ sắp **cứa lòng**! |
| **`f15–f20`** | **QUẤN XOÁY MÁ TRONG (`CURL WHIP`)** | Hông xoay vòng cung tròn mượt (không húc thẳng về trước). | Ngực giữ độ nghiêng `-26°` khi chân quét qua bóng. | **Chân phải quét theo đường cong chéo từ phải-dưới lên trái-trên**, má trong ôm trượt quanh hông bóng để tạo spin xoáy mạnh! | Tay trái kéo gập trước bụng, tay phải vắt chéo cân bằng. | **`KickContact` @ `f18`** — đồng bộ đường cong `TrajectoryView`! |
| **`f21–f41`** | **Vung cao chéo vai trái & Dừng dáng** | Chân trụ nhón xoay theo trục dọc (không cần nhảy cao bằng Power Shot). | Ngực xoắn trọn `+46°`, mắt nhìn đường cong bóng lượn vào góc xa. | Chân phải vung rất cao và **vắt chéo hẳn sang phía trái thân** (đặc trưng kinh điển của cú cứa lòng kiểu Rin/Henry). | Tay mở cân bằng chậm rãi. | Tư thế kết thúc cực thanh thoát, sắc sảo, đối lập với vẻ bạo lực của Power Shot. |

---

### 4.6. `ReceiveGround_FromLeft` & `ReceiveGround_FromRight` (Nhận Chuyền Sệt Từ Trái / Phải — `0.42s` / `25f`)

*(Phân tích bản `FromLeft` — bóng bay sệt từ bên trái tới; bản `FromRight` mirror chuẩn 15 khớp.)*

| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Chân Trụ & Chân Đón Bóng | Hai Cánh Tay | Cảm giác hãm lực & Marker |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00–f06`** (`0.00–0.10s`) | **Quay đón & Mở mặt chân** | Hạ trọng tâm `Y=-0.26`, hông xoay mở `-28°` hướng về phía đường chuyền từ bên trái. | **Đầu quay nhanh `-38°` sang trái khóa bóng**, vai trái hạ nhẹ. | **Phải (Trụ):** cắm vững, gối khuỵu `22°`.<br>**Trái (Đón):** nâng nhẹ khỏi cỏ `15cm`, xoay mở hông/cổ chân lộ **má trong hướng về bóng**. | Tay phải giang nhẹ che không gian sau lưng, tay trái mở ngang giữ thăng bằng. | Nhìn thấy rõ cầu thủ **chủ động đón đường chuyền** thay vì đứng đơ cho bóng tự dính vào chân! |
| **`f07–f13`** (`0.12–0.22s`) | **CHẠM & RÚT HÃM LỰC (`CUSHION GIVE`)** | Trọng tâm **dịch mượt sang phải `+0.22 st`** và hạ sâu thêm `-0.08` ngay khi bóng chạm chân! | Ngực xoay mượt theo chiều di chuyển bóng (`-18° -> +12°`), đầu theo bóng từ trái sang trước mặt. | **Trái (Đón):** ngay tại `f08` chạm bóng -> **lập tức rút lùi mềm về sát chân trụ trong `5f`** (triệt tiêu lực theo $F\Delta t = m\Delta v$), rồi khẽ đẩy bước 1 ra phía trước mặt! | Hai tay hạ mềm theo nhịp nhún hông. | **`BallReceive` @ `f08`**.<br>Động tác "rút chân ăn lực" là linh hồn khiến bước 1 trông siêu mượt như cầu thủ chuyên nghiệp! |
| **`f14–f25`** (`0.23–0.42s`) | **Đặt chân & Bật vào thế Dẫn bóng** | Đẩy trọng tâm hướng thẳng về trước (`0°`). | Đầu ngẩng lên quan sát sân phía trước! | Chân trái hạ xuống, chân phải chuẩn bị bước sải đầu tiên. | Vào thẳng tư thế `Dribble_Jog` / `Dribble_Sprint`. | Cancel mượt vào `Pass`/`Shot`/`Dribble` ngay từ `f14` (`0.23s`) để không bị delay input! |

---

### 4.7. `ReachTouch_BallLeft` & `ReachTouch_BallRight` (Bóng Lệch Trái / Phải — `0.38s` / `23f`)

*(Kích hoạt tự động khi đang chạy hoặc tranh chấp mà bóng lệch `> 0.9 studs` sang bên trái hoặc phải trục thân — ví dụ đường chuyền hơi lệch, bóng bật ra cạnh sườn, hoặc đuổi theo bóng sát biên!)*

| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Chân Trụ & Chân Rướn | Hai Cánh Tay | Cảm giác thật |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00–f06`** (`0.00–0.10s`) | **Đổ trọng tâm rướn nhanh** | Hạ rất thấp `Y=-0.42`, dịch hông mạnh sang trái `-0.35 st`. | Thân trên **nghiêng sâu sang trái `-24°`**, đầu nghiêng theo nhìn bóng lệch. | **Phải (Trụ):** gối gập sâu `40°` chống nghiêng.<br>**Trái (Rướn):** **duỗi dài tối đa sang ngang-trái**, mũi giày/má ngoài vươn hết biên độ với tới bóng. | **Tay phải:** vung cao ngược lên bên phải (`Z=+65°`) làm đối trọng để khỏi ngã!<br>**Tay trái:** hạ thấp sát hông. | Giải quyết triệt để lỗi "bóng ở lệch bên cạnh mà nhân vật vẫn chạy thẳng chân không chạm bóng"! |
| **`f07–f12`** (`0.12–0.20s`) | **CHẠM KÉO BÓNG VỀ TRỤC (`REACH HOOK`)** | Hông siết kéo ngược vào giữa. | Ngực bật kéo dựng lại. | **Trái:** cổ chân móc vào trong **kéo/gạt bóng trở về ngay trước trục thân** (`ReachTouch` @ `f08`). | Tay phải quét xuống hỗ trợ kéo thân đứng dậy. | Tạo cảm giác kiểm soát bóng cực dính tay–chân như Bachira/Sae! |
| **`f13–f23`** (`0.22–0.38s`) | **Thu chân & Ổn định nhịp** | Trọng tâm nâng về `-0.20`. | Đầu thẳng hướng di chuyển. | Chân trái thu về đặt bước tiếp theo, đẩy lại vào `Dribble_Sprint`. | Về nhịp chạy. | Thời lượng ngắn (`0.38s`), mượt, không làm mất tốc độ chạy. |

---

### 4.8. `JumpTrap_Chest` & `JumpTrap_AirFoot` (Nhảy Lên Đỡ Bóng — Đỡ Ngực & Đỡ Chân Kiểu Nagi — `0.62s` / `37f`)

#### A. `JumpTrap_Chest` (Nhảy Đỡ Ngực)
| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Hai Chân | Hai Cánh Tay | Cảm giác hãm bóng |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00–f08`** | **Bật nhảy đón bóng cao** | Nhún sâu `Y=-0.38` (`f03`) rồi bật vút lên `Y=+0.65` (`f08`). | **Ưỡn ngực mở lên trời (`Pitch=-22°`)**, cằm hơi nâng nhìn bóng rơi xuống ngực. | Duỗi bật rồi hơi gập nhẹ 2 gối trên không giữ cân bằng. | **Mở rộng 2 cánh tay ra 2 bên chữ T rộng** để mở rộng diện tích ngực & cân bằng trên không. | Silhouette mở to đầy uy lực trên không! |
| **`f09–f17`** | **CHẠM NGỰC & HÕM NGỰC HÃM LỰC** | Đạt đỉnh nhảy rồi bắt đầu rơi đồng tốc theo bóng (`Y=+0.65 -> +0.25`). | Tại `f11` (`ChestTrapContact`): **ngực lập tức hõm gập nhẹ vào trong (`-22° -> +6°`) + 2 vai co nhẹ về trước** -> triệt tiêu độ nảy của bóng! | Hai chân hơi đưa về trước chuẩn bị tiếp đất. | Hai tay khép nhẹ từ chữ T về chữ V trước. | Bóng chạm ngực rồi **rơi thẳng đứng êm ru xuống mũi giày** thay vì văng đi 5 mét! |
| **`f18–f37`** | **Tiếp đất mềm & Đón bóng chân** | Tiếp đất nhún sâu `Y=-0.36` (`f25`) rồi đẩy đứng lên. | Cúi nhẹ nhìn bóng vừa rơi xuống trước chân. | Đáp 2 chân so le (1 chân sẵn sàng đệm bóng bước 2). | Hạ mềm vào thế dẫn bóng. | Nối trực tiếp vào `ShotVolley_Direct` hoặc `Dribble` cực kỳ điện ảnh! |

#### B. `JumpTrap_AirFoot` (Nhảy Đỡ Chân Trên Không — Nagi Black Hole Trap)
| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Chân Trụ & Chân Đón | Hai Cánh Tay | Cảm giác Blue Lock |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00–f10`** | **Bật nhảy 1 chân & Vươn cao chân đón** | Bật lên `Y=+0.55`, hông xoay mở `-25°`. | Ngực ngả nhẹ `-14°` đối trọng để nhấc chân cao hơn tầm thắt lưng, mặt điềm tĩnh nhìn thẳng vào bóng. | **Trái:** gập gọn dưới thân.<br>**Phải:** vươn cao lên trước (`UpperLeg.X = -105°`), gối hơi gập mềm, **mu bàn chân duỗi mở phẳng đón bóng rơi**. | 2 tay dang lỏng tự nhiên (phong thái "lười biếng thiên tài" kiểu Nagi). | Silhouette cực kỳ khác biệt so với cú sút volley: gối mềm, cổ chân thả lỏng thay vì gồng cứng! |
| **`f11–f20`** | **HÃM CHẾT BÓNG GIỮA KHÔNG TRUNG** | Thân hạ cùng nhịp bóng. | Đầu giữ tĩnh khóa mắt vào bóng dính trên mu bàn chân. | Tại `f12` (`AirTrapContact`): **chân phải hạ đồng tốc theo bóng từ `-105° -> -35°` trong `8f`**, giữ bóng nằm yên ngay sát mũi giày suốt quá trình rơi! | Tay hạ chậm cân bằng. | Khi kết hợp với BallView damping, cảm giác "Black Hole Trap" nhìn sướng mắt tột đỉnh! |
| **`f21–f37`** | **Tiếp đất 1 chân -> Xoay đặt bóng** | Chân trái đáp trước (`f24`), chân phải hạ mềm đặt bóng ngay trước mũi giày. | Xoay người hướng khung thành sẵn sàng dứt điểm! | Gối trái khuỵu sâu êm ái, chân phải hạ nhẹ nhàng không đập mạnh. | Về tư thế `Idle_WithBall` / `Shot`. | Chuyển sang `ShotVolley` hoặc `Dribble` không 1 nhịp thừa. |

---

### 4.9. `PassGround_Right` / `PassGround_Left` (Chuyền Má Trong Theo Hướng — `0.45s` / `27f`)

| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Chân Trụ & Chân Chuyền | Hai Cánh Tay | Khác biệt rõ so với Sút |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00–f08`** | **Định hướng mục tiêu & Mở lòng chân** | Hạ nhẹ `Y=-0.20`, hông chỉ xoay nhẹ `-18°`. | **Đầu quay rõ hướng đồng đội**, thân trên giữ khá thẳng (`Pitch=+8°`), vai mở cân bằng. | **Trái (Trụ):** cắm thẳng mũi giày **chĩa đúng hướng chuyền**.<br>**Phải:** kéo nhẹ ra sau `+18°`, **xoay hông ngoài `55°`** lộ toàn bộ lòng trong bàn chân, cổ chân khóa vuông góc (`dorsiflexion`). | Hai tay mở vừa phải tầm hông (không vung dữ dội như sút). | Nhìn 1 phát biết ngay là **chuyền kỹ thuật chính xác**, không nhầm với cú sút! |
| **`f09–f13`** | **ĐẨY BÓNG PHẲNG (`PUSH PASS`)** | Hông đẩy gọn `-18° -> +8°`. | Ngực ổn định gần như không ngả/xoắn quá mạnh. | **Phải:** vung như con lắc gọn, **quét phẳng má trong xuyên tâm bóng** (`UpperLeg.X ≈ -42°`), giữ mũi chân mở suốt pha chạm. | Tay giữ cân bằng êm. | **`PassContact` @ `f11`** (`0.18s`) — gọn, nhanh, nhịp nhàng cho bật tường 1–2! |
| **`f14–f27`** | **Theo đà ngắn & Mở bước chạy chỗ** | Hông hướng về trước. | Mắt nhìn theo đường chuyền rồi quét tìm khoảng trống. | Chân phải đưa theo đà vừa tới `-60°` rồi đặt bước chạy tiếp luôn. | Về ngay thế `Walk`/`Run`. | Nhanh hơn sút ~40%, giúp lối đá phối hợp đồng đội mượt cực kỳ! |

---

### 4.10. `Header_JumpPower` (Nhảy Bật Cao Đánh Đầu — `0.72s` / `43f`)

| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Hai Chân | Hai Cánh Tay | Cảm giác lực & Marker |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00–f07`** | **Nhún nén bật nhảy** | Hạ sâu `Y=-0.42` (`f04`) rồi đạp nổ bay lên `Y=+0.85`. | Hơi cúi khi nhún, mắt ngước lên đo điểm rơi bóng. | Hai gối khuỵu sâu rồi duỗi bung hết cỡ. | Vung mạnh từ sau lên cao kéo lực nhảy. | Lực bật cao rõ rệt. |
| **`f08–f16`** | **UỐN CUNG TRÊN KHÔNG (`BOW ARCH`)** | Treo ở đỉnh `Y=+0.95`, hông hơi đẩy ra trước. | **`UpperTorso` ngả mạnh ra sau `-28°`**, cổ ngửa thêm `-15°` — toàn thân tạo **hình cánh cung C ngược cực đẹp**! | Hai chân **gập cẳng ra sau** (hoàn thiện đường cong cánh cung). | Hai tay giơ mở rộng phía trước–trên sẵn sàng kéo giật lấy đòn bẩy. | Nhìn từ ngang hoặc chéo là thấy ngay "quả bom đánh đầu" sắp giáng xuống! |
| **`f17–f21`** | **GẬP THÂN GIÁNG TRÁN (`POWER SNAP`)** | Hông co gập lại giữa không trung. | **Ngực + cổ gập nổ từ `-28° -> +26°` chỉ trong `4f`!** Trán đập thẳng xuống bóng hướng về góc khung thành. | Hai chân đá nhẹ về trước đối trọng pha gập bụng. | **Hai tay quật mạnh xuống sau hông** (tạo phản lực tăng tốc độ đập trán!). | **`HeaderContact` @ `f20`**.<br>Hitstop `45ms` + VFX shockwave tại điểm trán! |
| **`f22–f43`** | **Rơi xuống & Tiếp đất vững** | Rơi xuống nhún gối `Y=-0.34` (`f34`) rồi đứng dậy. | Giữ mắt dõi theo bóng bay vào gôn. | Đáp 2 chân mở rộng vững vàng. | Mở ngang chống trượt rồi thu về. | Không bị cứng ở trạng thái rơi. |

---

### 4.11. `Dribble_CutLeft` / `Dribble_CutRight` (`0.52s` / `31f`) & `Flick_Rainbow` (`0.56s` / `34f`)

#### A. `Dribble_CutRight` (Nhử Trái – Cắt Bùng Nổ Sang Phải; `CutLeft` đối xứng)
| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Hai Chân | Hai Cánh Tay | Điểm khắc phục `qa_Dribble` cũ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00–f09`** (`0.00–0.15s`) | **Nhử vai sâu sang Trái (`Shoulder Drop`)** | Hạ trọng tâm **cực thấp `Y=-0.46`**, dịch hông sang trái `-0.38 st`. | **Vai trái đổ sụp thấp (Roll `-22°`), đầu + ngực hướng hẳn sang trái** để lừa hậu vệ! | **Trái:** bước rộng ra ngoài bên trái, gối khuỵu sâu làm lò xo nén.<br>**Phải:** thu gần bóng, sẵn sàng chạm đẩy. | Tay trái hạ thấp tự nhiên gần đùi, tay phải mở ngang hông (KHÔNG giơ thẳng trước mặt như bản cũ!). | Hậu vệ nhìn thấy toàn thân đổ sang trái cực thật — giữ chậm nhẹ `2f` (`f08–f09`) rồi bùng nổ! |
| **`f10–f16`** (`0.17–0.27s`) | **ĐẠP ĐẤT & ĐẨY BÓNG CẮT SANG PHẢI (`EXPLOSIVE CUT`)** | Chân trái đạp nổ đẩy hông bắn vọt từ `-0.38 -> +0.42 st` chỉ trong `6f`! | Thân trên đổi nghiêng gắt từ `-22° -> +24°`, xoắn hông về hướng cắt phải. | **Phải:** dùng **má ngoài bàn chân đẩy sắc quả bóng xéo sang phải** (`DribbleTouch` @ `f12`) rồi đặt bước bứt tốc! | Tay trái vung mạnh chéo trước ngực kéo lực bứt tốc, tay phải mở sau. | Tương phản **nhử sâu chậm -> cắt ngang cực gắt** tạo đúng cảm giác phá trụ `Ankle Breaker`! |
| **`f17–f31`** (`0.28–0.52s`) | **Bứt tốc thoát người** | Chuyển thẳng sang độ nghiêng `Dribble_Sprint`. | Đầu khóa hướng mới phía trước. | Hai chân vào guồng sprint bùng nổ. | Đánh tay sprint tự nhiên. | Hết hẳn cảm giác khựng hay đứng dây! |

#### B. `Flick_Rainbow` (Gắp Bóng Cầu Vồng — thay thế clip `Kick` đang bị mượn tạm!)
| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Hai Chân | Hai Cánh Tay | Cảm giác thật |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00–f08`** | **Kẹp bóng sau chân trụ** | Hạ thấp `Y=-0.34`, thân hơi chồm trước `18°`. | Đầu nhìn xuống giữa 2 chân. | **Phải (sau):** đặt ngang sau bóng.<br>**Trái (trước):** giữ gót ngay trước bóng để kẹp giữa 2 chân. | Hai tay mở ngang thấp giữ thăng bằng. | Đọc ngay ra động tác chuẩn bị gắp cầu vồng! |
| **`f09–f17`** | **KÉO LĂN LÊN BẮP CHÂN -> GẨY GÓT QUA ĐẦU** | Nhảy nhún bật lên `Y=+0.32` (`f14`). | Ngực chúi xuống `24°` khi gẩy chân sau cao lên! | **Phải:** kéo bóng lăn lên sau bắp chân trái.<br>**Trái:** **nhảy đá gót ngược mạnh lên cao ra sau** (`FlickContact` @ `f14`) hất bóng bay vọt qua đầu cầu thủ! | Hai tay giang mạnh chéo lên giữ trụ trên không. | Silhouette gẩy gót trên không cực kỳ đẳng cấp! |
| **`f18–f34`** | **Tiếp đất & Lao tới đón bóng rơi** | Đáp mềm rồi chồm ngay vào thế `Sprint`. | Đầu ngẩng nhìn bóng vừa qua đầu hậu vệ. | Đáp chân phải trước, chân trái bật lao tới. | Vào guồng chạy. | Nối trực tiếp sang `Header_DribbleTap` hoặc `ShotVolley_Direct` như combo Blue Lock: Rivals! |

---

### 4.12. `SlideTackle_Right` (Xoạc Bóng Chuẩn — `0.68s` / `41f`) & `GK_AerialDiveRight` (Bay Người Góc Chữ A — `0.78s` / `47f`)

#### A. `SlideTackle_Right` (Khắc phục hoàn toàn lỗi "ngồi cầu trượt" ở `qa_Slide.png`!)
| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Chân Trái (Gập) & Chân Phải (Xoạc) | Hai Cánh Tay | Khác biệt chí mạng so với bản cũ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00–f06`** | **Phóng thấp sát cỏ (`Launch Drop`)** | Từ tư thế chạy lao tới, tụt trọng tâm cực nhanh `Y=-0.20 -> -1.15`, **nghiêng hông sang sườn trái (`Roll=-42°`)** (KHÔNG ngồi thẳng mông!). | Ngực nghiêng `38°`, đầu giữ thẳng khóa mắt vào bóng. | **Trái:** gập mạnh **thu gọn gót chân xuống dưới đùi phải** (tạo đệm trượt).<br>**Phải:** phóng thẳng vươn dài tối đa về trước. | **Tay trái:** hạ xuống **chống lòng bàn tay trượt trên mặt cỏ** giữ trục thân!<br>**Tay phải:** gập ngang sườn/nhấc nhẹ phía trên đối trọng. | Đúng tư thế xoạc bóng đá thật 100%: trượt bằng má ngoài đùi trái + tay trái tựa cỏ! |
| **`f07–f21`** | **QUÉT MÓC BÓNG (`FULL EXTENSION SWEEP`)** | Trượt thấp nhất `Y=-1.35`, hông hơi xoay quét ngang `+18°`. | Ngực giữ nghiêng thấp nhưng vai mở rõ, ánh mắt sắc lạnh nhìn điểm cắt bóng. | **Phải:** **duỗi thẳng 100% (`175°`) sát mặt cỏ**, mũi giày hơi móc vào trong (`SlideSweep` @ `f10–f16`) để cắt trọn quả bóng!<br>**Trái:** gập gọn phía dưới, tuyệt đối KHÔNG duỗi song song với chân phải! | **Tay trái:** chống đất chịu lực suốt pha trượt.<br>**Tay phải:** giơ mở tự nhiên theo đà xoay vai. | Nhìn từ ngang & chéo thấy rõ **đường thẳng sắc lẹm** của chân xoạc dài + thân nghiêng chiến binh! |
| **`f22–f31`** | **Chống tay đẩy hông bật dậy (`Athletic Pop-Up`)** | Tay trái + chân trái (đã gập sẵn dưới đùi!) **đạp đất đẩy hông bật lên nhanh** từ `Y=-1.35 -> -0.35` trong `9f`! | Thân dựng nhanh về thế lao tới. | Chân trái đã gập sẵn dưới thân nên **chuyển ngay thành chân trụ đứng dậy** cực tự nhiên, chân phải thu nhanh về bước tiếp! | Tay trái đẩy đất rồi vung vào nhịp chạy. | Chuyển từ trượt sang đứng dậy siêu mượt, không bị "teleport đứng phắt dậy". |
| **`f32–f41`** | **Ổn định & Bứt tốc tiếp** | Về `Y=-0.20`. | Hướng mắt theo bóng vừa cướp. | Bước sải đầu tiên sẵn sàng cướp quyền kiểm soát. | Về thế chạy. | Ready for `Dribble` ngay lập tức! |

#### B. `GK_AerialDiveRight` (Thủ Môn Bay Người Cứu Thua Góc Cao)
| Frame (`t`) | Nhịp | `Root / LowerTorso` | `UpperTorso & Head` | Hai Chân | Hai Cánh Tay | Cảm giác Gagamaru / Pro GK |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`f00–f06`** | **Bước đệm & Đạp bùng nổ (`Push-Off`)** | Hạ trọng tâm sâu `Y=-0.45`, dồn lực sang **chân phải** (chân phía bóng!). | Vai xoay nghiêng hướng góc cao phải, mắt khóa điểm cắt quỹ đạo bóng. | **Phải:** gối khuỵu sâu rồi đạp duỗi nổ hết lực đẩy ngang–lên.<br>**Trái:** đánh ngang kéo đà. | Hai tay thu gọn ngang ngực rồi sẵn sàng bung vọt. | Phản lực đạp đất cực rõ — không bị kiểu "tự bay lơ lửng". |
| **`f07–f22`** | **DUỖI THÂN TỐI ĐA TRÊN KHÔNG (`FULL ARC FLIGHT`)** | Thân xoay ngang song song/chéo lên `25°` so với mặt cỏ, lướt ngang không trung. | Lưng hơi ưỡn mở hình cung nhẹ, **mắt dán vào khoảng giữa 2 bàn tay**! | Hai chân duỗi dài chéo ra sau (1 gối hơi co nhẹ tự nhiên), tạo **1 đường cung dài liền mạch từ mũi chân tới đầu ngón tay**! | **Tay trên (Trái)** vươn dài hết biên độ tới góc cao, **Tay dưới (Phải)** vươn song song cách `15–20cm` tạo hình **chữ W đón bóng** (`DiveCatchWindow` @ `f10–f22`). | Silhouette bay cực dài, cực đẹp, đọc rõ ngay tầm cản phá trên không! |
| **`f23–f34`** | **Thu bóng vào ngực & Tiếp đất lăn vai** | Thân xoay nhẹ để **tiếp đất bằng má ngoài đùi -> hông -> vai** (không đập thẳng mặt/bụng!). | Cằm gập nhẹ bảo vệ đầu. | Hai gối hơi thu khi chạm cỏ. | Nếu bắt dính: **kéo chặt bóng ôm vào ngực trước khi lưng/vai chạm đất**; nếu đấm/đẩy: vẩy cổ tay đẩy mạnh rồi chống tay giảm chấn. | Rất thật & khác biệt giữa `DiveCaught` vs `DiveMiss`! |
| **`f35–f47`** | **Bật dậy nhanh (`GK_DiveRecovery`)** | Lăn lấy đà chống 1 tay bật gối đứng lên. | Mắt quét sân tìm đồng đội phản công. | Rút chân trụ bật đứng dậy. | Đưa về thế `GK_ReadyIdle` hoặc `GK_HoldBallIdle`. | Nhịp gọn, sẵn sàng ném phản công tức thì! |

---

## 5. Nâng Cấp Hệ Thống Trigger, Blending & Cảm Giác Lực Trong GoalBreak

Chỉ có từng clip đẹp riêng lẻ **vẫn chưa đủ** để đạt độ mượt như **Blue Lock: Rivals / Azure Latch / EA FC**. Hệ thống phát animation trong GoalBreak (`ActionAnimations`, `BotAnimations`, `InputController`, `LocomotionMath`, `BallView`) cần 5 nâng cấp kiến trúc sau khi vào giai đoạn triển khai:

```mermaid
flowchart LR
    Input["Input & Ball Context\n(Speed, BallOffsetX, BallY, IncomingVel, MoveDir)"] --> Resolver["Contextual Clip Resolver\n(LocomotionMath v2)"]
    Resolver --> LocoLayer["Layer 1: Locomotion\n(OffBall / Dribble / Strafe / Backpedal / Air)"]
    Resolver --> ActionLayer["Layer 2: Action & Ball Tech\n(Receive L/R, Reach L/R, Pass L/R, RunShot vs StandShot, Volley, Header, Cut L/R, Slide)"]
    Resolver --> OverlayLayer["Layer 3: Upper-Body & Procedural\n(CallForPass, Head-LookAt-Ball, Dynamic Lean)"]
    ActionLayer --> Markers["KeyframeMarker Bus\n(Contact / Touch / Plant / Release)"]
    Markers --> Feel["Game-Feel Sync\n(Local Hitstop 40-60ms + Ball Snap + VFX + SFX + Cam Punch)"]
```

1. **Contextual Clip Resolver (Chọn clip thông minh theo ngữ cảnh thực tế):**
   - **Khi Sút:**
     - `ballHeight > 2.2 studs` (bóng trên không): chọn `ShotVolley_DirectRight/Left` (hoặc `AerialBicycle` nếu đang nhảy + quay lưng).
     - `curveInput ~= 0` (có vuốt cong): chọn `ShotCurve_InsideBend` (hoặc `ShotCurve_Trivela` nếu bóng lệch ngoài chân thuận).
     - `planarSpeed > 14 st/s` (đang chạy nhanh): chọn **`ShotRunning_StrideDrive`** (bỏ khựng!).
     - `planarSpeed <= 14 st/s` (đứng / chạy chậm): chọn **`ShotStationary_PowerKick`**.
   - **Khi Nhận Bóng (`PossessionId` chuyển sang actor từ trạng thái `Free` / `Pass`):**
     - Tính vector vận tốc bóng đến trong không gian local của nhân vật (`localBallPos`, `localBallVel`, `ballHeight`):
       - `ballHeight >= 3.2`: `JumpTrap_Chest` hoặc `JumpTrap_AirFoot`.
       - `ballHeight < 3.2` & `localBallPos.X < -0.9`: `ReceiveGround_FromLeft` hoặc `ReachTouch_BallLeft`.
       - `ballHeight < 3.2` & `localBallPos.X > 0.9`: `ReceiveGround_FromRight` hoặc `ReachTouch_BallRight`.
       - Còn lại: `ReceiveGround_FrontTrap`.
   - **Khi Rê Bóng (`Dribble`):** Đọc hướng di chuyển / phím `A/D` hiện tại để chọn **`Dribble_CutLeft`** vs **`Dribble_CutRight`**, không khóa cứng 1 hướng như hiện tại!
   - **Khi Locomotion:** Tách hẳn **`hasBall == true`** (`Idle_WithBall`, `Dribble_Jog`, `Dribble_Sprint`) với **`hasBall == false`** (`Idle_Ready`, `Walk_OffBall`, `Run_OffBall_Sprint`, `Move_Backpedal`, `Move_StrafeLeft/Right`).
2. **Dynamic Fade-Time theo độ khẩn cấp (không dùng 1 số fade cứng cho mọi clip):**
   - Nối `Charge -> Kick` hoặc `AerialCharge -> Strike`: **`fade = 0.02–0.03s`** (giữ trọn đà không bị nội suy quay ngược chân!).
   - Bùng nổ (`Volley`, `RunningShot`, `DribbleCut`, `Slide`, `GKDive`, `Steal`): **`fade = 0.04–0.06s`**.
   - Nhận bóng / Chuyền bóng / Chuyển đổi Locomotion: **`fade = 0.08–0.14s`** cho mềm mại không giật khớp.
3. **Micro-Hitstop & Velocity-Matched Playback:**
   - Ngay khi `KeyframeMarker` (`KickContact`, `HeaderContact`, `SlideSweep`) kích hoạt trên Client: giảm `track:AdjustSpeed(0.12)` trong `45–60ms` (đồng bộ VFX freeze + Camera impact nhẹ + âm thanh sút 3 lớp), rồi trả lại `1.0` -> tạo **cú "khựng lực anime"** cực đã mắt!
   - Các clip `Walk / Run / Dribble_Sprint / Strafe` scale `AdjustSpeed` mượt theo `planarSpeed / authoredSpeed` để chân không trượt trên sân.
4. **Quy trình kiểm chứng chất lượng bắt buộc cho TỪNG clip mới (Không để lọt clip xấu như Wave 1):**
   - Mỗi clip trước khi đưa vào Studio đều phải qua **3 cổng QA nghiêm ngặt**:
     1. *Blender 3-Góc + Biểu đồ tốc độ (Side / 3/4 Front / Top):* Kiểm tra đường cong silhouette, chân sút vượt `-115°`, tay đối trọng không vểnh trời, chân xoạc duỗi thẳng sát đất, chân trụ không lún/trượt (`clamp_ground_clearance` + `Foot.X` counter-rotation).
     2. *Kiểm tra tương phản tốc độ (`Fast/Slow Ratio`):* Peak angular velocity ở pha Impact phải đạt tối thiểu `3.5×–5×` pha Anticipation (đảm bảo "có nhanh có chậm", không chạy đều kiểu robot).
     3. *Kiểm tra trực tiếp trên R15 Rig sống trong Studio Play Solo* (quay slow-mo `0.2×` và `1.0×` với bóng thật trên sân để xác nhận điểm chạm chân–bóng khớp 1:1).
5. **Tối ưu hiệu năng 120 FPS & Bot LOD (giữ vững thành quả tối ưu AI vừa làm):**
   - Toàn bộ clip mới đều chạy **lazy-load theo nhu cầu** trong `ActionAnimations` (bot chỉ load clip nào nó thực sự dùng, giữ RAM & Animator overhead cực thấp).
   - Áp dụng **Mirroring toán học ở build-time** (chỉ cần author tinh xảo 1 phía rồi tự động mirror 15 khớp cho cặp Left/Right: `Receive L/R`, `Reach L/R`, `Pass L/R`, `Cut L/R`, `Slide L/R`, `Volley L/R`, `GK Dive L/R`) giúp tăng gấp đôi độ phong phú mà đảm bảo chất lượng 2 bên đồng đều tuyệt đối.

---

## 6. Lộ Trình Thực Thi Đề Xuất (Chờ Owner Chốt Trước Khi Bắt Tay Làm)

Để làm **từng bước thật chắc, thật đẹp, không làm ẩu hàng loạt**, đề xuất chia làm **4 Đợt (Milestones)** — xong đợt nào kiểm chứng trực tiếp trên Studio cho Owner duyệt đẹp 100% mới sang đợt tiếp theo:

| Đợt | Nội dung triển khai | Số lượng clip | Mục tiêu nhìn thấy ngay trong game |
| :--- | :--- | :---: | :--- |
| **Đợt 1 (Nền tảng Core Movement + Sút & Rê Chuẩn)** | Làm lại triệt để theo 6 Luật Vàng: `Idle_Ready`, `Idle_WithBall`, `Walk`, `Run_OffBall_Sprint`, `Dribble_Jog`, `Dribble_Sprint`, `Move_Backpedal`, `Move_StrafeLeft/Right`, `Jump/Air/Land`, **`ShotStationary_Charge/PowerKick`**, **`ShotRunning_StrideDrive`**, **`ShotCurve_InsideBend`**, **`Dribble_CutLeft/Right`**, **`Flick_Rainbow`**, **`SlideTackle_Right/Left`**, `React_AnkleBroken`, `React_Stunned`. + Nâng cấp `LocomotionMath` & Contextual Shot/Dribble Resolver + Hitstop sync. | **~24 clip** | Chạy, dẫn bóng, sút đứng có đà, sút lúc đang chạy, cứa lòng, rê bóng trái/phải, gắp bóng, xoạc bóng đẹp lột xác 100%! |
| **Đợt 2 (Nhận Bóng, Bóng Lệch, Chuyền & Không Chiến)** | Toàn bộ **Nhóm B** (`ReceiveGround_FromLeft/Right/Front`, `ReachTouch_BallLeft/Right`, `JumpTrap_Chest/Thigh/AirFoot`), **Nhóm C** (`PassGround_Left/Right`, `PassDriven`, `PassLob_Cross`, `Pass_Backheel`, `CallForPass`), **Nhóm D mở rộng** (`ShotVolley_DirectLeft/Right`, `HalfVolley`, `Trivela`, `Chip`, `ShotFeint`), **Nhóm E** (`Header_Standing/JumpPower/Diving/DribbleTap`), **Nhóm G** (`Steal_StandingPoke`, `ShoulderCheck`, `InterceptLunge L/R`, `Block`). + Nâng cấp trigger Nhận/Chuyền/Header trên Client & Server. | **~28 clip** | Có đầy đủ nhận chuyền trái/phải, nhảy đỡ bóng ngực/chân kiểu Nagi, bóng lệch trái/phải tự rướn chạm, volley 1 chạm kiểu Isagi, đánh đầu & cướp bóng đứng! |
| **Đợt 3 (Thủ Môn Chuẩn Gagamaru & Gọn Nhẹ)** | Nâng cấp toàn bộ bộ **Nhóm H** (`GK_Ready`, `Shuffle L/R`, `Backpedal`, `GroundDive L/R/Fwd`, `AerialDive L/R`, `Catch Standing/High/Low`, `ParryDeflect`, `DiveRecovery L/R`, `Throw Charge/Hold/Release`, `PuntKick`) + rút gọn dung lượng script PackData từ ~740KB xuống gọn sạch. | **~18 clip** | Thủ môn bay người góc chữ A, bắt dính/đẩy bóng, bật dậy & ném phản công cực mượt. |
| **Đợt 4 (8 Style Chữ Ký, Aerial Bicycle & Awakening)** | Nâng cấp `AerialBicycle` + `Vessel` (3 clip) và làm mới toàn bộ animation kỹ năng riêng cho 7 Style còn lại (`VoltStriker`, `IronVanguard`, `BlazeStriker`, `PhantomWing`, `AegisKeeper`, `TitanWall`, `PrismWarden`) + `Awakening` + `Goal Celebrations`. | **~18 clip** | Mỗi Style có bản sắc & thần thái riêng biệt đúng chuẩn game Blue Lock hàng đầu Roblox. |

---

### Câu hỏi chốt nhanh cho Owner trước khi bắt đầu Đợt 1:
1. **Phạm vi & Danh mục ~88 clip** trên đã đủ các tình huống bạn muốn chưa, hay bạn muốn thêm/bớt động tác đặc thù nào nữa (ví dụ: sút 2 chạm giả Two-Gun Volley, chuyền rabona, ăn mừng cụ thể...)?
2. **Về cơ chế gameplay đi kèm animation:** Hiện tại GoalBreak chưa có nút **Pass riêng** và chưa tách sự kiện **Receive/Trap/Header** rõ trên Server (`InputController` hiện chỉ gửi `KickStart/Release/Curve`, `Flick`, `AerialKickStart`, `GKDive`, `GKThrow*`). Khi sang Đợt 1–2, bạn muốn:
   - **(A — Khuyến nghị)** Giữ nguyên control hiện tại ở Đợt 1 (tự động nhận diện ngữ cảnh `StandingShot` vs `RunningShot` vs `CurveShot`, `DribbleCut L/R`, `Receive L/R`, `ReachTouch L/R`, `JumpTrap` từ vị trí/vận tốc bóng), rồi bổ sung thêm phím `Pass` / `Header` / `Standing Steal` ở Đợt 2?
   - **(B)** Chốt luôn bảng phím chuẩn Blue Lock: Rivals (`M1` Shoot/Hold, `Pass` key, `E` Dribble/Steal, `Space` Jump/Header/Rainbow Flick, `R` Call for Pass, `Slide` key) ngay từ Đợt 1?
3. **Thứ tự ưu tiên:** Đồng ý bắt đầu từ **Đợt 1** (làm lại sạch nhóm Core Movement + Contextual Shots + Dribble L/R + Rainbow Flick + Slide + Receive cơ bản) rồi test trực tiếp trong Studio trước khi sang Đợt 2 chứ?
