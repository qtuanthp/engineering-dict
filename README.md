# Engineering Professional Dictionary (EPD)

Từ điển kỹ thuật Anh–Việt, Việt–Anh, Anh–Anh, ưu tiên thuật ngữ chuyên ngành:
Kỹ thuật điện · Điện tử · Bán dẫn · CNTT · Trí tuệ nhân tạo · Điều khiển & Robot · Cơ khí · Ô tô · Hàng không vũ trụ · Quân sự · Xây dựng · Y tế · Kinh tế.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `app/` | Ứng dụng web (bản thử v0): `index.html`, dữ liệu `dict.json` (mục có nghĩa tiếng Việt) và `terms.json` (thuật ngữ Anh–Anh theo lĩnh vực) |
| `pipeline/` | Script tạo dữ liệu từ nguồn mở |

## Tạo lại dữ liệu

```bash
mkdir -p data/wd
curl -sS https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl | python3 pipeline/filter_en.py data/en_filtered.jsonl
curl -sS -o data/vi.jsonl https://kaikki.org/dictionary/Vietnamese/kaikki.org-dictionary-Vietnamese.jsonl
# Truy vấn Wikidata vào data/wd/*.json (xem CLAUDE.md)
python3 pipeline/build.py data app
```

## Nguồn dữ liệu & giấy phép

- [Wiktionary](https://en.wiktionary.org) qua [kaikki.org](https://kaikki.org): CC BY-SA 4.0 (phải ghi nguồn; dữ liệu phái sinh chia sẻ cùng giấy phép)
- [Wikidata](https://www.wikidata.org): CC0
