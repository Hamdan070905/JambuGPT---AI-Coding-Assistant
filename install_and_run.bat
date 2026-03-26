@echo off
echo ========================================
echo    HamGPT - Advanced AI Assistant
echo ========================================
echo.
echo Installing dependencies...
echo.

REM Try different pip commands
echo Trying pip install...
pip install flask openai python-dotenv requests flask-cors Pillow SpeechRecognition pyttsx3 2>nul
if %errorlevel% neq 0 (
    echo pip failed, trying python -m pip...
    python -m pip install flask openai python-dotenv requests flask-cors Pillow SpeechRecognition pyttsx3 2>nul
    if %errorlevel% neq 0 (
        echo python -m pip failed, trying py -m pip...
        py -m pip install flask openai python-dotenv requests flask-cors Pillow SpeechRecognition pyttsx3 2>nul
    )
)

echo.
echo Creating .env file...
if not exist .env (
    copy env.example .env
    echo.
    echo IMPORTANT: Please edit .env file and add your OpenAI API key!
    echo Open .env file and replace 'your-openai-api-key-here' with your actual API key.
    echo.
    pause
)

echo.
echo Starting HamGPT...
echo Open your browser and go to: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo.

python app.py
pause


