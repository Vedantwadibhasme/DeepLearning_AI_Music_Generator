
from pathlib import Path
import pretty_midi
import numpy as np
import json
from tqdm import tqdm

# Dataset folder
DATASET_DIR = Path("backend/dataset/maestro/maestro-v3.0.0")

# Output folder
OUTPUT_DIR = Path("backend/dataset/processed")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# MIDI configuration
TIME_STEP = 0.1       # 100 ms
MAX_PITCH = 108
MIN_PITCH = 21
SEQUENCE_LENGTH = 50

def midi_to_notes(midi_path):
    try:
        midi = pretty_midi.PrettyMIDI(str(midi_path))
        notes = []

        for instrument in midi.instruments:
            if instrument.is_drum:
                continue

            for note in instrument.notes:
                if MIN_PITCH <= note.pitch <= MAX_PITCH:
                    notes.append({
                        "pitch": note.pitch,
                        "start": note.start,
                        "end": note.end,
                        "velocity": note.velocity
                    })

        notes.sort(key=lambda n: n["start"])
        return notes

    except Exception as e:
        print(f"Skipped {midi_path.name}: {e}")
        return []

def main():
    midi_files = list(DATASET_DIR.rglob("*.midi"))

    print(f"Found {len(midi_files)} MIDI files")

    all_sequences = []

    for midi_file in tqdm(midi_files, desc="Processing MIDI"):
        notes = midi_to_notes(midi_file)

        if len(notes) < SEQUENCE_LENGTH:
            continue

        # Each note becomes a compact event:
        # pitch, normalized duration, velocity
        sequence = []

        for note in notes:
            duration = max(1, int((note["end"] - note["start"]) / TIME_STEP))
            sequence.append([
                note["pitch"],
                min(duration, 100),
                note["velocity"]
            ])

        # Store chunks for model training
        for i in range(0, len(sequence) - SEQUENCE_LENGTH, SEQUENCE_LENGTH):
            chunk = sequence[i:i + SEQUENCE_LENGTH]
            all_sequences.append(chunk)

    if not all_sequences:
        print("No sequences generated. Check MIDI files.")
        return

    data = np.array(all_sequences, dtype=np.int16)

    output_file = OUTPUT_DIR / "maestro_sequences.npy"
    np.save(output_file, data)

    print("\nPreprocessing complete!")
    print(f"Sequences: {len(data)}")
    print(f"Shape: {data.shape}")
    print(f"Saved: {output_file}")

if __name__ == "__main__":
    main()
