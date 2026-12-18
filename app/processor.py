import subprocess, uuid, json, shutil
from pathlib import Path
from .config import CLIP_DIR
from .detector import detect_highlights

def duration_seconds(path):
    cmd = ["ffprobe","-v","error","-show_entries","format=duration",
           "-of","default=noprint_wrappers=1:nokey=1",str(path)]
    out = subprocess.check_output(cmd, text=True).strip()
    return max(0, float(out))

def make_clip(src, start, end, output):
    length = max(3, end-start)
    # Scale/crop to vertical 1080x1920. Audio is retained.
    vf = ("scale=1080:1920:force_original_aspect_ratio=increase,"
          "crop=1080:1920,setsar=1")
    cmd = ["ffmpeg","-y","-ss",str(max(0,start)),"-i",str(src),
           "-t",str(length),"-vf",vf,"-c:v","libx264","-preset","veryfast",
           "-crf","23","-c:a","aac","-b:a","128k","-movflags","+faststart",str(output)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

def process_video(src, game):
    dur = duration_seconds(src)
    events = detect_highlights(src, game)
    # For each event, include context before/after. If no event is detected,
    # create a clearly labelled fallback sample from the opening segment.
    windows = []
    for e in events:
        start = max(0, e["time"] - 8)
        end = min(dur, e["time"] + 12)
        if end-start >= 3:
            windows.append((start,end,e))
    if not windows and dur > 0:
        windows = [(0, min(30,dur), {
            "time": 0, "type": "fallback_sample", "confidence": 0.0,
            "evidence": "No automatic event detected; sample only, not an AI highlight"
        })]
    # Merge overlapping windows.
    merged = []
    for s,e,meta in sorted(windows, key=lambda x:x[0]):
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1],e)
            merged[-1][2].append(meta)
        else:
            merged.append([s,e,[meta]])
    results=[]
    for i,(s,e,metas) in enumerate(merged[:20],1):
        out = CLIP_DIR / f"{uuid.uuid4().hex}.mp4"
        make_clip(src,s,e,out)
        results.append({
            "file": out.name, "start": round(s,2), "end": round(e,2),
            "events": metas, "review_required": True
        })
    return {"duration":round(dur,2),"events":events,"clips":results}
