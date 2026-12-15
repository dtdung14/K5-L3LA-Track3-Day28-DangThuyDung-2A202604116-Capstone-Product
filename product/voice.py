"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# Từ đệm được bỏ qua GIỮA các chữ số. "không" KHÔNG nằm ở đây: trong mã đơn nó là số 0,
# và luôn được xét là chữ số trước.
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN = re.compile(r"đê\s+hát")
_TOKEN = re.compile(r"[^\s,.!?…]+")


def _spoken_candidates(transcript: str) -> list[tuple[int, str | None, str]]:
    """Mỗi lần nói "đê hát ..." -> (vị trí, mã hoặc None nếu không đủ 3 chữ số, đoạn bằng chứng)."""
    low = transcript.lower()
    out = []
    for m in _SPOKEN.finditer(low):
        digits: list[str] = []
        end = m.end()
        for tok in _TOKEN.finditer(low, m.end()):
            word = tok.group(0)
            if word in WORD2DIGIT:              # chữ số được xét TRƯỚC từ đệm
                digits.append(WORD2DIGIT[word])
                end = tok.end()
                if len(digits) == 3:
                    break
            elif word in FILLERS:
                continue
            else:
                break
        oid = "DH-" + "".join(digits) if len(digits) == 3 else None   # đọc dở: không tự điền
        out.append((m.start(), oid, transcript[m.start():end]))
    return out


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md).

    Nếu khách nhắc nhiều mã (tự sửa "à nhầm, đơn ... mới đúng"), mã nói SAU CÙNG là mã khách muốn nói.
    Lần nhắc sau cùng mà đọc dở (thiếu chữ số) thì hỏi lại, không đoán.
    """
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    cands = [(m.start(), f"DH-{m.group(2)}", m.group(0), 0.95) for m in _WRITTEN.finditer(transcript)]
    cands += [(pos, oid, ev, 0.8) for pos, oid, ev in _spoken_candidates(transcript)]
    if not cands:
        return out
    _, oid, evidence, conf = max(cands, key=lambda c: c[0])
    if oid is None:
        return out
    out.update(order_id=oid, confidence=conf, evidence=evidence, ask_back=False)
    return out
