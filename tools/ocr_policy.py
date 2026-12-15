#!/usr/bin/env python3
"""OCR解析分级、CPU回退策略及文本覆盖率筛查。通过筛查不代表原书覆盖或出版验收。"""
import re

IMAGE = re.compile(r"!\[[^\]]*\]\([^)]+\)")


def coverage_stats(markdown, page_count):
    if not isinstance(page_count, int) or page_count < 1:
        raise ValueError("source PDF must have at least one page")
    # Image links alone do not demonstrate that page text was recognized.
    without_image_links = IMAGE.sub("", markdown or "")
    visible = sum(not char.isspace() for char in without_image_links)
    minimum = max(300, 30 * page_count)
    return {
        "nonwhitespace_characters_excluding_image_links": visible,
        "minimum_candidate_characters": minimum,
        "characters_per_original_page": round(visible / page_count, 2),
        "passes_minimum_density_screen": visible >= minimum,
        "warning": (
            "A passing density screen does not prove page, formula, diagram "
            "or question coverage; compare every original page manually."
        )
    }

# MinerU 4.x CPU 优先解析策略
PUBLISHABLE_TIERS = frozenset({"basic", "standard"})


def attempts(scanned, enable_standard=False):
    """Return (tier, OCR mode, seconds) in cost-aware priority order."""
    choices = []
    if enable_standard:
        # Reserve time for model setup and the following fallback on a
        # 120-minute GitHub-hosted runner; never budget >120 minutes of parse.
        choices.append(("standard", "ocr" if scanned else None, 2400))
        choices.append(("basic", "ocr" if scanned else None, 2700))
        choices.append(("flash", "ocr" if scanned else "txt", 600))
        return choices
    choices.append(("basic", "ocr" if scanned else None, 3600))
    choices.append(("flash", "ocr" if scanned else "txt", 900))
    return choices


def is_publishable_tier(tier):
    """Tier alone is necessary but never sufficient for publication."""
    return tier in PUBLISHABLE_TIERS
