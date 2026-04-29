from __future__ import annotations

"""GLM-5V-Turbo multimodal analysis script.

Called by the glm-picture-analyse skill to analyze images, PDFs, videos,
and other multimodal files that pure text models cannot process directly.

Usage:
    python analyze.py --file <path> --prompt <text> --api-key <key> [--endpoint <url>]
"""

import argparse
import base64
import json
import sys
import time
from pathlib import Path

MIME_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".webp": "image/webp",
    ".bmp": "image/bmp",
    ".pdf": "application/pdf",
    ".doc": "application/msword",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain",
    ".mp4": "video/mp4",
    ".avi": "video/avi",
    ".mov": "video/quicktime",
}

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}
VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}
SUPPORTED_EXTENSIONS = set(MIME_TYPES.keys()) | VIDEO_EXTENSIONS


def get_file_type(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()
    if ext in IMAGE_EXTENSIONS:
        return "image"
    if ext in VIDEO_EXTENSIONS:
        return "video"
    if ext in (".pdf", ".doc", ".docx", ".txt"):
        return "file"
    if ext in MIME_TYPES:
        return "file"
    return "unknown"


def encode_file(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()
    mime = MIME_TYPES.get(ext, "application/octet-stream")

    with open(file_path, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")

    return f"data:{mime};base64,{data}"


def call_glm_api(api_key: str, endpoint: str, file_paths: list[str],
                 prompt: str, model: str = "glm-5v-turbo") -> dict:
    try:
        from zhipuai import ZhipuAI
    except ImportError:
        return {
            "success": False,
            "error": "zhipuai package not installed. Run: pip install zhipuai"
        }

    client = ZhipuAI(api_key=api_key, base_url=endpoint)

    content_parts = []
    for fp in file_paths:
        file_type = get_file_type(fp)
        data_uri = encode_file(fp)

        if file_type == "image":
            content_parts.append({
                "type": "image_url",
                "image_url": {"url": data_uri}
            })
        elif file_type == "video":
            content_parts.append({
                "type": "video_url",
                "video_url": {"url": data_uri}
            })
        else:
            content_parts.append({
                "type": "file_url",
                "file_url": {"url": data_uri}
            })

    content_parts.append({"type": "text", "text": prompt})

    max_retries = 2
    last_error = None

    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": content_parts}],
                thinking={"type": "enabled"},
            )
            return {
                "success": True,
                "content": response.choices[0].message.content
            }
        except Exception as e:
            last_error = str(e)
            if attempt < max_retries - 1:
                time.sleep(2)

    return {"success": False, "error": last_error}


def main():
    sys.stdout.reconfigure(encoding='utf-8')

    parser = argparse.ArgumentParser(
        description="Analyze multimodal files with GLM-5V-Turbo"
    )
    parser.add_argument("--file", action="append", required=True,
                        dest="files", help="File path(s) to analyze")
    parser.add_argument("--prompt", required=True,
                        help="Question or instruction for analysis")
    parser.add_argument("--api-key", required=True,
                        help="GLM API key")
    parser.add_argument("--endpoint",
                        default="https://open.bigmodel.cn/api/paas/v4",
                        help="API endpoint URL")
    parser.add_argument("--model", default="glm-5v-turbo",
                        help="Model ID to use")

    args = parser.parse_args()

    for fp in args.files:
        if not Path(fp).exists():
            result = {"success": False, "error": f"File not found: {fp}"}
            print(json.dumps(result, ensure_ascii=False))
            sys.exit(1)

        ext = Path(fp).suffix.lower()
        if ext not in SUPPORTED_EXTENSIONS:
            result = {
                "success": False,
                "error": f"Unsupported file type: {ext}. Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
            }
            print(json.dumps(result, ensure_ascii=False))
            sys.exit(1)

    result = call_glm_api(
        api_key=args.api_key,
        endpoint=args.endpoint,
        file_paths=args.files if isinstance(args.files, list) else [args.files],
        prompt=args.prompt,
        model=args.model,
    )

    print(json.dumps(result, ensure_ascii=False))
    sys.exit(0 if result["success"] else 1)


if __name__ == "__main__":
    main()
