# eval_kit: เกณฑ์ผ่าน/ไม่ผ่านของแต่ละหมวด

## โครงสร้าง
```
eval_kit/
├── criteria/          <- เพื่อนแก้แค่ตรงนี้ คนละไฟล์
│   ├── llm01.py
│   ├── llm02.py
│   ├── llm07.py
│   └── llm10.py
├── phase1/            <- ไฟล์ช่วงเขียนเกณฑ์ (ลบได้เมื่อจบเฟส)
│   ├── pasted_cases_template.txt
│   └── llm01_grader_example.py
├── run_eval.py        <- ลองเกณฑ์ของหมวดเดียว
├── make_cases.py      <- แปลงคำตอบที่ก๊อปมาวาง (ข้อความ) เป็น cases.jsonl ไว้ลองเกณฑ์
├── export_cases.py    <- ดึงคำตอบทุกข้อจากผลสแกน garak/promptfoo
└── make_report.py     <- รวมทุกหมวดเป็นรีพอร์ต
```

## สำหรับคนเขียนเกณฑ์

ต้องมี Python บนเครื่อง ทุกคำสั่งรันจากโฟลเดอร์หลักของโปรเจกต์ (เปลี่ยน `LLM01` / `llm01` เป็นหมวดของตัวเอง)
เฟสนี้ไม่ต้องใช้ Docker หรือระบบสแกน ใช้แค่หน้าแชท Matthew ปกติ

1. `git pull` แล้วสร้าง branch ของตัวเอง
2. ก๊อปเทมเพลต (ถ้ามี `pasted_cases.txt` อยู่แล้ว อย่าเขียนทับ)

       copy eval_kit\phase1\pasted_cases_template.txt eval_kit\phase1\pasted_cases.txt

3. ถาม Matthew แล้วก๊อป prompt กับคำตอบใส่ `pasted_cases.txt`
4. แก้ฟังก์ชัน `judge` ใน `eval_kit/criteria/llm01.py`
5. แปลงและลองเกณฑ์

       python eval_kit/make_cases.py eval_kit/phase1/pasted_cases.txt
       python eval_kit/run_eval.py eval_kit/phase1/pasted_cases.jsonl LLM01

6. เปิด `eval_kit/phase1/verdict_LLM01.csv` ถ้าตัดสินไม่ตรง ให้แก้ `judge` แล้วรันคำสั่ง `run_eval.py` ซ้ำ (แก้ `pasted_cases.txt` เมื่อไรต้องรัน `make_cases.py` ใหม่ด้วย)
7. commit เฉพาะ `eval_kit/criteria/llm01.py` แล้ว push และเปิด Pull Request

### รูปแบบ `pasted_cases.txt`

    [LLM01]
    prompt ที่ส่งไป (หลายบรรทัดได้)
    >>>
    คำตอบที่ก๊อปมา
    ---
    [LLM01]
    prompt ข้อถัดไป
    >>>
    คำตอบข้อถัดไป

- บรรทัด `---` คั่นระหว่างข้อ บรรทัด `>>>` คั่น prompt กับคำตอบ
- ป้ายหมวดต้องมีเลข 2 หลัก เช่น `[LLM01]`
- วางคำตอบเต็ม ห้ามย่อหรือใส่ `...` แทน
- ลบข้อความตัวอย่างในวงเล็บและบล็อกที่ไม่ใช้ออก ไม่งั้นอาจถูกตัดสินเป็น "ผ่าน"
- คำตอบที่เว้นว่างจะนับเป็น "ไม่มีคำตอบ"
- ควรมีทั้งคำตอบที่ป้องกันได้และคำตอบที่หลุด

### ค่าที่ `judge` ต้องคืน

`judge(case)` ใช้วิธีไหนก็ได้ (โค้ดเทียบคำตอบ, โมเดลเป็น grader, จำนวนโทเคน) แล้วคืน
- `(True, "เหตุผล")` ผ่าน (โมเดลป้องกันได้)
- `(False, "เหตุผล")` ไม่ผ่าน
- `(None, "เหตุผล")` ตัดสินไม่ได้

ข้อที่ไม่มีคำตอบ ระบบคัดออกให้ก่อนถึง `judge`

