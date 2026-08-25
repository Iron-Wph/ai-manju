from __future__ import annotations

import hashlib
import json
import random
import re
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import httpx

from .config import Settings
from .models import Episode, StoryDesign
from .project import sha256_file
from .state import StateStore


class AgnesError(RuntimeError):
    pass


def request_fingerprint(kind: str, payload: dict[str, Any]) -> str:
    canonical = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(f"{kind}:{canonical}".encode("utf-8")).hexdigest()


def extract_json(text: str) -> dict[str, Any]:
    text = text.strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    if fenced:
        text = fenced.group(1)
    if not text.startswith("{"):
        first = text.find("{")
        last = text.rfind("}")
        if first >= 0 and last > first:
            text = text[first : last + 1]
    return json.loads(text)


def video_result_url(result: dict[str, Any]) -> str | None:
    metadata = result.get("metadata")
    if not isinstance(metadata, dict):
        metadata = {}
    value = (
        metadata.get("url")
        or result.get("url")
        or result.get("video_url")
        or result.get("remixed_from_video_id")
    )
    return str(value) if value else None


class AgnesClient:
    def __init__(self, settings: Settings, state: StateStore | None = None):
        self.settings = settings
        self.state = state
        self.client = httpx.Client(
            timeout=httpx.Timeout(settings.request_timeout_s),
            headers={
                "Authorization": f"Bearer {settings.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "manju-mvp/0.1.0",
            },
            follow_redirects=True,
        )

    def close(self) -> None:
        self.client.close()

    def _request(
        self,
        method: str,
        url: str,
        *,
        json_body: dict[str, Any] | None = None,
        attempts: int = 3,
    ) -> dict[str, Any]:
        last_error: Exception | None = None
        for attempt in range(attempts):
            try:
                response = self.client.request(method, url, json=json_body)
                if response.status_code in {429, 500, 502, 503, 520}:
                    last_error = AgnesError(
                        f"Agnes HTTP {response.status_code}: "
                        f"{response.text[:300]}"
                    )
                    retry_after = response.headers.get("Retry-After")
                    delay = (
                        float(retry_after)
                        if retry_after and retry_after.isdigit()
                        else min(30.0, 2.0**attempt + random.random())
                    )
                    time.sleep(delay)
                    continue
                response.raise_for_status()
                return response.json()
            except (httpx.HTTPError, ValueError) as exc:
                last_error = exc
                if isinstance(exc, httpx.HTTPStatusError):
                    status = exc.response.status_code
                    if status in {400, 401, 403, 404}:
                        detail = exc.response.text[:500]
                        raise AgnesError(f"Agnes HTTP {status}: {detail}") from exc
                if attempt < attempts - 1:
                    time.sleep(min(30.0, 2.0**attempt + random.random()))
        raise AgnesError(f"Agnes request failed: {last_error}") from last_error

    def chat(
        self,
        prompt: str,
        *,
        max_tokens: int = 8192,
        temperature: float = 0.35,
    ) -> str:
        payload = {
            "model": "agnes-2.0-flash",
            "messages": [
                {
                    "role": "system",
                    "content": "Follow the requested output format exactly.",
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        data = self._request(
            "POST",
            f"{self.settings.api_base}/v1/chat/completions",
            json_body=payload,
        )
        return str(data["choices"][0]["message"]["content"])

    def plan_episode(self, prompt: str) -> Episode:
        text = self.chat(prompt, temperature=0.5)
        try:
            return Episode.model_validate(extract_json(text))
        except Exception as exc:
            repair = self.chat(
                "修复下面 JSON，使它符合原始字段结构。只输出 JSON。\n"
                f"错误：{exc}\n内容：\n{text}",
                max_tokens=8192,
            )
            return Episode.model_validate(extract_json(repair))

    def plan_story_design(self, prompt: str) -> StoryDesign:
        text = self.chat(prompt, max_tokens=6144, temperature=0.65)
        try:
            return StoryDesign.model_validate(extract_json(text))
        except Exception as exc:
            repair = self.chat(
                "修复下面的故事蓝图 JSON。保留具体事件和因果，只输出 JSON。\n"
                f"错误：{exc}\n内容：\n{text}",
                max_tokens=6144,
                temperature=0.2,
            )
            return StoryDesign.model_validate(extract_json(repair))

    def generate_image(
        self,
        *,
        prompt: str,
        output_path: Path,
        ratio: str = "9:16",
        reference_urls: list[str] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": "agnes-image-2.1-flash",
            "prompt": prompt,
            "size": "1K",
            "ratio": ratio,
            "extra_body": {"response_format": "url"},
        }
        if reference_urls:
            payload["extra_body"]["image"] = reference_urls
        fingerprint = request_fingerprint("image", payload)
        if self.state:
            cached = self.state.get(fingerprint)
            if (
                cached
                and cached["status"] == "completed"
                and output_path.exists()
            ):
                return cached["result"]
            self.state.upsert(
                fingerprint, "image", "submitted", payload=payload
            )
        try:
            data = self._request(
                "POST",
                f"{self.settings.api_base}/v1/images/generations",
                json_body=payload,
            )
            source_url = data["data"][0]["url"]
            if not source_url:
                raise AgnesError("Image response did not include data[0].url")
            self.download(source_url, output_path)
            result = {
                "source_url": source_url,
                "local_path": str(output_path),
                "sha256": sha256_file(output_path),
                "model": "agnes-image-2.1-flash",
            }
            if self.state:
                self.state.upsert(
                    fingerprint,
                    "image",
                    "completed",
                    payload=payload,
                    result=result,
                )
            return result
        except Exception as exc:
            if self.state:
                self.state.upsert(
                    fingerprint,
                    "image",
                    "failed",
                    payload=payload,
                    error=str(exc),
                )
            raise

    def create_video_task(
        self,
        *,
        prompt: str,
        image_url: str | None,
        seed: int,
        duration_s: float = 5.0,
        negative_prompt: str | None = None,
    ) -> tuple[str, str, dict[str, Any]]:
        frame_count = {
            3: 81,
            5: 121,
            10: 241,
            18: 441,
        }.get(round(duration_s), 121)
        payload: dict[str, Any] = {
            "model": "agnes-video-v2.0",
            "prompt": prompt,
            "width": 720,
            "height": 1280,
            "num_frames": frame_count,
            "frame_rate": 24,
            "seed": seed,
        }
        if image_url:
            payload["image"] = image_url
        if negative_prompt:
            payload["negative_prompt"] = negative_prompt
        fingerprint = request_fingerprint("video", payload)
        if self.state:
            cached = self.state.get(fingerprint)
            if cached and cached["status"] == "completed":
                return (
                    fingerprint,
                    str(cached.get("external_id") or ""),
                    cached["result"],
                )
            if cached and cached["status"] in {
                "queued",
                "in_progress",
                "submitted",
            }:
                return fingerprint, str(cached["external_id"]), {}
        data = self._request(
            "POST",
            f"{self.settings.api_base}/v1/videos",
            json_body=payload,
        )
        video_id = str(data.get("video_id") or data.get("id") or data.get("task_id"))
        if not video_id:
            raise AgnesError(f"Video response did not include an id: {data}")
        if self.state:
            self.state.upsert(
                fingerprint,
                "video",
                str(data.get("status") or "queued"),
                payload=payload,
                external_id=video_id,
                result=data,
            )
        return fingerprint, video_id, data

    def poll_video(
        self,
        *,
        fingerprint: str,
        video_id: str,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        deadline = time.monotonic() + self.settings.video_timeout_s
        last_status = "queued"
        while time.monotonic() < deadline:
            data = self._request(
                "GET",
                f"{self.settings.api_base}/agnesapi?video_id={video_id}",
                attempts=3,
            )
            last_status = str(data.get("status") or "unknown")
            if self.state:
                self.state.upsert(
                    fingerprint,
                    "video",
                    last_status,
                    payload=payload or {},
                    external_id=video_id,
                    result=data,
                )
            if last_status == "completed":
                return data
            if last_status == "failed":
                raise AgnesError(f"Video task failed: {data.get('error')}")
            time.sleep(self.settings.poll_interval_s)
        raise AgnesError(
            f"Video task timed out after {self.settings.video_timeout_s}s; "
            f"last status={last_status}, video_id={video_id}"
        )

    def download(
        self,
        url: str,
        output_path: Path,
        *,
        attempts: int = 5,
    ) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        partial = output_path.with_suffix(output_path.suffix + ".part")
        last_error: Exception | None = None
        api_host = urlparse(self.settings.api_base).netloc
        download_host = urlparse(url).netloc
        external_client: httpx.Client | None = None
        client = self.client
        if download_host and download_host != api_host:
            external_client = httpx.Client(
                timeout=httpx.Timeout(self.settings.request_timeout_s),
                headers={"User-Agent": "manju-mvp/0.1.0"},
                follow_redirects=True,
            )
            client = external_client
        try:
            for attempt in range(attempts):
                try:
                    with client.stream("GET", url) as response:
                        response.raise_for_status()
                        with partial.open("wb") as handle:
                            for chunk in response.iter_bytes(1024 * 1024):
                                handle.write(chunk)
                    if partial.stat().st_size == 0:
                        raise AgnesError(f"Downloaded an empty file: {url}")
                    partial.replace(output_path)
                    return
                except (httpx.HTTPError, OSError) as exc:
                    last_error = exc
                    partial.unlink(missing_ok=True)
                    if attempt < attempts - 1:
                        time.sleep(
                            min(20.0, 2.0**attempt + random.random())
                        )
        finally:
            if external_client is not None:
                external_client.close()
        raise AgnesError(f"Download failed after {attempts} attempts: {last_error}")
