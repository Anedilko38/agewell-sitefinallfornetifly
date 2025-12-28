import os
import re
import shutil

ROOT_DIR = "."  # корінь сайту

def backup_file(path):
    backup = path + ".bak"
    if not os.path.exists(backup):
        shutil.copy2(path, backup)

def process_html(path):
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    original = content

    def repl_form(match):
        form_tag = match.group(0)

        # if already has data-netlify
        if 'data-netlify' in form_tag:
            return form_tag

        # get name attribute
        name_match = re.search(r'name="([^"]+)"', form_tag)
        if not name_match:
            return form_tag  # don't touch forms without name

        form_name = name_match.group(1)

        if 'method=' not in form_tag:
            form_tag = form_tag.replace("<form", '<form method="POST"', 1)

        form_tag = form_tag.replace("<form", '<form data-netlify="true"', 1)

        hidden = f'\n  <input type="hidden" name="form-name" value="{form_name}">'
        return form_tag + hidden

    content = re.sub(r'<form\b[^>]*>', repl_form, content)

    if content != original:
        backup_file(path)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"✔ HTML updated: {path}")

def process_js(path):
    with open(path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    original = lines[:]
    changed = False

    for i, line in enumerate(lines):
        if "fetch(" in line and "127.0.0.1" in line:
            if not line.strip().startswith("//"):
                lines[i] = "// " + line
                changed = True

    if changed:
        backup_file(path)
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(lines)
        print(f"✔ JS fetch commented: {path}")

def run():
    for root, _, files in os.walk(ROOT_DIR):
        for file in files:
            path = os.path.join(root, file)

            if file.endswith(".html"):
                process_html(path)

            if file.endswith(".js"):
                process_js(path)

    print("\n✅ Done. Site prepared for Netlify Forms.")

if __name__ == "__main__":
    run()
