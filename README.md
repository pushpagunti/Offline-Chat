# Phi Offline Chat & Reminder Bot

A local, offline AI assistant powered by Microsoft's **Phi-3 Mini** model. It features a modern web interface and can help you with tasks and set reminders.

## Features
- **Offline Intelligence**: Runs entirely on your machine using the Phi-3 model.
- **Natural Conversation**: Chat about various topics.
- **Smart Reminders**: Ask the bot to set reminders (e.g., "Remind me to call John in 10 minutes") and it will track them.
- **Privacy Focused**: No data leaves your computer.

## Setup

1. **Install Dependencies**:
   Ensure you have Python installed. Then run:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: For GPU acceleration, ensure you have the correct version of PyTorch installed from [pytorch.org](https://pytorch.org/).*

2. **Run the Application**:
   Double-click `run.bat` or execute:
   ```bash
   python main.py
   ```

3. **First Run**:
   The first time you run the application, it will download the Phi-3 model (approx. 4GB). This may take some time depending on your internet connection.

4. **Access**:
   Open your browser and navigate to: [http://127.0.0.1:8000](http://127.0.0.1:8000)

## Usage

- **Chat**: Type in the box and press Enter.
- **Reminders**: Try saying "Remind me to take a break at 2023-10-27T15:30:00" (or ask the bot to calculate the time for you, e.g., "Set a reminder for 5pm today to buy milk").
  - *Note*: The current bot is strict about parsing; ensure the bot confirms the reminder with a ✅.

## customization
- Edit `static/style.css` to change the look.
- Modify `chat_engine.py` to change the system prompt or model parameters.
