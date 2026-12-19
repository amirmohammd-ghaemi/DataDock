import subprocess
import sys
import time
from pathlib import Path

BASE_DIR=Path(__file__).resolve().parent

PROJECTS=[
    {
        "name" : "DataDock",
        "path" : BASE_DIR,
        "script" : "run.py"
    },
    {
        "name" : "DataDock Email Server",
        "path" : BASE_DIR / "DataDock-Email-Server",
        "script": "run.py"
    }
]


def start_server(project):
    script_path=project["path"]/project["script"]

    if not script_path.exists():
        raise FileNotFoundError(
            f"{project['name']} entry point not found: {script_path}"
        )

    print(f"Starting {project['name']}...")

    return subprocess.Popen(
        [sys.executable, str(script_path)],
        cwd=project["path"]
    )


def main():
    processess=[]

    try:
        for project in PROJECTS:
            process=start_server(project)
            processess.append(process)
        print("\nBoth servers have been started.")
        print("Press CTRL+C to stop both server.\n")

        while True:
            for process in processess:
                if process.poll() is not None:
                    raise RuntimeError(
                        f"A server stopped unexpectedly (exit code: {process.returncode})."
                    )
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nStopping servers...")

    except Exception as error:
        print(f"\nError:{error}")

    finally:
        for process in processess:
            if process.poll() is None:
                process.terminate()

        for process in processess:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()

        print("All servers stopped")



if __name__=="__main__":
    main()