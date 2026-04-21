@echo off
REM ── Digital Safety Coach — Windows Launcher ───────────────────────────────────
REM Sets thread environment variables to prevent PyTorch deadlock in Streamlit

set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1
set TOKENIZERS_PARALLELISM=false

echo Starting Digital Safety Coach...
echo Open your browser at: http://localhost:8501

streamlit run capstone_streamlit.py --server.fileWatcherType none
