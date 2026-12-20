@echo off
cd /d %~dp0\..
.venv\Scripts\python.exe scripts/test_rag_real_file.py > results\rag_test_output.txt 2>&1
type results\rag_test_output.txt
