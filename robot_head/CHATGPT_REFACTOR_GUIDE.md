# Seraj Refactor Brief for ChatGPT

## 1. Project goal
Refactor the current robot receptionist project from the old MoE/Meshka-style naming and structure into a cleaner Seraj-based architecture.

The main objectives are:
- Rename the project identity from MoE/Meshka-related terms to Seraj.
- Keep the core functionality intact: voice interaction, AI question answering, robot head movement, face tracking, and optional hardware control.
- Replace old knowledge-base content and references related to Meshka with Seraj-specific content and naming.
- Refactor the monolithic script into a more maintainable structure.

---

## 2. Main project file
- Main application script: [Siraj/robot_head/Seraj_WRO.py](Siraj/robot_head/Seraj_WRO.py)

This file currently contains:
- Hardware and dependency setup
- Audio recording and playback helpers
- OpenAI integration for transcription, answering, and TTS
- RAG-based knowledge retrieval from a markdown knowledge base
- Face detection and robot head tracking
- Tkinter-based graphical interface
- Mouth animation and servo control
- Distance sensor logic and auto-recording behavior

---

## 3. Current project structure

### Core folder
- [Siraj/robot_head](Siraj/robot_head)

### Important files
- [Siraj/robot_head/Seraj_WRO.py](Siraj/robot_head/Seraj_WRO.py) — main application
- [Siraj/robot_head/knowledge_base/artifacts.md](Siraj/robot_head/knowledge_base/artifacts.md) — knowledge-base content
- [Siraj/robot_head/knowledge_base/museum.md](Siraj/robot_head/knowledge_base/museum.md) — knowledge-base content
- [Siraj/robot_head/moe_directory.md](Siraj/robot_head/moe_directory.md) — old knowledge base/source file
- [Siraj/robot_head/robot_head_receptionist.py](Siraj/robot_head/robot_head_receptionist.py) — older related prototype
- [Siraj/robot_head/Collection_Files](Siraj/robot_head/Collection_Files) — multiple historical prototype scripts

### Other relevant assets
- [Siraj/robot_head/api_key.txt](Siraj/robot_head/api_key.txt)
- [Siraj/robot_head/haarcascade_frontalface_default.xml](Siraj/robot_head/haarcascade_frontalface_default.xml)
- [Siraj/robot_head/vendor/portaudio](Siraj/robot_head/vendor/portaudio)

---

## 4. What the current app does
The project is a voice-based receptionist robot with the following behavior:
1. It records the visitor's voice.
2. It transcribes the speech using OpenAI speech-to-text.
3. It retrieves relevant context from a markdown knowledge base.
4. It generates an answer using the OpenAI model.
5. It converts the answer into speech using TTS.
6. It controls a robot head with servo motors and optionally moves the eyes/mouth.
7. It displays a Tkinter UI with transcript, answer, video preview, and status.

---

## 5. Main responsibilities inside the current script

### A. Configuration and environment setup
The script defines:
- Paths for the main app, knowledge base, and cache files
- Audio settings such as sample rate and channels
- UI labels and messages
- Servo and camera configuration
- Optional sensor and LED configuration

### B. Audio handling
The script manages:
- Writing WAV files
- Reading WAV files
- Playing audio back using sounddevice or aplay

### C. RAG / knowledge retrieval
The script uses:
- Markdown knowledge-base chunking
- Embedding generation
- Cache storage for embeddings
- Similarity-based retrieval to build answers

### D. Robot head / vision control
The script controls:
- Face detection with OpenCV
- Servo-based eye, head, and mouth movement
- Optional age/gender estimation from face crops
- Distance sensor logic for auto-recording

### E. Tkinter UI
The UI includes:
- Start/stop recording buttons
- Transcript and answer panels
- Video preview panel
- Tracking and centering controls
- Status labels

---

## 6. Current naming and branding issues
The project still contains old naming such as:
- MoE
- moe_directory
- MoE Voice Receptionist
- Meshka-related assumptions in the project identity

These should be replaced with Seraj consistently.

### Rename targets
- MoE -> Seraj
- Meshka -> Seraj
- moe_directory -> seraj_directory or similar
- old UI titles -> Seraj-based titles
- old knowledge-base identity -> Seraj-based identity

