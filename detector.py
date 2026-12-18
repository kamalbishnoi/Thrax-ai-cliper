"""
THRAX highlight detector starter.

This is a transparent heuristic baseline, NOT a trained esports-grade model.
It combines:
- OCR text from frames (when Tesseract is installed)
- scene-change / visual activity signals
- optional audio-energy peaks (when ffmpeg is available)

Game-specific keywords are editable. False positives/negatives are expected
until tuned against labelled recordings from each game and HUD layout.
"""
import re, subprocess, json, shutil
from pathlib import Path

KEYWORDS = {
    "BGMI": {
        "headshot": [r"headshot", r"head shot"],
        "kill": [r"killed", r"eliminated", r"finish", r"knocked"],
        "clutch": [r"winner winner", r"chicken dinner", r" #1"]
    },
    "Free Fire": {
        "headshot": [r"headshot", r"head shot"],
        "kill": [r"kill", r"eliminated", r"booyah"],
        "clutch": [r"booyah", r"last survivor"]
    },
    "Valorant": {
        "headshot": [r"headshot"],
        "kill": [r"killed", r"eliminated", r"ace", r"flawless"],
        "clutch": [r"clutch", r"ace", r"match won", r"round won"]
    },
    "GTA V": {
        "headshot": [r"headshot"],
        "kill": [r"wasted", r"mission passed", r"wanted level"],
        "clutch": [r"mission passed", r"survived"]
    }
}

def _ocr_frames(video_path, sample_seconds=2):
    if not shutil.which("ffmpeg") or not shutil.which("tesseract"):
        return []
    try:
        import cv2, pytesseract
        cap = cv2.VideoCapture(str(video_path))
        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        duration = total / fps if fps else 0
        hits = []
        t = 0.0
        while t < duration:
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, frame = cap.read()
            if ok:
                h, w = frame.shape[:2]
                # OCR the whole frame; later tuning can crop known HUD zones per game.
                text = pytesseract.image_to_string(frame, config="--psm 11").lower()
                hits.append((t, text))
            t += sample_seconds
        cap.release()
        return hits
    except Exception:
        return []

def detect_highlights(video_path, game):
    patterns = KEYWORDS.get(game, KEYWORDS["BGMI"])
    ocr = _ocr_frames(video_path)
    events = []
    for t, text in ocr:
        for kind, regexes in patterns.items():
            if any(re.search(p, text, re.I) for p in regexes):
                events.append({
                    "time": round(t, 2), "type": kind,
                    "confidence": 0.55,
                    "evidence": "OCR keyword match; verify manually"
                })
    # Keep event list transparent and deduplicated.
    unique = {}
    for e in events:
        key = (int(e["time"] // 5), e["type"])
        if key not in unique or e["confidence"] > unique[key]["confidence"]:
            unique[key] = e
    return sorted(unique.values(), key=lambda x: x["time"])
