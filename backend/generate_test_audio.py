import numpy as np
import soundfile as sf
import os

SAMPLE_RATE = 44100
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'test_audio')
os.makedirs(OUTPUT_DIR, exist_ok=True)

def generate_tone(freq, duration, sample_rate, noise_amt=0.05):
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    waveform = np.sin(2 * np.pi * freq * t)
    noise = np.random.normal(0, noise_amt, len(waveform))
    return waveform + noise

def save_audio(filename, audio, sr=SAMPLE_RATE):
    path = os.path.join(OUTPUT_DIR, filename)
    sf.write(path, audio, sr)
    print(f"Saved: {path}")

voice_a = generate_tone(120, 2, SAMPLE_RATE) + 0.1 * generate_tone(240, 2, SAMPLE_RATE)
voice_b = generate_tone(150, 2, SAMPLE_RATE) + 0.1 * generate_tone(300, 2, SAMPLE_RATE)

save_audio('speaker_a_1.wav', voice_a)
save_audio('speaker_a_2.wav', voice_a + 0.02 * np.random.normal(0, 1, len(voice_a)))
save_audio('speaker_b_1.wav', voice_b)
save_audio('speaker_b_2.wav', voice_b + 0.02 * np.random.normal(0, 1, len(voice_b)))

print(f"\nTest audio files generated in: {OUTPUT_DIR}")
print("To create profiles and test identification, POST these files to /profiles and /identify endpoints.")
