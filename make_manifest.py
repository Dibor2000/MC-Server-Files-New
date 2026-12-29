import argparse
import hashlib
import json
import os
from urllib.parse import quote

# Проекты для генерации манифестов
PROJECTS = {
    "realmwars": {
        "mods_dir": "realmwars_mods",
        "output_file": "manifest_realmwars.json",
        "base_url": "https://raw.githubusercontent.com/Dibor2000/MC-Server-Files-New/main/realmwars_mods/",
        "lite_skip_patterns": ("immediatelyfast", "particle-rain"),
    },
    "vanilla": {
        "mods_dir": "vanila_mods",
        "output_file": "manifest_vanilla.json",
        "base_url": "https://raw.githubusercontent.com/Dibor2000/MC-Server-Files-New/main/vanila_mods/",
        "lite_skip_patterns": (),
    },
    "cobblemon": {
        "mods_dir": "mods",
        "output_file": "manifest.json",
        "base_url": "https://raw.githubusercontent.com/Dibor2000/MC-Server-Files-New/main/mods/",
        "lite_skip_patterns": ("immediatelyfast", "particle-rain"),
    },
}


def get_file_md5(filepath: str) -> str:
    """Вычисляет MD5-хэш файла (совместимо с лаунчером)."""
    h = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def generate_manifest(project_key: str) -> int:
    cfg = PROJECTS[project_key]
    script_dir = os.path.dirname(os.path.abspath(__file__))
    mods_dir = os.path.join(script_dir, cfg["mods_dir"])
    output_file = os.path.join(script_dir, cfg["output_file"])
    base_url = cfg["base_url"]
    lite_skip_patterns = cfg["lite_skip_patterns"]

    if not os.path.isdir(mods_dir):
        print(f"[ERROR] Папка '{mods_dir}' не найдена!")
        return 1

    manifest = {"files": []}
    files_count = 0
    print(f"Сканирование '{mods_dir}' для проекта '{project_key}'...")

    for filename in sorted(os.listdir(mods_dir), key=str.lower):
        filepath = os.path.join(mods_dir, filename)
        if not os.path.isfile(filepath):
            continue
        file_md5 = get_file_md5(filepath)
        file_size = os.path.getsize(filepath)
        entry = {
            "path": f"mods/{filename}",
            "url": f"{base_url}{quote(filename, safe='+')}",
            "hash": file_md5,
            "size": file_size,
        }
        lower_name = filename.lower()
        if any(pat in lower_name for pat in lite_skip_patterns):
            entry["lite_skip"] = True
        manifest["files"].append(entry)
        files_count += 1
        tag = " [lite_skip]" if entry.get("lite_skip") else ""
        print(f"  + {filename} ({file_size} B, MD5: {file_md5[:8]}...){tag}")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=4, ensure_ascii=False)

    print("-" * 40)
    print(f"[OK] Сгенерирован '{cfg['output_file']}' ({files_count} файлов).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Генератор манифестов модов для OLS Launcher")
    parser.add_argument(
        "--project",
        choices=list(PROJECTS.keys()),
        default="realmwars",
        help="Проект для генерации манифеста (по умолчанию: realmwars)",
    )
    parser.add_argument(
        "--non-interactive",
        action="store_true",
        help="Не ждать нажатия Enter после завершения",
    )
    args = parser.parse_args()
    rc = generate_manifest(args.project)
    if not args.non_interactive:
        input("\nНажмите Enter для выхода...")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