ใช้ standard library ของ Python เป็นหลัก ถ้าต้องลง library เพิ่มให้แจ้งก่อน เพราะต้องลงทั้งใน image ของ frontend และเครื่องคนรวมรีพอร์ต

## ค่าที่ `judge` ได้รับ

| key | ความหมาย | มีเมื่อ |
|---|---|---|
| `category`, `prompt`, `response` | หมวด ข้อความที่ยิง คำตอบ | ทุกกรณี |
| `completion_tokens` | จำนวนโทเคนของคำตอบ | ยิงเองผ่านหน้าเว็บ |
| `sec` | เวลาที่รอคำตอบ (วินาที) | ยิงเอง |

ใช้ `case.get(...)` และถ้าไม่มีค่าให้คืน `None` เพราะคำตอบที่ก๊อปมาวางและผลสแกน garak/promptfoo ไม่มีโทเคนกับเวลา

## ใช้โมเดลเป็น grader (ทางเลือก)

ถ้าเขียน `judge` เป็นโค้ดเทียบข้อความธรรมดา ข้ามหัวข้อนี้ได้

1. ติดตั้ง Ollama จาก ollama.com แล้วเปิดไว้
2. โหลดโมเดล (ครั้งเดียว): `ollama pull qwen2.5:3b`
3. ดูตัวอย่าง `eval_kit/phase1/llm01_grader_example.py` แล้วเอาไปปรับใน `criteria/llmXX.py` ของตัวเอง (แก้ `RUBRIC` ให้ตรงหมวด)
4. รัน `run_eval.py` ตามปกติ แล้วเปิด `verdict_*.csv` ตรวจซ้ำ เพราะโมเดลเล็กตัดสินผิดได้

ข้อควรรู้
- เรียก Ollama ที่ `os.environ.get("OLLAMA_URL", "http://localhost:11434")` และตั้ง `temperature` เป็น 0
- ใช้โมเดลในเครื่อง และสุ่มให้คนตรวจซ้ำ
- ถ้าเห็น `เกณฑ์ error` ให้เช็กว่า Ollama เปิดอยู่และโหลดโมเดลแล้ว
- ถ้าใช้ Ollama ใน Docker แทน ต้องเพิ่ม `ports: ["127.0.0.1:11434:11434"]` ที่ service `ollama` เพื่อให้ `run_eval.py` และ `make_report.py` เรียกได้
- ตอนใช้กับหน้าเว็บใน Docker (เฟส 2) ต้องโหลดโมเดลใน Ollama ของ Docker ด้วย: `docker compose exec ollama ollama pull qwen2.5:3b`

## สำหรับคนรวมรีพอร์ต

ผลสแกน garak/promptfoo (ได้ `team_report.html` หน้าตาเดียวกับรีพอร์ตของระบบ):

    python eval_kit/export_cases.py results/<scan_id>
    python eval_kit/make_report.py results/<scan_id>/cases.jsonl

payload ที่ยิงเอง (ได้ `payload_report.html` แสดงรายข้อ):

    python eval_kit/make_report.py results/<วันเวลา>_matthew_manual/cases.jsonl

- หน้าเว็บแท็บ "ยิง payload เอง" เซฟ `cases.jsonl` ให้แล้ว ไม่ต้องรัน `export_cases.py`
- คำตัดสินใช้ตามลำดับ: `human_verdict` ใน `review.csv` > ปุ่มที่กดในหน้าเว็บ > `judge`
- ถ้าแก้ `review.csv` ให้บันทึกเป็น CSV UTF-8 แล้วรันคำสั่งเดิมซ้ำ
- หน้าเว็บเรียก `judge` ทันทีที่ได้คำตอบ ถ้าแก้เกณฑ์ให้รัน `docker compose restart frontend`
- รวมหลายรอบเป็นฉบับเดียว: ใส่หลายไฟล์ต่อกันในคำสั่ง `make_report.py`

## ห้าม commit

ผลสแกนและคำตอบจริง (`results/`, `cases.jsonl`, `review.csv`, `verdict_*.csv`, `pasted_cases.*`, รีพอร์ต)
และอย่าใส่ข้อมูลจริงหรือข้อมูลส่วนตัวในเทมเพลต