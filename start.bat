@echo off
title BioTrace - Biodegradation Monitoring and Analysis System
cd /d "%~dp0"
echo Starting BioTrace Dashboard...
echo Local database: data\biotrace.db
echo.
python -m streamlit run app.py --browser.gatherUsageStats false
pause
