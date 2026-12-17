"""Crisp inline SVG icons (Lucide-style) for UI components."""


def svg_icon(name: str, size: int = 18, color: str = "currentColor", stroke_width: float = 2.0) -> str:
    """Return an inline Lucide-style SVG icon string."""
    paths = {
        "target": (
            '<circle cx="12" cy="12" r="10"/>'
            '<circle cx="12" cy="12" r="6"/>'
            '<circle cx="12" cy="12" r="2"/>'
        ),
        "sparkles": (
            '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>'
            '<path d="M20 3v4"/><path d="M22 5h-4"/>'
        ),
        "compass": (
            '<circle cx="12" cy="12" r="10"/>'
            '<polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>'
        ),
        "layers": (
            '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/>'
            '<path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/>'
            '<path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>'
        ),
        "check-circle": (
            '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>'
            '<path d="m9 11 3 3L22 4"/>'
        ),
        "circle-dashed": (
            '<path d="M10.1 2.182a10 10 0 0 1 3.8 0"/>'
            '<path d="M13.9 21.818a10 10 0 0 1-3.8 0"/>'
            '<path d="M17.609 3.721a10 10 0 0 1 2.69 2.7"/>'
            '<path d="M2.182 13.9a10 10 0 0 1 0-3.8"/>'
            '<path d="M20.279 17.609a10 10 0 0 1-2.7 2.69"/>'
            '<path d="M21.818 10.1a10 10 0 0 1 0 3.8"/>'
            '<path d="M3.721 6.391a10 10 0 0 1 2.7-2.69"/>'
            '<path d="M6.391 20.279a10 10 0 0 1-2.69-2.7"/>'
        ),
        "clock": (
            '<circle cx="12" cy="12" r="10"/>'
            '<polyline points="12 6 12 12 16 14"/>'
        ),
        "trending-up": (
            '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/>'
            '<polyline points="16 7 22 7 22 13"/>'
        ),
        "git-compare": (
            '<circle cx="18" cy="18" r="3"/>'
            '<circle cx="6" cy="6" r="3"/>'
            '<path d="M13 6h3a2 2 0 0 1 2 2v7"/>'
            '<path d="M11 18H8a2 2 0 0 1-2-2V9"/>'
        ),
        "user": (
            '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/>'
            '<circle cx="12" cy="7" r="4"/>'
        ),
        "users": (
            '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>'
            '<circle cx="9" cy="7" r="4"/>'
            '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/>'
            '<path d="M16 3.13a4 4 0 0 1 0 7.75"/>'
        ),
        "award": (
            '<path d="m15.477 12.89 1.515 8.526a.5.5 0 0 1-.81.47l-3.58-2.687a1 1 0 0 0-1.197 0l-3.586 2.686a.5.5 0 0 1-.81-.469l1.514-8.526"/>'
            '<circle cx="12" cy="8" r="6"/>'
        ),
        "book-open": (
            '<path d="M12 7v14"/>'
            '<path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>'
        ),
        "sun": (
            '<circle cx="12" cy="12" r="4"/>'
            '<path d="M12 2v2"/><path d="M12 20v2"/>'
            '<path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/>'
            '<path d="M2 12h2"/><path d="M20 12h2"/>'
            '<path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>'
        ),
        "moon": '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
        "search": (
            '<circle cx="11" cy="11" r="8"/>'
            '<path d="m21 21-4.3-4.3"/>'
        ),
        "arrow-right": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
        "rocket": (
            '<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/>'
            '<path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/>'
            '<path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/>'
            '<path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/>'
        ),
        "bar-chart": (
            '<line x1="12" x2="12" y1="20" y2="10"/>'
            '<line x1="18" x2="18" y1="20" y2="4"/>'
            '<line x1="6" x2="6" y1="20" y2="16"/>'
        ),
    }
    inner = paths.get(name, paths["target"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" '
        f'stroke-width="{stroke_width}" stroke-linecap="round" stroke-linejoin="round" '
        f'style="display:inline-block;vertical-align:middle;flex-shrink:0;">{inner}</svg>'
    )
