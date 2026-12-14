import io
import os
import sys
import json
import argparse
from pathlib import Path

# Ensure module path resolution works from any working directory
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from core import (
    GLYPHS_DIR,
    DEFAULT_CHAR_SEQUENCE,
    load_manifest,
    save_manifest,
    remap_glyph_char,
    process_scan_image,
    render_handwriting_document,
    generate_scan_template,
    generate_sample_scan_sheet,
    extract_document_text,
)
from pre_render_check import run_pre_render_check

# Re-export core for backwards compatibility
from core import *


def main():
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if isinstance(sys.stderr, io.TextIOWrapper):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="WSPR Handwriting Studio Python Engine")
    parser.add_argument("--action", required=True, choices=[
        "scan", "render", "check", "list-glyphs", "delete-glyph", "clear-glyphs",
        "template", "sample-scan", "remap-glyph", "extract-doc"
    ])
    parser.add_argument("--payload", type=str, default="{}")
    parser.add_argument("--payload-file", type=str, default="")
    args = parser.parse_args()

    try:
        if args.payload_file and os.path.exists(args.payload_file):
            with open(args.payload_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        else:
            data = json.loads(args.payload)
    except Exception as e:
        print(json.dumps({"success": False, "error": f"Invalid JSON payload: {e}"}))
        return

    try:
        if args.action == "scan":
            res = process_scan_image(
                image_path=data.get("imagePath", ""),
                char_order=data.get("charOrder", DEFAULT_CHAR_SEQUENCE),
                use_ai=bool(data.get("useAi", True)),
                api_key=data.get("apiKey", "")
            )
            print(json.dumps(res, ensure_ascii=False))

        elif args.action == "render":
            res = render_handwriting_document(data)
            print(json.dumps(res, ensure_ascii=False))

        elif args.action == "check":
            res = run_pre_render_check(data)
            print(json.dumps(res, ensure_ascii=False))

        elif args.action == "list-glyphs":
            manifest = load_manifest()
            glyphs_out = {}
            for ch, items in manifest.get("glyphs", {}).items():
                valid = []
                for it in items:
                    fp = GLYPHS_DIR / it["file"]
                    if fp.exists():
                        valid.append({**it, "fullPath": str(fp)})
                if valid:
                    glyphs_out[ch] = valid
            print(json.dumps({
                "success": True,
                "glyphs": glyphs_out,
                "totalChars": len(glyphs_out),
                "defaultSequence": DEFAULT_CHAR_SEQUENCE
            }, ensure_ascii=False))

        elif args.action == "delete-glyph":
            ch = data.get("char")
            file_to_del = data.get("file")
            manifest = load_manifest()
            if ch in manifest.get("glyphs", {}):
                if file_to_del:
                    manifest["glyphs"][ch] = [
                        x for x in manifest["glyphs"][ch] if x.get("file") != file_to_del
                    ]
                    fp = GLYPHS_DIR / file_to_del
                    if fp.exists():
                        fp.unlink()
                else:
                    for x in manifest["glyphs"][ch]:
                        fp = GLYPHS_DIR / x.get("file", "")
                        if fp.exists():
                            fp.unlink()
                    del manifest["glyphs"][ch]
                if ch in manifest["glyphs"] and not manifest["glyphs"][ch]:
                    del manifest["glyphs"][ch]
                save_manifest(manifest)
            print(json.dumps({"success": True}))

        elif args.action == "clear-glyphs":
            for f in GLYPHS_DIR.glob("*.png"):
                try:
                    f.unlink()
                except Exception:
                    pass
            save_manifest({"glyphs": {}})
            print(json.dumps({"success": True}))

        elif args.action == "template":
            res = generate_scan_template()
            print(json.dumps(res, ensure_ascii=False))

        elif args.action == "sample-scan":
            res = generate_sample_scan_sheet()
            print(json.dumps(res, ensure_ascii=False))

        elif args.action == "remap-glyph":
            res = remap_glyph_char(
                old_char=data.get("oldChar", ""),
                filename=data.get("file", ""),
                new_char=data.get("newChar", "")
            )
            print(json.dumps(res, ensure_ascii=False))

        elif args.action == "extract-doc":
            res = extract_document_text(
                file_path=data.get("filePath", ""),
                max_chars=int(data.get("maxChars", 100000))
            )
            print(json.dumps(res, ensure_ascii=False))

    except Exception as e:
        import traceback
        print(json.dumps({
            "success": False,
            "error": str(e),
            "trace": traceback.format_exc()
        }, ensure_ascii=False))


if __name__ == "__main__":
    main()
