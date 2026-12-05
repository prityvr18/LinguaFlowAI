import wave
import numpy as np
from scipy.signal import resample_poly



with wave.open("test_audio.wav", "rb") as audio:
    channels = audio.getnchannels()

    original_ate = audio.getframerate()

    sample_width = audio.getsampwidth()

    audio_data = audio.readframes(audio.getnframes())

    samples = np.frombuffer(audio_data, dtype=np.int16)


sample = np.frombuffer(audio_data, dtype=np.int16)
if channels == 2:
    samples = sample.reshape(-1,2).mean(axis=1).astype(np.int16)

elif channels !=1:
    raise ValueError("Audio must have 1 or 2 channels")

if sample_width != 2:
    raise ValueError("Audio must use 16-bit samples")

if original_ate == 22050:
    converted_samples = resample_poly(samples, 320, 441).astype(np.int16)
elif original_ate == 16000:
    converted_samples = samples

else:
    raise ValueError(f"unexpected sample rate: {original_rate}")

with wave.open("test_audio_16k.wav", "wb") as output_audio:
    output_audio.setnchannels(1)


    output_audio.setsampwidth(2)

    output_audio.setframerate(16000)
    output_audio.writeframes(converted_samples.tobytes())


print("Audio conversion completed successfully")
print("saved as: test_audio_16k.wav")




