"""SENTINEL command line.  python run.py <command>
  data     generate SIMULATED demo data into data/raw (labelled SIMULATED everywhere)
  quality  run data-quality checks on data/raw
  etl      quality gate + build the star-schema warehouse
  train    train and save the ML models
  all      data + etl + train
  demo     reproducible run of the live-demonstration scenario
  schema   dump/validate the live NYC EMS schema (needs internet)
  start    ONE terminal: builds data/models if missing, then starts the API and the dashboard together (Ctrl+C stops both)
  api      start only the FastAPI server   app   start only the Streamlit UI
Real data: see README (scripts in src/data/acquire_*.py), then `python run.py etl && python run.py train`."""
from __future__ import annotations

import subprocess
import sys


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "help"
    if cmd == "data":
        from src.data.simulate import simulate
        print(simulate())
    elif cmd == "quality":
        from src.data.quality import check_raw
        r = check_raw()
        for c in r["checks"]:
            print("PASS" if c["passed"] else "FAIL", c["name"], "-", c["detail"])
        return 0 if r["passed"] else 1
    elif cmd == "etl":
        from src.etl.pipeline import run_etl
        print(run_etl())
    elif cmd == "train":
        from src.models.train import train_all
        train_all()
    elif cmd == "all":
        for c in ("data", "etl", "train"):
            main([argv[0], c])
    elif cmd == "demo":
        from scripts.demo import main as demo
        demo()
    elif cmd == "schema":
        from src.data.acquire_ems import dump_schema
        dump_schema()
    elif cmd == "start":
        return start()
    elif cmd == "api":
        return subprocess.call([sys.executable, "-m", "uvicorn", "backend.main:app", "--port", "8000"])
    elif cmd == "app":
        return subprocess.call([sys.executable, "-m", "streamlit", "run", "frontend/app.py"])
    else:
        print(__doc__)
    return 0


def start() -> int:
    """Runs API + dashboard from one terminal."""
    import time
    import urllib.request

    from src.etl.db import get_engine, is_ready
    from src.models import registry

    if not is_ready(get_engine()) or registry.latest_version() is None:
        print("No warehouse/models yet: building them first (about 30 seconds)...")
        main([sys.argv[0], "all"])
    api = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.main:app", "--port", "8000"])
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen("http://localhost:8000/api/v1/health", timeout=2)
                break
            except Exception:
                time.sleep(1)
        print("\nAPI docs: http://localhost:8000/docs\nDashboard: http://localhost:8501   (press Ctrl+C to stop both)\n")
        app = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "frontend/app.py"])
        app.wait()
    except KeyboardInterrupt:
        pass
    finally:
        for proc in (locals().get("app"), api):
            if proc and proc.poll() is None:
                proc.terminate()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
