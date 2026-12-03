import pretty_midi
import os

# Create MIDI composition
midi = pretty_midi.PrettyMIDI(
    initial_tempo=110
)

# Piano instrument
piano = pretty_midi.Instrument(program=0)

# A simple original melody
melody = [
    60, 64, 67, 72,
    71, 67, 64, 60,
    62, 65, 69, 74,
    72, 69, 65, 62
]

start_time = 0.0
note_duration = 0.45

for pitch in melody:
    note = pretty_midi.Note(
        velocity=90,
        pitch=pitch,
        start=start_time,
        end=start_time + note_duration
    )

    piano.notes.append(note)
    start_time += 0.5

midi.instruments.append(piano)

# Output folder
output_dir = "backend/generated"
os.makedirs(output_dir, exist_ok=True)

# Save MIDI
output_file = os.path.join(
    output_dir,
    "demo_music.mid"
)

midi.write(output_file)

print("MIDI generated successfully!")
print("File:", output_file)
print("Notes:", len(melody))
print("Duration:", round(start_time, 2), "seconds")