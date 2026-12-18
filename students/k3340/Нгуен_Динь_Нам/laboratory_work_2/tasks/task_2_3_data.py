import json
from collections import Counter
from pathlib import Path

from django.contrib.auth.hashers import make_password


base_dir = Path(__file__).resolve().parent
source = base_dir / "backups" / "task_2_2_data.json"
target = base_dir / "backups" / "task_2_3_data.json"

if not source.is_file():
    raise FileNotFoundError(f"Không tìm thấy: {source}")

data = json.loads(source.read_text(encoding="utf-8-sig"))

for item in data:
    if item["model"] == "project_first_app.carowner":
        fields = item["fields"]
        fields["username"] = f"owner_{item['pk']}"
        fields["password"] = make_password(None)
        fields.setdefault("passport_number", "")
        fields.setdefault("home_address", "")
        fields.setdefault("nationality", "")

target.write_text(
    json.dumps(data, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print("Created:", target)
print(Counter(item["model"] for item in data))