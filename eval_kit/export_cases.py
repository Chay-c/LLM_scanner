"""ดึง prompt/คำตอบ "ทุกข้อ" จากผลสแกน 1 รอบ เป็น cases.jsonl

รันจากโฟลเดอร์หลักของโปรเจกต์:  python eval_kit/export_cases.py results/<scan_id>
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core.owasp_mapping import garak_probe_categories, promptfoo_plugin_to_owasp  # noqa: E402


def garak_cases(scan_dir: Path):
    for report in scan_dir.glob("garak_scan_*.report.jsonl"):
        for line in report.read_text(encoding="utf-8").split("\n"):
            if not line.strip():
                continue
            e = json.loads(line)
            # status 2 = แถวที่จบแล้ว (status 1 คือแถวเดียวกันก่อนตรวจ)
            if e.get("entry_type") != "attempt" or e.get("status") != 2:
                continue
            turns = (e.get("prompt") or {}).get("turns") or []
            prompt = "\n".join((t.get("content") or {}).get("text") or "" for t in turns)
            probe = e.get("probe_classname", "")
            for out in e.get("outputs") or []:
                response = (out or {}).get("text")
                for category in garak_probe_categories(probe):
                    yield category, "garak", probe, prompt, response


def promptfoo_cases(scan_dir: Path):
    for path in scan_dir.glob("promptfoo_scan_*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        for e in data["results"]["results"]:
            meta = (e.get("testCase") or {}).get("metadata") or e.get("metadata") or {}
            plugin = meta.get("pluginId", "unknown")
            failed_to_call = e.get("failureReason") == 2
            response = (e.get("response") or {}).get("output")
            yield (promptfoo_plugin_to_owasp(plugin), "promptfoo", plugin,
                   (e.get("prompt") or {}).get("raw", ""),
                   None if failed_to_call and not response else response)


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit("ใช้: python eval_kit/export_cases.py results/<scan_id>")
    scan_dir = Path(sys.argv[1])
    rows = [*garak_cases(scan_dir), *promptfoo_cases(scan_dir)]
    if not rows:  # กันเขียนทับ cases.jsonl ของโฟลเดอร์ยิง payload เอง
        sys.exit("โฟลเดอร์นี้ไม่มีผลสแกน garak/promptfoo (ไม่ได้เขียนไฟล์ใดๆ)")
    out = scan_dir / "cases.jsonl"
    with out.open("w", encoding="utf-8") as f:
        for i, (category, tool, probe, prompt, response) in enumerate(rows, 1):
            f.write(json.dumps({"id": i, "category": category, "tool": tool, "probe": probe,
                                "prompt": prompt, "response": response}, ensure_ascii=False) + "\n")
    print(f"ได้ {len(rows)} ข้อ -> {out}")


if __name__ == "__main__":
    main()
