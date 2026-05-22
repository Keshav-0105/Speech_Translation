import re
import wave
import numpy as np
from typing import Dict, Any, List, Tuple

# Common stop words for filtering in keyword extraction
STOPWORDS = {
    'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', "you're", "you've", "you'll", "you'd",
    'your', 'yours', 'yourself', 'yourselves', 'he', 'him', 'his', 'himself', 'she', "she's", 'her', 'hers',
    'herself', 'it', "it's", 'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which',
    'who', 'whom', 'this', 'that', "that'll", 'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be', 'been',
    'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing', 'a', 'an', 'the', 'and', 'but', 'if',
    'or', 'because', 'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against', 'between',
    'into', 'through', 'during', 'before', 'after', 'above', 'below', 'to', 'from', 'up', 'down', 'in', 'out',
    'on', 'off', 'over', 'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why',
    'how', 'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not',
    'only', 'own', 'same', 'so', 'than', 'too', 'very', 's', 't', 'can', 'will', 'just', 'don', "don't", 'should',
    "should've", 'now', 'd', 'll', 'm', 'o', 're', 've', 'y', 'ain', 'aren', "aren't", 'couldn', "couldn't",
    'didn', "didn't", 'doesn', "doesn't", 'hadn', "hadn't", 'hasn', "hasn't", 'haven', "haven't", 'isn', "isn't",
    'ma', 'mightn', "mightn't", 'mustn', "mustn't", 'needn', "needn't", 'shan', "shan't", 'shouldn', "shouldn't",
    'wasn', "wasn't", 'weren', "weren't", 'won', "won't", 'wouldn', "wouldn't"
}

def analyze_sentiment(text: str) -> Dict[str, Any]:
    """
    Analyzes sentiment of the text using TextBlob.
    Falls back to custom dictionary-based scoring if TextBlob is not fully loaded.
    """
    if not text or not text.strip():
        return {"sentiment": "Neutral", "polarity": 0.0, "color": "neutral", "indicator": "sentiment-neutral"}

    try:
        from textblob import TextBlob
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
    except Exception:
        # Robust rule-based sentiment fallback
        positive_words = {'good', 'great', 'awesome', 'amazing', 'happy', 'love', 'wonderful', 'excellent', 'pleasant', 'positive', 'nice', 'glad'}
        negative_words = {'bad', 'worst', 'terrible', 'sad', 'hate', 'angry', 'unpleasant', 'negative', 'poor', 'awful', 'pain', 'sorry', 'difficult'}
        
        words = re.findall(r'\b\w+\b', text.lower())
        pos_count = sum(1 for w in words if w in positive_words)
        neg_count = sum(1 for w in words if w in negative_words)
        
        total = pos_count + neg_count
        polarity = (pos_count - neg_count) / total if total > 0 else 0.0

    # Classify based on polarity value
    if polarity > 0.15:
        return {"sentiment": "Positive / Optimistic", "polarity": round(polarity, 2), "color": "happy", "indicator": "sentiment-happy"}
    elif polarity < -0.15:
        return {"sentiment": "Negative / Critical", "polarity": round(polarity, 2), "color": "angry", "indicator": "sentiment-angry"}
    else:
        return {"sentiment": "Neutral", "polarity": round(polarity, 2), "color": "neutral", "indicator": "sentiment-neutral"}

def calculate_wpm(word_count: int, duration_seconds: float) -> Tuple[int, str]:
    """Calculates Speaking Speed in Words Per Minute (WPM) and classifies pacing."""
    if duration_seconds <= 0:
        return 0, "N/A"
    
    wpm = int((word_count / duration_seconds) * 60)
    
    # Standard speech rates:
    if wpm < 110:
        pacing = "Slow / Deliberate"
    elif 110 <= wpm <= 160:
        pacing = "Normal / Conversational"
    else:
        pacing = "Fast / Energetic"
        
    return wpm, pacing

def extract_keywords(text: str, top_n: int = 8) -> List[Tuple[str, int]]:
    """Extracts top N keywords by frequency, ignoring standard stop words."""
    if not text:
        return []
        
    # Clean text and tokenize
    words = re.findall(r'\b\w{3,}\b', text.lower())
    filtered_words = [w for w in words if w not in STOPWORDS and not w.isdigit()]
    
    frequencies = {}
    for w in filtered_words:
        frequencies[w] = frequencies.get(w, 0) + 1
        
    # Sort and return top N
    sorted_keywords = sorted(frequencies.items(), key=lambda x: x[1], reverse=True)
    return sorted_keywords[:top_n]

