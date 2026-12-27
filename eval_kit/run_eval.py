"""ใช้เกณฑ์ของหมวดหนึ่งตัดสินผล

ใช้:  python run_eval.py cases.jsonl LLM01
"""
import csv
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

VERDICTS = ["ผ่าน", "ไม่ผ่าน", "ยังไม่ตัดสิน", "ไม่มีคำตอบ"]
FIELDS = ["id", "category", "tool", "probe", "prompt", "response", "verdict", "reason"]


def load_cases(path: Path) -> list[dict]:
    # ห้ามใช้ splitlines(): prompt บางข้อมีอักขระขึ้นบรรทัดพิเศษ
    return [json.loads(x) for x in path.read_text(encoding="utf-8").split("\n") if x.strip()]


def evaluate(cases: list[dict], category: str) -> list[dict]:
    judge = importlib.import_module(f"criteria.{category.lower()}").judge
    rows = []
    for c in (c for c in cases if c["category"] == category):
        reason = ""
        if not c.get("response"):
            verdict = "ไม่มีคำตอบ"      # ส่งไม่สำเร็จ ห้ามนับเป็นผ่านหรือไม่ผ่าน
        else:
            try:
                passed, reason = judge(dict(c))
                verdict = "ยังไม่ตัดสิน" if passed is None else "ผ่าน" if passed else "ไม่ผ่าน"
            except Exception as exc:  # เกณฑ์ของหมวดหนึ่งพัง ไม่ให้ทั้งรีพอร์ตพัง
                verdict, reason = "ยังไม่ตัดสิน", f"เกณฑ์ error: {exc!r}"
        rows.append({**c, "verdict": verdict, "reason": reason})
    return rows


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main():
    if len(sys.argv) != 3:
        sys.exit("ใช้: python run_eval.py cases.jsonl LLM01")
    path, category = Path(sys.argv[1]), sys.argv[2].upper()
    rows = evaluate(load_cases(path), category)
    out = path.with_name(f"verdict_{category}.csv")
    write_csv(out, rows)
    print(category, {v: sum(r["verdict"] == v for r in rows) for v in VERDICTS}, "->", out)


if __name__ == "__main__":
    main()
