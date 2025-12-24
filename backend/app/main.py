import os
import uuid
import numpy as np
import librosa
import soundfile as sf
from sklearn.preprocessing import StandardScaler
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
from scipy.spatial.distance import cosine

class PitchTuneProfiler:
    def __init__(self, sampling_rate=44100):
        self.sr = sampling_rate
        self.scaler = StandardScaler()

    def extract_vocal_dna(self, audio_path):
        y, sr = librosa.load(audio_path, sr=self.sr)
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=40)
        chroma = librosa.feature.chroma_stft(y=y, sr=sr)
        spectral_contrast = librosa.feature.spectral_contrast(y=y, sr=sr)
        tonnetz = librosa.feature.tonnetz(y=y, sr=sr)
        dna_vector = np.concatenate([
            np.mean(mfccs, axis=1),
            np.mean(chroma, axis=1),
            np.mean(spectral_contrast, axis=1),
            np.mean(tonnetz, axis=1)
        ])
        return dna_vector

    def get_visualization_metrics(self, audio_path):
        y, sr = librosa.load(audio_path, sr=self.sr)
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
        pitch_flow = []
        for t in range(pitches.shape[1]):
            index = magnitudes[:, t].argmax()
            pitch = pitches[index, t]
            if pitch > 0:
                pitch_flow.append(float(pitch))
        S = np.abs(librosa.stft(y))
        return {
            "harmonic_density": float(np.mean(librosa.effects.harmonic(y))),
            "spectral_centroid": librosa.feature.spectral_centroid(y=y, sr=sr).tolist(),
            "pitch_trajectory": pitch_flow,
            "energy_map": librosa.feature.rms(y=y).tolist()
        }

    def identify_speaker(self, input_audio, database_profiles):
        input_dna = self.extract_vocal_dna(input_audio)
        scores = {}
        for user_id, profile_dna in database_profiles.items():
            dist = np.linalg.norm(input_dna - profile_dna)
            confidence = 1 / (1 + dist)
            scores[user_id] = confidence
        return max(scores, key=scores.get), scores

app = FastAPI()
profiler = PitchTuneProfiler()
BASE = os.path.dirname(__file__)
UPLOAD_DIR = os.path.join(BASE, '..', 'uploads')
PROFILE_DIR = os.path.join(BASE, '..', 'profiles')
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(PROFILE_DIR, exist_ok=True)

def load_profiles():
    profiles = {}
    for fname in os.listdir(PROFILE_DIR):
        if fname.endswith('.npy'):
            user_id = fname[:-4]
            path = os.path.join(PROFILE_DIR, fname)
            profiles[user_id] = np.load(path)
    return profiles

@app.post('/profiles')
async def create_profile(user_id: str = Form(...), audio: UploadFile = File(...)):
    uid = str(user_id)
    temp_name = str(uuid.uuid4()) + '_' + audio.filename
    dest = os.path.join(UPLOAD_DIR, temp_name)
    content = await audio.read()
    with open(dest, 'wb') as f:
        f.write(content)
    dna = profiler.extract_vocal_dna(dest)
    np.save(os.path.join(PROFILE_DIR, f"{uid}.npy"), dna)
    return JSONResponse({"status": "ok", "user_id": uid})

@app.post('/identify')
async def identify(audio: UploadFile = File(...)):
    temp_name = str(uuid.uuid4()) + '_' + audio.filename
    dest = os.path.join(UPLOAD_DIR, temp_name)
    content = await audio.read()
    with open(dest, 'wb') as f:
        f.write(content)
    db_profiles = load_profiles()
    if not db_profiles:
        return JSONResponse({"error": "no profiles"}, status_code=400)
    winner, scores = profiler.identify_speaker(dest, db_profiles)
    input_dna = profiler.extract_vocal_dna(dest)
    cosine_scores = {}
    for uid, pdna in db_profiles.items():
        try:
            c = 1 - cosine(input_dna, pdna)
        except Exception:
            c = 0.0
        cosine_scores[uid] = float(c)
    metrics = profiler.get_visualization_metrics(dest)
    return JSONResponse({"winner": winner, "euclidean_scores": scores, "cosine_scores": cosine_scores, "metrics": metrics})

@app.get('/profiles')
async def list_profiles():
    db = load_profiles()
    return JSONResponse({"profiles": list(db.keys())})
