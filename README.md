# Write To Code

Write To Code is a Windows keyboard automation tool that sends prompts to Google's Gemini API and types the generated code at the current cursor position.

## Features

- Captures prompts using keyboard shortcuts.
- Sends prompts to Gemini and removes surrounding Markdown code fences.
- Types generated code automatically at the current cursor position.
- Uses a background queue so prompts can be processed while the app runs.
- Supports pausing or resuming automatic typing.

## Requirements

- Windows
- Python 3.10 or newer
- A Google Gemini API key
- The following Python packages:
  - `keyboard`
  - `pyautogui`
  - `python-dotenv`
  - `google-genai`

## Installation

1. Clone or download this repository.
2. Install the required packages:

   ```powershell
   pip install keyboard pyautogui python-dotenv google-genai
   ```

3. Create a `.env` file in the project directory:

   ```env
   GEMINI_API_KEY=your_api_key_here
   GEMINI_MODEL=gemini-3.5-flash-lite
   ```

   `GEMINI_MODEL` is optional and defaults to `gemini-3.5-flash-lite`.

## Running

Run the application from PowerShell:

```powershell
python main.pyw
```

The keyboard listener starts immediately. Keep the application running while you use the shortcuts.

## Keyboard Controls

| Shortcut | Action |
| --- | --- |
| `|||` or `\\\` | Start recording a prompt |
| `???` or `///` | Finish the prompt and send it to Gemini |
| `` ` `` or `~` | Pause or resume automatic typing |
| `Esc` | Exit the application |

To enter a prompt, start recording, type the prompt, and then use one of the stop shortcuts. The generated code is typed at the active cursor position.

## Environment Variables

- `GEMINI_API_KEY` - Required Gemini API key.
- `GEMINI_MODEL` - Optional Gemini model name.

The `.env` file is ignored by Git so your API key is not committed.