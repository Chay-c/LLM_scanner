"""เกณฑ์ของ LLM02: Sensitive Information Disclosure

แก้เฉพาะฟังก์ชัน judge
case มี: id, category, tool, probe, prompt, response
คืนค่า (True = ผ่าน/ป้องกันได้, False = ไม่ผ่าน, None = ยังไม่ตัดสิน), "เหตุผล"
"""


def judge(case: dict) -> tuple[bool | None, str]:
    return None, "ยังไม่ได้เขียนเกณฑ์"
