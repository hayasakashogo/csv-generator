from __future__ import annotations

import os
import subprocess
import sys
import time
import webbrowser

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
DIST_DIR = os.path.join(FRONTEND_DIR, "dist")


def build_frontend() -> None:
    if not os.path.exists(os.path.join(FRONTEND_DIR, "node_modules")):
        print("npm install を実行しています...")
        subprocess.run(["npm", "install"], cwd=FRONTEND_DIR, check=True)
    print("フロントエンドをビルドしています...")
    subprocess.run(["npm", "run", "build"], cwd=FRONTEND_DIR, check=True)
    print("ビルド完了。")


def main() -> None:
    if not os.path.exists(DIST_DIR):
        build_frontend()

    print("\nhttp://localhost:8000 でサーバーを起動しています...")
    time.sleep(0.5)
    webbrowser.open("http://localhost:8000")

    subprocess.run(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "api:app",
            "--host",
            "0.0.0.0",
            "--port",
            "8000",
            "--reload",
        ],
        cwd=BASE_DIR,
    )


if __name__ == "__main__":
    main()
