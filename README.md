# Intelligent Virtual Assistant for 3D Design and Animation

**ROOK Vision AI · MSc Computer Science project · Windows · Blender 5.2 · English / தமிழ்**

Learn Blender by working on a real scene. Choose a model, ask a question or start a lesson. The assistant explains the next action, shows the required values and checks supported changes inside Blender. A beginner can start with a cylinder, build a mug and practise animating a coffee pour.

[Setup](#setup) · [Tamil guide](#tamil-guide) · [Project screenshots](#project-screenshots) · [How it works](#how-it-works) · [Technology](#technology) · [Database](#database) · [Verification](#verification)

![Coffee Pour lesson with the actual rendered clip and timeline controls](docs/screenshots/qa-coffee.png)

[Watch the four-second coffee animation](ROOK_Coffee_Pour.mp4) · [Open the editable coffee scene](ROOK_Coffee_Pour.blend) · [Download the wine glass scene](Wine_Glass_360.blend)

## Setup

Use a Windows x64 computer with a WebGL-capable browser. The development machine used **Python 3.11.9** and **Blender 5.2.3**. The application runs locally. Internet access is needed to obtain missing software, Python dependencies and optional AI files during installation.

1. Install [Python 3.11](https://www.python.org/downloads/windows/) with Tcl/Tk and the Python launcher. Keep SQLite with FTS5 enabled. Install [Blender](https://www.blender.org/download/) under `C:\Program Files\Blender Foundation\Blender 5.2`. For a custom installation, adjust `BLENDER` in [web_studio.py](web_studio.py).
2. Use **Code → Download ZIP** on GitHub and extract the whole folder, or run the following commands in PowerShell.

```powershell
git clone https://github.com/rookdevstudio/Intelligent-Virtual-Assistant-for-3D-Design-and-Animation.git
cd Intelligent-Virtual-Assistant-for-3D-Design-and-Animation
.\Setup.bat
```

3. **Setup.bat** restores the bundled search database, checks core components, creates a project virtual environment and installs the packages in [requirements.txt](requirements.txt). A message about missing local AI is expected before the next step. For lessons and search alone, skip the AI download.
4. **Setup_AI.bat** installs the optional CPU model and llama.cpp runtime. It checks the model and downloaded archive against the recorded SHA-256 values. Allow space for the 639 MB model, runtime, unpacked files and Blender scenes. See [Offline installation](#offline-installation) for a computer without internet access.
5. Double-click **Start_Blender_Offline.bat**. Leave the console open. A browser dashboard and a new Blender session open. Use the URL printed by the launcher, normally `http://127.0.0.1:8769/`. Check for the Blender connection indicator. The startup script registers the tutor for that session.
6. On later runs, use the same launcher. **Start.bat** opens the dashboard alone on port 8766 by default. It supports reading lessons and inspecting models. Live checks require a connected Blender session.

### First five minutes

| Try this | What to do | What to look for |
| --- | --- | --- |
| Bouncing ball | Open **3D Model Library → Simple Mode → Bouncing ball → Guide me in Blender**. In Object Mode, add a Cylinder. | The pad step asks for dimensions 20 × 20 × 1 cm and Z location 0.5 cm. Use **N → Item**. |
| Get help | Leave the active guide idle for 15 seconds or click **Show me**. Use **Show in Blender** on a connected card. | A yellow pointer and ring highlight a guide control. Read the shortcut and values before clicking. |
| Build a robot | Enter `Robot`, choose **Plan 3D model** and inspect the part list. Place the 3D cursor with Shift + right-click in an empty area before starting the Blender guide. | **Add part** inserts one validated primitive relative to the starting cursor. Review scale and placement. |
| Practise animation | Choose **Coffee Pour → Learn step by step**. In Blender open **ROOK → 3D Model Library → Coffee Pour • Guided practice**. | A separate practice scene supplies geometry and curves. Check each value, then choose **Apply + Next**. Space plays the result. |
| Save work | Use **Ctrl + Shift + S** and choose a new file. | Keep your practice copy separate from the supplied example. Back changes the lesson position. Use Ctrl + Z for undoable scene edits. |

## Project screenshots

The images below are captures from the running dashboard and Blender viewport. The model previews use project geometry. The coffee clip is a rendered demonstration.

| Dashboard | Model selection |
| --- | --- |
| ![ROOK dashboard and lesson shortcuts](docs/screenshots/dashboard.png) | ![Detailed model library](docs/screenshots/check-study.png) |
| **Generated part plan** · Robot head dimensions | **Live guidance** · Pad size and height |
| ![Robot preview with guide pointer](docs/screenshots/guide-web.png) | ![Connected bouncing ball guide](docs/screenshots/live-qa.png) |
| **Blender viewport** · A custom lamp step | **Tamil practice** · Coffee material value |
| ![Add part and Show me buttons in Blender](docs/screenshots/guide-blender.png) | ![Tamil coffee practice in Blender](docs/screenshots/coffee-blender.png) |

[See the Tamil dashboard](docs/screenshots/cof-ta.png) · [See the unpainted toy car](docs/screenshots/qa-car2.png)

## How it works

The problem this project addresses is the gap between reading a Blender tutorial and knowing what to do in the current scene. A video can show the desired result. The tutor also reads the active mode, selection and supported scene properties to decide when to move on.

```mermaid
flowchart TD
    A[Dashboard question or model] --> B[Python service on localhost]
    B --> C[Lesson and model matching]
    B --> D[SQLite manual search]
    B --> E[Optional Qwen3 CPU inference]
    C --> F[Step plan]
    D --> F
    E --> F
    F --> G[Local session files]
    G --> H[Blender viewport guide]
    H --> I[User action]
    I --> J[Scene checks]
    J -->|Verified change| K[Advance step]
    J -->|Needs review| H
    K --> G
    G --> B
```

1. **Understand the request.** The dashboard sends text, language and the selected action to the local Python service. The lesson router can match known tasks, models and labs. The ROOK-MIND classifier uses word and character features and saved logistic regression weights to recognise supported intents.
2. **Find references.** The tutor searches the local manual and API index, ranks matches and returns short excerpts. Built-in bilingual instructions cover common tasks. Optional Qwen3 generates English explanations using relevant context, recent turns and selected scene details. If inference is unavailable, built-in guides remain accessible.
3. **Construct a plan.** The library supplies ordered steps with a primitive, dimensions, menu path, preview and expected result. Custom requests can use one of 15 starter templates or a constrained proposal made of cubes, spheres, cones, cylinders and tori. A proposal describes a rough model. Detailed sculpting, topology and materials still need review.
4. **Connect to Blender.** The browser polls the local service. A session ID, command ID and acknowledgement link each request to the running Blender tutor. The tutor reads the shared command file on a timer, checks the command against allowed actions and publishes state through a separate JSON file.
5. **Guide a human action.** The Blender overlay shows the current task in English or Tamil. The animated pointer demonstrates a control without moving the operating-system mouse. A user click on an action such as **Set dimensions** can change the selected object. **Step details** explains manual work. Text generated by the model is never executed as Python.
6. **Check the result.** The progress module compares the current scene with the starting state. Checks include primitive type, selection, scale, dimensions, position, modifiers and particular keyframes. **Auto Next** advances supported steps. Artistic checks need manual review and **Next**. **Back** pauses automatic progress until the learner resumes.

### What students can practise

| Module | Content |
| --- | --- |
| Learning Library | 22 guided topics and six labs covering navigation, mesh editing, materials, rendering, animation and related workflows |
| Simple Mode | Bouncing ball, hinged box, fan, pendulum and toy car with unpainted starting models, playback and keyframe exercises |
| Detailed Mode | Ceramic mug, bottle, lamp, stool and table clock with part-by-part construction |
| Coffee Pour | 35 bilingual steps covering timeline, assembled parts, colours, stream, drops, lighting and preview. Frames 1–96 at 24 fps |
| 360° modelling | Start with the prepared wine-glass outline or trace the right half of a reference. Revolve the profile with the Screw modifier. Check the axis and edit the outline as needed. |
| Live Workspace | Active object and mode, current guide, optional preview, voice playback, floating controls and lesson navigation |

## Technology

| Layer | Actual implementation | Main files |
| --- | --- | --- |
| Frontend | HTML, CSS and browser JavaScript. WebGL draws the interactive studies. The shipped UI works without an npm build. | [index.html](frontend/dist/index.html), [studio.js](frontend/dist/studio.js), [library.js](frontend/dist/library.js), [viewer.js](frontend/dist/viewer.js) |
| Backend | Python standard-library ThreadingHTTPServer serves files and JSON endpoints on 127.0.0.1. It checks the host, origin and session token for commands. | [web_studio.py](web_studio.py) |
| Blender integration | Blender Python API, timers, operators, mesh analysis and GPU viewport drawing | [startup](blender/start_tutor.py), [state bridge](blender/rook_vision_tutor/studio_native.py), [progress checks](blender/rook_vision_tutor/progress.py) |
| Guidance | Shared step metadata and animated hints for the browser, floating panel and Blender | [browser](frontend/dist/guide_pointer.js), [viewport](blender/rook_vision_tutor/guide_pointer.py), [floating controls](native_controls.py) |
| Search | SQLite FTS5, Porter tokenization and weighted BM25 ranking | [index builder](build_knowledge.py), [tutor](rookvision/tutor.py) |
| Machine learning | scikit-learn and NumPy for training. JSON weights and Python for runtime classification. Qwen3 0.6B Q8_0 with llama.cpp for optional local generation | [training](training/train.py), [classifier](rookvision/mind.py), [CPU inference](rookvision/local_ai.py), [part planner](rookvision/project_plan.py) |
| Media and accessibility | Blender scenes, evaluated binary meshes, motion JSON, PNG thumbnails and MP4 playback. Optional Pillow capture, Tkinter controls and pyttsx3 speech with installed voices | [study assets](frontend/dist/studies), [coffee steps](blender/rook_vision_tutor/coffee_steps.json) |

The active web application is maintained in **frontend/dist**. Older experiments in this project include other interfaces. Avoid rebuilding over the shipped dashboard when testing a different UI.

## Database

The searchable reference database has **4,643 documents**. The repository stores one compressed copy in [knowledge.sqlite.gz](rookvision/knowledge.sqlite.gz). [prepare.py](prepare.py) restores it into `rookvision/knowledge.sqlite` and `blender/rook_vision_tutor/knowledge.sqlite`. The tutor opens the index in read-only mode.

| Source | Documents |
| --- | ---: |
| Blender manual | 2,451 |
| Python API | 2,150 |
| Python examples | 38 |
| Modelling recipes | 4 |

```sql
CREATE VIRTUAL TABLE docs USING fts5(
    title, path, body, origin UNINDEXED,
    tokenize="porter unicode61"
);
SELECT origin, COUNT(*) FROM docs GROUP BY origin;
SELECT title, path FROM docs WHERE docs MATCH 'bevel' ORDER BY bm25(docs) LIMIT 5;
```

The application weights title and path matches, gives relevant introductions priority and returns up to four references. It keeps language, theme and completion preferences in browser local storage. Transient session files live under `runtime/model` when started with the Blender launcher. Save geometry and animation in a `.blend` file. No external database server or cloud API key is required.

### Local service

| Request | Purpose |
| --- | --- |
| GET `/api/health` | UI, Blender, search, inference and optional component checks |
| GET `/api/lessons` and `/api/studies` | Course topics, lab entries, model metadata and step definitions |
| GET `/api/coffee-guide` | Coffee frame numbers, required values and instructions |
| GET `/api/state` | Current scene summary, workflow, acknowledgement and connection status |
| GET `/api/frame` | Latest available preview while capture is enabled |
| GET `/api/session` and POST `/api/action` | Obtain a local session token and use the `X-Rook-Token` header for supported operations |

Keep the service on loopback. Enable live preview only when the visible workspace is suitable to share on your own display. A preview may include other windows. The normal guide checks Blender data directly.

## Offline installation

[Setup_AI.bat](Setup_AI.bat) downloads [Qwen3 GGUF](https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/blob/main/Qwen3-0.6B-Q8_0.gguf) and the [llama.cpp b12977 Windows x64 CPU release](https://github.com/ggml-org/llama.cpp/releases/tag/b12977). For a disconnected lab PC, prepare a computer with internet access first. Transfer the project with these two directories and install Python, Blender and any required Python packages on the destination.

- `models/Qwen3-0.6B-Q8_0.gguf` contains the model.
- `runtime/llama/` contains `llama-completion.exe` and its companion DLLs. Keep them together.
- The pinned checksums and reference sources are in [OFFLINE.md](OFFLINE.md). Model and runtime binaries are excluded from Git. The included search index works independently.
- Run `py -3.11 prepare.py` on the target to restore the local index. Run `Check.bat` to verify the complete installation. Use `py -3.11 web_studio.py --check-core` for a setup without generation.

## Verification

Run these commands from the repository root with Python 3.11. The package step builds the optional Blender extension archive needed by the release test. The normal session launcher loads the source directly.

```powershell
py -3.11 prepare.py
py -3.11 web_studio.py --check-core
py -3.11 package_extension.py
py -3.11 -m unittest discover -s tests -p "test_*.py"
$blender = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$env:ROOK_DATA_DIR = Join-Path $PWD "runtime\test-session"
& $blender -b --factory-startup --python-exit-code 1 -P blender/start_tutor.py -P tests/guide_pointer_blender.py
& $blender -b --factory-startup --python-exit-code 1 -P blender/start_tutor.py -P tests/coffee_guide_blender.py
```

The local test run passed 124 Python tests. The Blender guide test checked 756 combinations of language and step across ten models and 28 lessons. These checks cover defined behaviours. They do not establish that every free-form AI answer or suggested shape is correct.

| Symptom | What to check |
| --- | --- |
| Browser shows disconnected | Launch both programs with Start_Blender_Offline.bat. Keep its console open and use the port it prints. Close older tutor sessions after saving your work. |
| Next step stays unchanged | Check Object Mode, active object, selected part and units. After Back, use Next to resume. Manual reviews wait for confirmation. |
| Pointer missing | Enable Guide and Cursor Coach. Enlarge the viewport, then press Show me. |
| AI unavailable | Check the two local AI paths and run Setup_AI.bat or use the manual copy method. |
| Blank 3D preview | Enable WebGL or try another browser. The model thumbnails and Blender files are also available. |
| Tamil speech unavailable | Install a compatible Windows speech voice. The written Tamil instructions remain available. |

## Tamil guide

**இந்தத் திட்டம் எப்படி வேலை செய்கிறது?** Blender-ல் ஒரு பொருளை உருவாக்கும்போது எந்த வடிவத்திலிருந்து தொடங்குவது, எந்த அளவைப் பயன்படுத்துவது, அடுத்து என்ன செய்ய வேண்டும் என்பதைக் காட்டும் உதவியாளர் இது. பயிற்சியைத் தமிழிலும் ஆங்கிலத்திலும் படிக்கலாம்.

1. Windows-ல் Python 3.11 மற்றும் Blender 5.2 நிறுவவும். Project முழுவதையும் ஒரே folder-ல் வைத்துக் கொண்டு **Setup.bat** இயக்கவும். இது பாடங்களுக்கான SQLite கோப்புகளைத் தயார் செய்யும்.
2. கூடுதல் AI பதில்கள் வேண்டுமெனில் இணைய இணைப்புடன் **Setup_AI.bat** ஒரு முறை இயக்கவும். அதன் பிறகு **Start_Blender_Offline.bat** திறக்கவும். Console-ஐ மூடாமல் வைத்திருக்கவும்.
3. Dashboard-ல் மொழியை **தமிழ்** என்று மாற்றவும். **3D Model Library → Simple Mode → Bouncing ball** தேர்வு செய்து **Guide me in Blender** அழுத்தவும்.
4. Blender-ல் முதலில் Cylinder சேர்க்கவும். அடுத்த படியில் **N → Item** திறந்து X, Y, Z அளவுகளை 20, 20, 1 cm எனவும் Location Z-ஐ 0.5 cm எனவும் அமைக்கவும். சரியான மாற்றத்தைத் திட்டம் கண்டறிந்தால் அடுத்த படிக்கு நகரும்.
5. 15 விநாடிகள் செயல்படாமல் இருந்தால் மஞ்சள் cursor வழிகாட்டும். உடனே பார்க்க **Show me** அழுத்தவும். **Step details** விளக்கத்தைத் திறக்கும். **Add part** போன்ற செயல்களை அழுத்தினால் காட்சி மாறும்.
6. புதிய பொருளுக்கு அதன் பெயரை எழுதி **Plan 3D model** அழுத்தவும். கிடைக்கும் ஆரம்ப வடிவத்தையும் பாகங்களின் அளவுகளையும் சரிபார்க்கவும். கையால் செய்ய வேண்டிய படிகளை முடித்ததும் **Next** அழுத்தவும்.
7. காபி பயிற்சியில் 35 படிகள் உள்ளன. **Coffee Pour → Learn step by step** மூலம் ஒவ்வொரு படத்தின் நேரத்தையும் மதிப்பையும் பார்க்கலாம். Blender-ல் **Guided practice** தனிக் காட்சியில் திறக்கும். வேலையை **Ctrl + Shift + S** மூலம் தனியாகச் சேமிக்கவும்.

**Frontend** பகுதியில் HTML, CSS, JavaScript மற்றும் WebGL மூலம் பாடங்கள், 3D மாதிரிகள், animation ஆகியவை காட்டப்படுகின்றன. **Backend** பகுதியில் Python கேள்வியைப் பெற்று பாடங்கள் மற்றும் SQLite குறிப்புகளில் தேடுகிறது. **Blender Python API** தேர்ந்தெடுத்த பொருள், அளவு, இடம், keyframe போன்றவற்றைச் சரிபார்க்கிறது. JSON கோப்புகள் வழியாக அடுத்த படி dashboard-க்கு வருகிறது. பயிற்சி முன்னேற்றம் browser-ல் இருக்கும். செய்த 3D வேலைகளை Blender-ல் தனியாகச் சேமிக்க வேண்டும்.

[மேலும் தமிழ் வழிமுறைகள்](START_HERE.txt) · [Source credits and reference licenses](OFFLINE.md#sources) · [License texts](licenses/)

**Created by rookdevstudio**