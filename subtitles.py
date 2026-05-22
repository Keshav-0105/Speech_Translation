import json
import csv
import io
from typing import List, Dict, Any

def format_timestamp(seconds: float) -> str:
    """Converts a float number of seconds to SRT timestamp format (HH:MM:SS,mmm)"""
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    # Safety boundary checks
    if millis >= 1000:
        millis = 999
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"

def generate_srt(segments: List[Dict[str, Any]], text_key: str = "text") -> str:
    """
    Generates an SRT subtitle file content from segments.
    Each segment should contain: 'start' (float), 'end' (float), and text_key (str).
    """
    srt_lines = []
    for idx, seg in enumerate(segments, start=1):
        start_time = format_timestamp(seg.get("start", 0.0))
        end_time = format_timestamp(seg.get("end", seg.get("start", 0.0) + 2.0))
        text = seg.get(text_key, "").strip()
        
        srt_lines.append(f"{idx}")
        srt_lines.append(f"{start_time} --> {end_time}")
        srt_lines.append(f"{text}")
        srt_lines.append("")  # Empty line separator
        
    return "\n".join(srt_lines)

def generate_txt(segments: List[Dict[str, Any]], show_timestamps: bool = True, translate_key: str = None) -> str:
    """
    Generates clean readable transcript lines.
    If translate_key is provided, prints side-by-side or stacked translations.
    """
    txt_lines = []
    for seg in segments:
        start_s = seg.get("start", 0.0)
        end_s = seg.get("end", 0.0)
        
        timestamp_prefix = f"[{format_timestamp(start_s).split(',')[0]} -> {format_timestamp(end_s).split(',')[0]}] " if show_timestamps else ""
        source_text = seg.get("text", "").strip()
        
        if translate_key and translate_key in seg:
            translation = seg.get(translate_key, "").strip()
            txt_lines.append(f"{timestamp_prefix}Source: {source_text}")
            txt_lines.append(f"{timestamp_prefix}Translated: {translation}")
            txt_lines.append("-" * 40)
        else:
            txt_lines.append(f"{timestamp_prefix}{source_text}")
            
    return "\n".join(txt_lines)

def generate_csv(segments: List[Dict[str, Any]], translate_key: str = None) -> str:
    """Generates a CSV string representation of the segments."""
    output = io.StringIO()
    writer = csv.writer(output)
    
    headers = ["Segment Index", "Start (s)", "End (s)", "Source Text"]
    if translate_key:
        headers.append("Translated Text")
        
    writer.writerow(headers)
    
    for idx, seg in enumerate(segments, start=1):
        row = [
            idx,
            round(seg.get("start", 0.0), 3),
            round(seg.get("end", 0.0), 3),
            seg.get("text", "").strip()
        ]
        if translate_key:
            row.append(seg.get(translate_key, "").strip())
        writer.writerow(row)
        
    return output.getvalue()

def generate_json(segments: List[Dict[str, Any]], metadata: Dict[str, Any] = None) -> str:
    """Generates a structured JSON dump of segments and metadata."""
    payload = {
        "metadata": metadata or {},
        "segments": segments
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)
