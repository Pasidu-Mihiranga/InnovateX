# Project Sentinel - Retail Intelligence System

## Quick Start

1. Install dependencies: `pip install -r requirements.txt`
2. Start streaming server: `python data/streaming-server/stream_server.py --port 8765 --speed 10 --loop`
3. Run main system: `python src/main.py`
4. Run dashboard: `streamlit run src/dashboard/app.py`

## Automated Demo

```bash
cd evidence/executables
python run_demo.py
```

## Directory Structure

- `src/` - Source code
- `evidence/` - Submission artifacts
- `data/` - Development data (not submitted)
- `tests/` - Unit tests
- `docs/` - Documentation

## Team Information

Update SUBMISSION_GUIDE.md before final submission.
