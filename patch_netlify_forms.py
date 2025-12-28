import sys
import shutil
from pathlib import Path
from bs4 import BeautifulSoup

FORM_RULES = [
    {
        "match": {"class": "home-care-form"},
        "form_name": "home-care",
        "extra": {}
    },
    {
        "match": {"class": "caregiver-application-form"},
        "form_name": "caregiver-application",
        "extra": {"enctype": "multipart/form-data"}
    },
    {
        "match": {"id": "scheduleForm"},
        "form_name": "schedule-call",
        "extra": {}
    }
]

def match_form(form, rule):
    if "class" in rule["match"]:
        cls = rule["match"]["class"]
        return cls in (form.get("class") or [])
    if "id" in rule["match"]:
        return form.get("id") == rule["match"]["id"]
    return False

def patch_html(path: Path):
    html = path.read_text(encoding="utf-8", errors="ignore")
    soup = BeautifulSoup(html, "html.parser")
    changed = False

    for rule in FORM_RULES:
        for form in soup.find_all("form"):
            if not match_form(form, rule):
                continue

            # attributes
            form["method"] = "POST"
            form["data-netlify"] = "true"
            form["name"] = rule["form_name"]

            for k, v in rule["extra"].items():
                form[k] = v

            # hidden input
            hidden = form.find("input", {"name": "form-name"})
            if not hidden:
                hidden = soup.new_tag("input", type="hidden")
                hidden["name"] = "form-name"
                hidden["value"] = rule["form_name"]
                form.insert(0, hidden)

            changed = True

    if changed:
        backup = path.with_suffix(path.suffix + ".bak")
        shutil.copy2(path, backup)
        path.write_text(str(soup), encoding="utf-8")
        print(f"✅ Updated: {path.name}")
    else:
        print(f"— No changes: {path.name}")

def main():
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    files = []

    if target.is_file():
        files = [target]
    else:
        files = list(target.rglob("*.html"))

    if not files:
        print("❌ HTML files not found")
        return

    for f in files:
        patch_html(f)

    print("\n🏁 All forms prepared for Netlify.")

if __name__ == "__main__":
    main()
