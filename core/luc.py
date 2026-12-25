"""
LUC — Универсальный код языка (Language Universal Code).

Два представления:
  1. luc_hash()   — SHA-256 отпечаток (64 hex) всего языка: уникальный
                    идентификатор/контрольная сумма (необратимый).
  2. luc_encode() / luc_decode() — обратимый компактный hex-код, в который
                    закодированы ВСЕ параметры всех разделов + лейпциг-словарь
                    (корни). Позволяет поделиться языком одной строкой.
"""
from __future__ import annotations
import json
import hashlib
import zlib

from core.model import Language


def _canonical(lang: Language) -> dict:
    return lang.to_dict()


def _dumps(lang: Language) -> bytes:
    return json.dumps(
        _canonical(lang), ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def luc_hash(lang: Language) -> str:
    """SHA-256 языка (64 hex) — уникальный отпечаток."""
    return hashlib.sha256(_dumps(lang)).hexdigest()


def luc_encode(lang: Language) -> str:
    """Обратимый hex-код всего языка (zlib + json)."""
    return zlib.compress(_dumps(lang), 9).hex()


def luc_decode(code: str) -> Language:
    """Восстанавливает язык из hex-кода (результат luc_encode)."""
    raw = zlib.decompress(bytes.fromhex(code.strip())).decode("utf-8")
    return Language.from_dict(json.loads(raw))
