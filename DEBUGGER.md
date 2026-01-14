# Debugging Guide

Short guide to debug the Python game and tests locally.

1) VS Code / Debugpy (recommended)

- Install the Python extension in VS Code.
- Create a launch configuration (auto-detect or add the following in `.vscode/launch.json`):

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: main.py",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/main.py",
      "console": "integratedTerminal",
      "env": {"PYTHONPATH": "${workspaceFolder}"}
    }
  ]
}
```

- You can also attach to a running process that started debugpy:

```bash
python -m debugpy --listen 5678 main.py
# then attach from VS Code to port 5678
```

2) pdb (built-in debugger)

- Insert `import pdb; pdb.set_trace()` at the desired location and run `python3 main.py`.
- Use `n` (next), `s` (step), `c` (continue), `p` (print) to inspect variables.

3) pytest debugging

- To run test(s) under the debugger:

```bash
python -m pytest tests/test_game_manager.py::test_game_manager_init -q -s
# Or run with pdb on fail
python -m pytest --pdb
```

4) Debugging in Pygame

- Pygame draws to a window which may make stepping through events awkward; prefer simple `print()` logging or remote debug attach (`debugpy`) before opening the main window:

```python
import debugpy
debugpy.listen(5678)
print("Waiting for debugger to attach...")
debugpy.wait_for_client()
# now continue with pygame.init(), creating window, etc.
```

5) Common troubleshooting

- If breakpoints are not hit, ensure `PYTHONPATH` includes the project root and that the interpreter in your VS Code configuration matches the virtual env used to run tests.
- Use `python -m pip list` to verify installed dependencies.

