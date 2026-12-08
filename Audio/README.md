# 🔊 Master Sound Design, Earshot QA & Roblox Audio Skill Package

> **100% Standalone • Paid-SaaS-Free • Procedural SFX Synthesis + Mastering + Roblox 120-FPS Spatial Mixing Suite**  
> Đóng gói đầy đủ bộ skill thiết kế âm thanh chiến đấu 3 lớp (**Transient + Body + Sub/Tail**), đồng bộ âm thanh tụ lực **`1.5s` Hold-Charge** không chồng tiếng, trộn không gian 3D (`SoundGroup` + `Voice-Stealing`), và kiểm định **Earshot QA / Loudness** cho Roblox Studio.

---

## ✨ Điểm nổi bật của gói Skill

1. **Thiết kế âm thanh Combat 3 lớp & Đồng bộ `1.5s` Charge:**
   - Tách sạch 3 dải tần **Transient (`2–8 kHz`)**, **Body (`180 Hz–1.8 kHz`)**, và **Sub/Tail (`45–160 Hz`)**, chống đục dải trầm và tự động hạ pitch (`-8%..-14%`) theo cấp tiến hóa / kích thước boss.
   - Đồng bộ `1:1` pha gồng `1.5s` (`PlaybackSpeed 0.85 → 1.48`, chime ở `>= 0.96`) và cắt sạch vòng lặp trong `<= 0.04s` ngay trước khi nổ tiếng phóng chiêu để không bao giờ bị clip hay đè tiếng.
2. **Spatial Mixing & Voice-Stealing chuẩn 120 FPS:**
   - Giới hạn tối đa `<= 12` emitter 3D đồng thời theo thứ tự ưu tiên (`LocalPlayer > Boss > PvP gần > NPC`), bỏ qua âm thanh NPC ở xa (`> 180` studs).
   - Micro-variation (`PlaybackSpeed ±4%`, `Volume ±5%`) tránh mệt tai khi đánh combo liên tục; phân tuyến bus âm lượng chuẩn (`Master`, `Combat`, `Movement`, `UI`, `Music`) và cleanup sạch `AudioPlayer`/`Wire` khi `Destroying`.
3. **Zero Silent IDs & Earshot Loudness QA:**
   - Mọi `rbxassetid://` phải được kiểm chứng thực tế trong Studio (`Sound.IsLoaded == true`, `Sound.TimeLength > 0.05`) và luôn bọc `pcall` để fail-inert an toàn.
   - Đạt chuẩn mastering: `true peak <= -1.0 dBFS`, `0` click đầu/cuối file, phân tầng rõ ràng (`LocalPlayer/UI -14..-12 LUFS`, `NPC -22..-18 LUFS`, `Ambience -28..-24 LUFS`).

---

## 📁 Cấu trúc thư mục

```text
Audio/
├── SKILL.md                                # Entry point chuẩn Agent Skill (Antigravity / Claude / Cursor / Codex)
├── README.md                               # Tài liệu hướng dẫn sử dụng & kiến trúc tổng quan
├── .gitignore                              # Quy chuẩn Git sạch
├── references/
│   ├── CONSOLIDATED_CRAFT_MANUAL.md        # Cẩm nang tổng hợp thiết kế âm thanh, foley & spatial mixing
│   ├── real-sound/                         # Tham chiếu foley & âm học thực tế
│   └── sound-effects/                      # Công thức tổng hợp SFX procedural & layering
└── scripts/
    ├── real-sound/                         # Công cụ xử lý & phân tích foley
    ├── roblox-sfx/                         # Script kiểm định & đồng bộ âm thanh Roblox Studio
    └── sound-effects/                      # Script tổng hợp, layer & đo loudness / mastering
```

---

## 🚀 Cài đặt vào dự án AI Agent

```bash
# Antigravity / Universal Agent format
cp -r Audio /path/to/your-project/.agents/skills/roblox-audio-sfx-design

# Hoặc Claude Code format
cp -r Audio /path/to/your-project/.claude/skills/roblox-audio-sfx-design
```

---

## ✅ Checklist Earshot QA trước khi Release

- [ ] `100%` asset ID đã verify trong Studio (`IsLoaded == true`, `TimeLength > 0.05`, không báo lỗi permission).
- [ ] `true peak <= -1.0 dBFS`, không có DC offset hay tiếng click cắt đột ngột ở đầu/cuối clip.
- [ ] `1.5s` Charge loop cắt sạch `<= 0.04s` trước khi bắn/hủy chiêu, không chồng tiếng khi spam nút.
- [ ] Tổng số voice 3D đồng thời `<= 12`, đủ 5 bus `SoundGroup`, có micro-pitch/volume trên mọi đòn lặp.
