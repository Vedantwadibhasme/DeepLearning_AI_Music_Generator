# 🎹 MelodyAI Studio — Deep Learning AI Music Generator

**An AI-powered music generation platform built using Deep Learning, PyTorch, FastAPI, React, and TypeScript.**

MelodyAI Studio is a web-based application that generates original piano melodies using a trained LSTM neural network. Users can interact with a modern dashboard, generate MIDI compositions, and listen to rendered audio directly in the browser.

---

## ✨ Features

- 🎼 **AI Music Generation** — Generate piano melodies using a trained LSTM neural network.
- 🧠 **Deep Learning Model** — Sequential music generation using PyTorch.
- 🎹 **MIDI Generation** — Export generated compositions as MIDI files.
- 🔊 **Audio Rendering** — Convert MIDI compositions into WAV audio using FluidSynth.
- 🎨 **Modern Dashboard** — Interactive React and TypeScript frontend.
- ⚡ **GPU Training Support** — CUDA acceleration for compatible NVIDIA GPUs.
- 🎧 **Browser Audio Playback** — Listen to generated compositions through the web interface.
- 📥 **Music Export** — Download generated MIDI compositions.
- 🔌 **REST API** — FastAPI backend for connecting the AI model with the frontend.

---

## 🖥️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend and AI development |
| PyTorch | Deep Learning model and training |
| LSTM | Sequential music generation |
| FastAPI | Backend REST API |
| React | Interactive frontend |
| TypeScript | Frontend type safety |
| Vite | Frontend development and build |
| MIDI Processing | Musical sequence preprocessing and generation |
| FluidSynth | MIDI-to-WAV audio rendering |
| CUDA | GPU-accelerated training |
| MAESTRO Dataset | Piano MIDI training data |

---

## 🧠 How It Works

MelodyAI Studio uses a sequence-learning approach to generate music.

1. MIDI files from the MAESTRO dataset are collected.
2. MIDI data is converted into numerical musical sequences.
3. The sequences are used to train an LSTM neural network.
4. The trained model predicts musical events sequentially.
5. Generated events are converted into a MIDI composition.
6. FluidSynth renders the MIDI file into WAV audio.
7. The frontend allows users to play and download the generated music.

### Model Architecture

The current model uses:

- LSTM-based sequence learning
- 2 LSTM layers
- 256 hidden units
- Dropout regularization
- Separate output heads for pitch, duration, and velocity

The model learns patterns from piano compositions and generates new sequences based on its learned musical representations.

---

## 🏗️ Project Architecture

```text
MelodyAI Studio
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   └── App.css
│   ├── package.json
│   └── vite.config.ts
│
├── backend/
│   ├── api.py
│   ├── train.py
│   ├── generate.py
│   │
│   ├── models/
│   │   └── music_lstm.py
│   │
│   ├── utils/
│   │   └── preprocess_midi.py
│   │
│   ├── dataset