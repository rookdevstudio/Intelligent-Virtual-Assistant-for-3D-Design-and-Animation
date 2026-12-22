## In Blender
Open ROOK at the left of the 3D Viewport header. Choose Ask offline or one of 28 lessons and exercises. Enable Tamil instructions before starting a lesson. Follow the card at the bottom of the viewport. Do this step invokes the named tool on the current selection. For interactive tools, move the pointer and confirm or press Esc. Choose Next for steps that need review. X ends the lesson. Use Ctrl+Z for standard undoable Blender changes. Save and export are manual. The web app can start a lesson. Only Blender controls execute scene actions.

# ROOK Vision offline tutor

See START_HERE.txt for Tamil instructions. Start_Blender_Offline.bat loads the tutor in a new Blender 5.2 session. For strict offline use, disconnect Wi-Fi and Ethernet first. On a new PC, follow README.md first. Keep the console open and use the exact loopback address it prints. The default is http://127.0.0.1:8769/. If that port is busy, both applications use the new port and a separate session folder. Start.bat alone opens the dashboard for study. Core requirements include Python 3.10+ with SQLite FTS5. Optional Setup.bat can require internet access.

For a guided model, start with Learning Library > 3D practice models > Robot. In Blender Object Mode, Shift + right-click an empty spot to place the 3D cursor before choosing Guide me in Blender. Click Add part once and review the result before pressing Next. Use Ctrl+Shift+S to save a separate file.

The home prompt opens a threaded text guide. Specific Blender terms in English give the best search results. Tamil and English guided lessons cover 22 topics with six separate practice labs. The live workspace handles guided steps. Five workflows support some scene checks. Progress checkboxes are self-reported. Chat and progress do not retrain a model. Use a new scene for experiments. This app does not execute chat text as code.

## Local modeling assistant

Open Ask AI in the 3D Viewport header or type a free-form question on the home screen. The dialog uses your active mesh, tools and lesson. Ask "How do I make a mug?" or "Why does the bevel pinch?" Reopen answers with ROOK > Read last AI reply. ROOK > Inspect active mesh checks base geometry on demand. ROOK > Toggle cursor tips controls the floating coach.

Qwen3 0.6B Q8 runs one CPU request at a time using llama.cpp in offline mode. Memory is released after each reply. The last two turns provide context. Technical tips are generated in English and may be wrong. Use Tamil for translated lessons and project steps. If the model is busy or unavailable the local guide remains usable. Only fixed Blender operators can edit the scene, with a user click. The active session writes local request and reply files to runtime/model. No training or external inference occurs.

Model path models/Qwen3-0.6B-Q8_0.gguf
SHA256 9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031
Runtime runtime/llama/llama-completion.exe from ggml-org/llama.cpp b12977 Windows x64 CPU
Archive SHA256 1c61e1b217253870cd32b1f8b066c8d9873776b30a3f26720f33468361dd78f8

## Sources

The local text index contains reformatted excerpts and searchable documents from the supplied archives. No images or external services are required. Version-specific UI may differ. Python examples are for reading only.

- Blender Manual contributors, blender-manual-main.zip, manual/ from https://docs.blender.org/manual/ . Adapted manual text remains under CC BY-SA 4.0. See licenses/blender-manual.txt.
- Blender Python API reference text in blender_mcp-main.zip, mcp/blmcp/data/api/. See licenses/blender_mcp.txt and the Blender Python API contributors at https://docs.blender.org/api/ .
- Blender contributors, blender-main.zip, scripts/templates_py/. Original example headers retained. See licenses/blender.txt.
- Adam Djellouli, blender-mcp-server-main.zip, docs/*recipes*.md. See licenses/blender-mcp-server.txt.

To rebuild knowledge.sqlite, run python build_knowledge.py with the folder containing these four ZIP files as its argument. The prebuilt index works without them. Other MCP servers and cloud integrations are unused.
