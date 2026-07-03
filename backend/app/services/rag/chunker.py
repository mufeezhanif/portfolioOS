import hashlib
import re

import tiktoken

ENC = tiktoken.get_encoding("cl100k_base")
MAX_TOKENS = 512
OVERLAP = 64


def count_tokens(text: str) -> int:
    return len(ENC.encode(text))


def _split_by_headings(markdown: str) -> list[tuple[str, str]]:
    parts: list[tuple[str, str]] = []
    current_heading = ""
    current_body: list[str] = []
    for line in markdown.splitlines():
        if re.match(r"^#{1,6}\s", line):
            if current_body:
                parts.append((current_heading, "\n".join(current_body).strip()))
            current_heading = line.lstrip("#").strip()
            current_body = []
        else:
            current_body.append(line)
    if current_body:
        parts.append((current_heading, "\n".join(current_body).strip()))
    if not parts and markdown.strip():
        parts.append(("", markdown.strip()))
    return parts


def chunk_markdown(
    markdown: str,
    *,
    source_type: str,
    source_id: str,
    project_id: str | None = None,
    heading_prefix: str = "",
) -> list[dict]:
    chunks: list[dict] = []
    for heading, body in _split_by_headings(markdown):
        if not body:
            continue
        full_heading = f"{heading_prefix} > {heading}".strip(" >") if heading else heading_prefix
        tokens = count_tokens(body)
        if tokens <= MAX_TOKENS:
            content_hash = hashlib.sha256(body.encode()).hexdigest()
            chunks.append(
                {
                    "content": body,
                    "heading": full_heading or None,
                    "token_count": tokens,
                    "content_hash": content_hash,
                    "source_type": source_type,
                    "source_id": source_id,
                    "project_id": project_id,
                }
            )
        else:
            words = body.split()
            window: list[str] = []
            window_tokens = 0
            for word in words:
                wt = count_tokens(word + " ")
                if window_tokens + wt > MAX_TOKENS and window:
                    text = " ".join(window)
                    content_hash = hashlib.sha256(text.encode()).hexdigest()
                    chunks.append(
                        {
                            "content": text,
                            "heading": full_heading or None,
                            "token_count": count_tokens(text),
                            "content_hash": content_hash,
                            "source_type": source_type,
                            "source_id": source_id,
                            "project_id": project_id,
                        }
                    )
                    overlap_words = window[-OVERLAP:] if len(window) > OVERLAP else window
                    window = overlap_words + [word]
                    window_tokens = count_tokens(" ".join(window))
                else:
                    window.append(word)
                    window_tokens += wt
            if window:
                text = " ".join(window)
                content_hash = hashlib.sha256(text.encode()).hexdigest()
                chunks.append(
                    {
                        "content": text,
                        "heading": full_heading or None,
                        "token_count": count_tokens(text),
                        "content_hash": content_hash,
                        "source_type": source_type,
                        "source_id": source_id,
                        "project_id": project_id,
                    }
                )
    return chunks