---

## 7. Knowledge-base context
The knowledge-base files currently live in:
- [Siraj/robot_head/knowledge_base/artifacts.md](Siraj/robot_head/knowledge_base/artifacts.md)
- [Siraj/robot_head/knowledge_base/museum.md](Siraj/robot_head/knowledge_base/museum.md)

These files are structured as museum-related knowledge sources. They should be reworked so that they represent Seraj's domain and purpose instead of the old Meshka/MoE identity.

### Important requirement
All data and modules related to Meshka should be replaced with Seraj.

That means:
- The knowledge-base text should be rewritten or adapted to Seraj's purpose.
- Any references to old project identity should be removed.
- The app should be described as a Seraj receptionist/assistant rather than a Meshka/MoE system.

---

## 8. Refactor recommendations for ChatGPT
ChatGPT should recommend a refactor that:
1. Preserves the existing behavior and hardware integration.
2. Replaces all old names and branding with Seraj.
3. Splits the monolithic script into smaller modules such as:
   - audio.py
   - vision.py
   - hardware.py
   - knowledge_base.py
   - llm.py
   - ui.py
   - config.py
4. Introduces a clearer separation between:
   - app logic
   - AI logic
   - hardware control
   - UI logic
5. Replaces hardcoded assumptions with config-driven settings.
6. Makes the knowledge base independent from the main script.
7. Renames files and variables to be consistent with Seraj.

---

## 9. Suggested refactor plan
### Phase 1: Naming and identity
- Replace all MoE/Meshka naming with Seraj.
- Rename file names and variables where appropriate.
- Update UI text and status messages.

### Phase 2: Structure cleanup
- Split [Siraj/robot_head/Seraj_WRO.py](Siraj/robot_head/Seraj_WRO.py) into smaller modules.
- Create a clear package structure.

### Phase 3: Knowledge-base migration
- Replace the old knowledge-base identity with Seraj-specific content.
- Ensure the retrieval pipeline still works with the new files.

### Phase 4: Validation
- Test voice input, transcription, answer generation, TTS, and robot movement.
- Ensure the app still runs after the refactor.

---

## 10. Ready-to-paste prompt for ChatGPT
You can paste the following prompt into ChatGPT:

"Refactor this Python project into a cleaner Seraj-based architecture. The main application is [Siraj/robot_head/Seraj_WRO.py](Siraj/robot_head/Seraj_WRO.py). The project currently contains a large monolithic Tkinter + OpenAI + OpenCV + servo-control application for a voice receptionist robot.

Please:
1. Rename all old MoE/Meshka-related branding and identifiers to Seraj.
2. Replace all Meshka-related data and modules with Seraj-based equivalents.
3. Refactor the code into a modular structure with separate modules for audio, vision, hardware, knowledge base, LLM integration, UI, and configuration.
4. Keep the existing core features intact: voice recording, transcription, answer generation, text-to-speech, robot head movement, face tracking, and UI interaction.
5. Update the knowledge-base system so it uses Seraj-focused content instead of the old museum/Meshka-style content.
6. Preserve hardware support for the camera, servos, LED, and optional distance sensor.
7. Recommend the best refactoring approach and explain the changes clearly.

Relevant files:
- [Siraj/robot_head/Seraj_WRO.py](Siraj/robot_head/Seraj_WRO.py)
- [Siraj/robot_head/knowledge_base/artifacts.md](Siraj/robot_head/knowledge_base/artifacts.md)
- [Siraj/robot_head/knowledge_base/museum.md](Siraj/robot_head/knowledge_base/museum.md)
- [Siraj/robot_head/robot_head_receptionist.py](Siraj/robot_head/robot_head_receptionist.py)
- [Siraj/robot_head/Collection_Files](Siraj/robot_head/Collection_Files)

Please provide:
- a proposed project structure
- a step-by-step refactor plan
- the exact files to create or rename
- a list of variables, constants, and UI strings to rename
- recommended code organization for maintainability"

---

## 11. Short summary
This project is a voice-enabled receptionist robot with AI conversation, hardware control, and a Tkinter UI. The main refactor task is to rename the old Meshka/MoE identity to Seraj and reorganize the monolithic script into a cleaner, modular architecture while preserving the robot's behavior.
