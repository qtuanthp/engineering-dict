# Ghi chú dự án cho Claude

## Chủ dự án
- Người dùng không lập trình: họ đưa ý tưởng, quyết định, kiểm thử. Claude viết toàn bộ code.
- Giao tiếp bằng tiếng Việt, giải thích dễ hiểu, tránh thuật ngữ lập trình khi không cần.
- Thiết bị của chủ dự án: iPhone + Windows 11.
- Commit theo cấu hình git của môi trường cloud (Claude, noreply@anthropic.com, có chữ ký Verified); không đưa Gmail của chủ dự án vào lịch sử git.
- Môi trường cloud dành riêng: "Engineering Professional Dictionary" (mở Wikidata, kaikki.org, Tatoeba, GitHub raw).

## Sản phẩm
- Tên: Engineering Professional Dictionary (EPD).
- Mô hình: miễn phí ban đầu, sau có gói trả phí cho tính năng nâng cao. Chỉ dùng dữ liệu cho phép thương mại (CC0, CC BY, CC BY-SA); dữ liệu GPL cần cân nhắc.
- Lĩnh vực ưu tiên (mã): el Kỹ thuật điện, ee Điện tử, sc Bán dẫn, it CNTT, ai Trí tuệ nhân tạo, rb Điều khiển & Robot, me Cơ khí, au Ô tô, ae Hàng không vũ trụ, mi Quân sự, cv Xây dựng, md Y tế, ec Kinh tế.
- Tầm nhìn: đa nền tảng, đồng bộ dữ liệu cá nhân, học từ vựng (lặp lại ngắt quãng, thẻ theo ngữ cảnh câu), tra cứu trên màn hình (extension trình duyệt, phím tắt desktop, Share/Action extension iOS).

## Kiến trúc đã chọn
Web app (PWA) trước, sau đó Capacitor (iOS/Android), Tauri (Windows/macOS) và extension trình duyệt dùng chung code. Đồng bộ dự kiến dùng Supabase.

## Trạng thái
- v0 (xong): `app/index.html`. Tra cứu offline, 13 lĩnh vực, lịch sử, sổ từ, ôn tập (lưu localStorage).
  - Đang publish dạng Claude Artifact: https://claude.ai/artifact/Wz7nde9F1S3upcs96guU38
  - `index.html` là fragment (không có `<!doctype>`/`<head>`) vì Artifact tự bọc khung; khi deploy độc lập cần thêm khung HTML.
- Dữ liệu:
  - `app/dict.json` (~14 MB): mục có nghĩa tiếng Việt và mục Việt→Anh.
  - `app/terms.json` (~9 MB): thuật ngữ Anh–Anh theo lĩnh vực.
  - Bản ghi: `w`, `l` ("vi" nếu là mục tiếng Việt), `p`, `ipa`, `d` [mã lĩnh vực], `vi` [nghĩa Việt], `s` [{`g` định nghĩa, `d`, `x` ví dụ}], `dvi`.
- Pipeline:
  - `pipeline/filter_en.py`: lọc theo luồng dump Wiktionary tiếng Anh (3.4 GB).
  - `pipeline/build.py`: gộp Wiktionary EN + VI + Wikidata, gắn lĩnh vực theo topic và từ khoá.
  - Wikidata: truy vấn SPARQL `?item wdt:P279+ wd:ROOT` có nhãn vi + en, lưu vào `data/wd/<tên>.json`. ROOT: electronic Q11653, hardware Q3966, software Q7397, machine Q11019, tool Q39546, aircraft Q11436, spacecraft Q40218, weapon Q728, vehicle Q42889, building Q41176, disease Q12136.

## Việc tiếp theo (backlog)
1. Thêm nguồn Anh–Việt lớn hơn (bộ từ điển Hồ Ngọc Đức, kiểm tra giấy phép GPL), vì nhiều từ kỹ thuật (vd. "torque") chưa có nghĩa Việt.
2. Bổ sung thuật ngữ cho Bán dẫn, AI, Robot (hiện dưới 200 mục mỗi lĩnh vực).
3. Deploy web độc lập (Cloudflare Pages) + PWA cài được lên màn hình iPhone.
4. v1: tài khoản + đồng bộ (Supabase).
5. Extension trình duyệt tra từ trên trang web.
