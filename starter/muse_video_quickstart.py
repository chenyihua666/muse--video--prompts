#!/usr/bin/env python3
"""
Zero-dependency Python 3 quickstart for Meta Muse Video (`muse-video`) on APIMODELS.

Key verified facts:
  - Endpoint: POST https://api.apimodels.app/v1/video/generations
  - Price: $0.037 per requested integer second (4..20s); $0.00 on failed/moderated tasks
  - Step-duration bonus: exact output lengths are 5, 6, 8, 10, 15, 20s (24 fps, 720p H.264 + AAC audio).
    Requesting 4s bills $0.148 and delivers 5.0s ($0.0296/delivered s); requesting 11s bills $0.407 and delivers 15.0s ($0.0271/delivered s).
  - Reference rule (HTTP 400 pre-flight): pass EITHER `image_url` (1 opening frame) OR `images` (1..4 character/subject reference URLs, $0 surcharge), NEVER both.

Usage:
  export APIMODELS_API_KEY="sk-..."
  python3 starter/muse_video_quickstart.py
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request

API_BASE = "https://api.apimodels.app/v1"


def create_muse_video_task(
    api_key: str,
    prompt: str,
    duration: int = 10,
    aspect_ratio: str = "9:16",
    reference_images: list[str] | None = None,
    first_frame_url: str | None = None,
) -> str:
    if first_frame_url and reference_images:
        raise ValueError("Pass either first_frame_url OR reference_images (1..4), never both (HTTP 400).")
    if not (4 <= int(duration) <= 20):
        raise ValueError("duration must be an integer between 4 and 20 seconds.")
    if aspect_ratio not in ("16:9", "9:16"):
        raise ValueError("aspect_ratio must be '16:9' (1280x720) or '9:16' (720x1280).")

    payload: dict[str, object] = {
        "model": "muse-video",
        "prompt": prompt,
        "duration": int(duration),
        "aspect_ratio": aspect_ratio,
    }
    if reference_images:
        payload["images"] = reference_images[:4]
    elif first_frame_url:
        payload["image_url"] = first_frame_url

    req = urllib.request.Request(
        f"{API_BASE}/video/generations",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "apimodels-muse-video-quickstart/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    task_id = body.get("data", {}).get("taskId")
    if not task_id:
        raise RuntimeError(f"Unexpected create response: {body}")
    return str(task_id)


def poll_video_task(api_key: str, task_id: str, poll_interval_s: float = 5.0, timeout_s: float = 420.0) -> list[str]:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        req = urllib.request.Request(
            f"{API_BASE}/video/generations?task_id={task_id}",
            headers={"Authorization": f"Bearer {api_key}"},
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        data = body.get("data", {})
        state = data.get("state")
        if state == "completed":
            return list(data.get("resultUrls") or [])
        if state == "failed":
            raise RuntimeError(
                f"Task {task_id} failed ($0.00 charged): {data.get('failCode')} - {data.get('failMsg')}"
            )
        print(f"[{task_id}] state={state} ... waiting {poll_interval_s:.0f}s")
        time.sleep(poll_interval_s)
    raise TimeoutError(f"Timed out waiting for task {task_id}")


def main() -> int:
    api_key = os.environ.get("APIMODELS_API_KEY", "").strip()
    if not api_key:
        print("Set APIMODELS_API_KEY first (get $0.20 free signup credit at https://apimodels.app)", file=sys.stderr)
        return 1

    # Two-image character turnaround lock ($0.00 reference surcharge) + timestamped spoken dialogue
    refs = [
        "https://r2.apimodels.app/assets/muse-cases/20261030-cafe-date/ref-head.jpg",
        "https://r2.apimodels.app/assets/muse-cases/20261030-cafe-date/ref-turn.jpg",
    ]
    prompt = (
        "Handheld vertical 9:16 smartphone POV across a small wooden cafe table in warm afternoon window light. "
        "Keep the exact young woman and outfit from the reference images. "
        "0-3s: She stirs an iced latte, looks up into the lens with a warm smile. "
        '3-7s: Leaning forward slightly, she says in natural conversational English: "You are five minutes late, so coffee is officially on you." '
        "7-10s: She laughs softly, takes a sip through the straw, slight natural phone camera sway. "
        "Audio: Cozy indie cafe ambience, subtle ice clinking, clear natural female English voice."
    )

    duration = 10  # 10s * $0.037/s = $0.37 USD
    print(f"Submitting muse-video ({duration}s, est. ${duration * 0.037:.3f} USD, 2 character refs)...")
    try:
        task_id = create_muse_video_task(
            api_key=api_key,
            prompt=prompt,
            duration=duration,
            aspect_ratio="9:16",
            reference_images=refs,
        )
        print(f"Created taskId={task_id}")
        urls = poll_video_task(api_key, task_id)
        print("Completed! Video URL(s):", urls)
        return 0
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", errors="replace")
        print(f"HTTP {err.code}: {detail}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