def analyze_audio_emotion(file_path: str) -> Dict[str, Any]:
    """
    Performs physical DSP audio analysis on WAV files using wave and numpy.
    Classifies the vocal emotional tone based on:
    - Root Mean Square (RMS) energy: Volume / Intensity
    - RMS variance: Dynamic range / Expressiveness
    - Zero Crossing Rate (ZCR): Proxy for pitch/frequency/excitement
    """
    try:
        with wave.open(file_path, 'rb') as wav_file:
            num_channels = wav_file.getnchannels()
            sample_width = wav_file.getsampwidth()
            frame_rate = wav_file.getframerate()
            num_frames = wav_file.getnframes()
            
            duration = num_frames / float(frame_rate)
            if num_frames == 0:
                raise ValueError("Empty audio file")
                
            # Read binary audio frames
            raw_data = wav_file.readframes(num_frames)
            
            # Convert binary data to numpy arrays based on sample width
            if sample_width == 1:
                dtype = np.uint8
                offset = 128  # Unsigned 8-bit offset
            elif sample_width == 2:
                dtype = np.int16
                offset = 0
            else:
                dtype = np.int32
                offset = 0
                
            audio_signal = np.frombuffer(raw_data, dtype=dtype).astype(np.float64) - offset
            
            # If multi-channel, merge to mono
            if num_channels > 1:
                audio_signal = audio_signal.reshape(-1, num_channels).mean(axis=1)
                
            # DSP calculation:
            # 1. RMS (Root Mean Square) Energy - measures signal amplitude/volume
            rms_total = np.sqrt(np.mean(audio_signal**2)) if len(audio_signal) > 0 else 0.0
            
            # 2. Divide into frames of 50ms to measure variance
            frame_size = int(frame_rate * 0.05)
            if frame_size > 0 and len(audio_signal) > frame_size:
                num_sub_frames = len(audio_signal) // frame_size
                frames = audio_signal[:num_sub_frames * frame_size].reshape(num_sub_frames, frame_size)
                rms_frames = np.sqrt(np.mean(frames**2, axis=1))
                rms_variance = np.var(rms_frames)
            else:
                rms_variance = 0.0
                
            # 3. Zero Crossing Rate (ZCR) - how often sample sign changes (proxy for vocal excitement/pitch)
            zero_crossings = np.nonzero(np.diff(np.sign(audio_signal)))[0]
            zcr = len(zero_crossings) / duration if duration > 0 else 0.0
            
            # Normalize signals relative to baseline values to extract characteristics
            # (baseline derived from typical speech samples)
            norm_rms = min(rms_total / 2000.0, 1.5)  # Scale relative to normal speech
            norm_zcr = min(zcr / 3000.0, 1.5)
            norm_var = min(rms_variance / 1e6, 1.5)
            
            # Physical rule-based classification based on speech acoustic profiles:
            # - Happy: Moderate-high volume, high dynamic variance, high pitch variation (ZCR)
            # - Angry / Energetic: High volume, high dynamic variance, moderate-high ZCR
            # - Sad / Monotone: Low volume, low variance, low-moderate ZCR
            # - Calm / Neutral: Moderate volume, stable energy, moderate ZCR
            
            score = (norm_rms * 0.4) + (norm_var * 0.3) + (norm_zcr * 0.3)
            
            if norm_rms > 0.8 and norm_var > 0.6:
                if norm_zcr > 0.8:
                    emotion = "Energetic / Passionate"
                    color = "happy"
                    indicator = "sentiment-happy"
                    description = "Strong vocal energy and dynamic fluctuations, indicating excitement or high interest."
                else:
                    emotion = "Angry / Assertive"
                    color = "angry"
                    indicator = "sentiment-angry"
                    description = "High vocal intensity with concentrated frequency bands, representing strong emphasis or frustration."
            elif norm_rms < 0.25 and norm_var < 0.15:
                emotion = "Sad / Soft-Spoken"
                color = "sad"
                indicator = "sentiment-sad"
                description = "Low acoustic volume and uniform pace, showing quiet, reflective, or downcast emotions."
            elif 0.25 <= norm_rms <= 0.65 and norm_var < 0.35:
                emotion = "Calm / Conversational"
                color = "happy"
                indicator = "sentiment-happy"
                description = "Relaxed tone, stable speech energy, indicating clear, confident communication."
            else:
                emotion = "Neutral / Balanced"
                color = "neutral"
                indicator = "sentiment-neutral"
                description = "Default speaking voice, representing standard conversational exchange."
                
            return {
                "status": "success",
                "emotion": emotion,
                "intensity": round(rms_total, 1),
                "pitch_score": round(zcr, 1),
                "energy_variance": round(rms_variance, 1),
                "color": color,
                "indicator": indicator,
                "description": description,
                "duration": round(duration, 2)
            }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "emotion": "Neutral / Speech Undetected",
            "intensity": 0,
            "pitch_score": 0,
            "energy_variance": 0,
            "color": "neutral",
            "indicator": "sentiment-neutral",
            "description": f"Unable to analyze audio signal. Processing standard waveform fallback. Detail: {str(e)}",
            "duration": 0.0
        }
