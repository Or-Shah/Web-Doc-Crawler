from uuid import uuid4

MIME_TYPES = {
  "text/html": ".html",
  "text/plain": ".txt",
  "text/css": ".css",
  "text/csv": ".csv",
  "text/xml": ".xml",
  "text/javascript": ".js",

  "application/javascript": ".js",
  "application/json": ".json",
  "application/ld+json": ".jsonld",
  "application/xml": ".xml",
  "application/xhtml+xml": ".xhtml",
  "application/wasm": ".wasm",

  "image/jpeg": ".jpg",
  "image/png": ".png",
  "image/gif": ".gif",
  "image/webp": ".webp",
  "image/svg+xml": ".svg",
  "image/avif": ".avif",
  "image/bmp": ".bmp",
  "image/tiff": ".tiff",
  "image/x-icon": ".ico",
  "image/vnd.microsoft.icon": ".ico",
  "image/heic": ".heic",
  "image/heif": ".heif",

  "font/woff": ".woff",
  "font/woff2": ".woff2",
  "application/font-woff": ".woff",
  "application/font-woff2": ".woff2",
  "application/vnd.ms-fontobject": ".eot",
  "font/ttf": ".ttf",
  "font/otf": ".otf",

  "application/pdf": ".pdf",
  "application/rtf": ".rtf",
  "application/msword": ".doc",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
  "application/vnd.ms-excel": ".xls",
  "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
  "application/vnd.ms-powerpoint": ".ppt",
  "application/vnd.openxmlformats-officedocument.presentationml.presentation": ".pptx",

  "application/zip": ".zip",
  "application/gzip": ".gz",
  "application/x-gzip": ".gz",
  "application/x-tar": ".tar",
  "application/x-7z-compressed": ".7z",
  "application/x-rar-compressed": ".rar",
  "application/x-bzip2": ".bz2",
  "application/x-xz": ".xz",
  "application/zstd": ".zst",
  "application/x-brotli": ".br",

  "audio/mpeg": ".mp3",
  "audio/mp4": ".m4a",
  "audio/ogg": ".ogg",
  "audio/wav": ".wav",
  "audio/webm": ".weba",
  "audio/flac": ".flac",
  "audio/aac": ".aac",
  "audio/x-wav": ".wav",

  "video/mp4": ".mp4",
  "video/webm": ".webm",
  "video/ogg": ".ogv",
  "video/mpeg": ".mpeg",
  "video/quicktime": ".mov",
  "video/x-msvideo": ".avi",
  "video/x-matroska": ".mkv",

  "application/octet-stream": ".bin",
  "application/x-binary": ".bin",

  "application/manifest+json": ".webmanifest",
  "application/rss+xml": ".xml",
  "application/atom+xml": ".xml",
  "application/vnd.apple.mpegurl": ".m3u8",
  "application/dash+xml": ".mpd",
  "application/sql": ".sql",
  "application/xslt+xml": ".xslt",
  "application/epub+zip": ".epub",

  "application/x-ndjson": ".ndjson",
  "application/graphql": ".graphql",
  "application/problem+json": ".json",
  "application/vnd.api+json": ".json"
}


def get_filename(response):
    mime = response.headers.get("Content-Type", "")
    mime = mime.split(";", 1)[0].strip().lower()

    extension = MIME_TYPES.get(mime, ".bin")

    return f"{uuid4().hex}{extension}"
