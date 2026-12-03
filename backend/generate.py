
from pathlib import Path
import numpy as np
import torch
import pretty_midi

from models.music_lstm import MusicLSTM

DATA_PATH = Path("backend/dataset/processed/maestro_sequences.npy")
MODEL_PATH = Path("backend/models/music_lstm.pth")
OUTPUT_PATH = Path("backend/generated/ai_music.mid")

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

TEMPERATURE = 0.9
GENERATE_NOTES = 300

def sample(logits, temperature=1.0):
    logits = logits / temperature
    probabilities = torch.softmax(logits, dim=-1)
    return torch.multinomial(probabilities, 1).item()

def main():
    print("Loading trained model...")

    model = MusicLSTM().to(DEVICE)
    model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
    model.eval()

    # Load a seed sequence
    data = np.load(DATA_PATH)
    seed = data[np.random.randint(len(data)), :-1].astype(np.float32)

    # Normalize the seed just like during training
    seed[:, 0] = (seed[:, 0] - 21) / 87
    seed[:, 1] = (seed[:, 1] - 1) / 99
    seed[:, 2] = seed[:, 2] / 127

    sequence = torch.tensor(
        seed, dtype=torch.float32
    ).unsqueeze(0).to(DEVICE)

    generated = []

    print("Generating music...")

    with torch.no_grad():
        for i in range(GENERATE_NOTES):
            pitch_logits, duration_logits, velocity_logits = model(sequence)

            pitch = sample(pitch_logits[0, -1], TEMPERATURE)
            duration = sample(duration_logits[0, -1], TEMPERATURE)
            velocity = sample(velocity_logits[0, -1], TEMPERATURE)

            generated.append([pitch, duration, velocity])

            # Convert generated classes into normalized model inputs
            next_event = torch.tensor([[
                pitch / 87,
                duration / 99,
                (velocity * 4 + 2) / 127
            ]], dtype=torch.float32, device=DEVICE)

            sequence = torch.cat(
                [sequence[:, 1:, :], next_event.unsqueeze(1)],
                dim=1
            )

    # Convert generated events into MIDI notes
    midi = pretty_midi.PrettyMIDI()
    instrument = pretty_midi.Instrument(program=0)

    current_time = 0.0

    for pitch_class, duration_class, velocity_class in generated:
        pitch = pitch_class + 21
        duration = (duration_class + 1) * 0.1
        velocity = min(127, velocity_class * 4 + 2)

        start = current_time
        end = start + duration

        note = pretty_midi.Note(
            velocity=velocity,
            pitch=pitch,
            start=start,
            end=end
        )

        instrument.notes.append(note)

        # Sequential baseline: one event after another
        current_time += 0.12

    midi.instruments.append(instrument)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    midi.write(str(OUTPUT_PATH))

    print("Music generated successfully!")
    print("Notes:", len(generated))
    print("Duration:", round(current_time, 2), "seconds")
    print("Saved to:", OUTPUT_PATH)

if __name__ == "__main__":
    main()

