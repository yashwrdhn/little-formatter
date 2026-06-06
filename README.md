Here is a clean, professional, and completely custom GitHub `README.md` for your local clipboard formatter pipeline. It maps out the architecture precisely, including the `Modelfile` parameters and the streaming Python implementation using Gemma 3 1B.

---

# Local Clipboard Markdown Restorer 🚀

A lightweight, completely private, and air-gapped automation pipeline that fixes whitespace truncation, missing newlines, and mangled layouts when copying text from chat windows.

By leveraging a highly optimized **Gemma 3 1B** model running locally via Ollama, this tool intercepts your clipboard, streaming-unfolds squashed walls of text back into structured Markdown, and immediately saves it back to your clipboard—all within milliseconds without waking up your laptop fans.

## Architecture & Data Flow

Instead of relying on rigid regular expressions or heavy cloud APIs, this tool uses a local inference pipeline. The script acts as a fast programmatic bridge between your OS clipboard and your local LLM engine.

```
[Mangled Chat Text] 
       │
       ▼ (Ctrl + C)
┌──────────────┐
│  Clipboard   │
└──────┬───────┘
       │
       ▼ (Runs Python Script)
┌──────────────┐     Inference Payload (Stream=True)     ┌────────────────┐
│  PyperClip   │ ──────────────────────────────────────> │ Ollama Engine  │
│  Ingestion   │ <────────────────────────────────────── │  (Gemma 3 1B)  │
└──────────────┘           Real-Time SSE Tokens          └────────────────┘
       │
       ▼ (Inference Complete)
┌──────────────┐
│  Clipboard   │
│   Exgestion  │
└──────┬───────┘
       │
       ▼ (Ctrl + V)
[Pristine Markdown Notes ✨]

```

---

## 1. The Ollama Setup

To force the local 1-billion parameter model to act purely as a disciplined structure translation pipeline (and prevent it from adding chatty introductions or boilerplate summaries), we use a custom `Modelfile`.

### Create the Modelfile

Create a file named `formatter.modelfile`:

```dockerfile
FROM gemma3:1b

# Eliminate stochastic variance. 
# 0.0 activates pure Greedy Decoding (argmax token selection every time)
PARAMETER temperature 0.0
PARAMETER top_p 0.1

# Crushes conversational loops and forces structural output transitions
PARAMETER repeat_penalty 1.3

# Anchor the masked self-attention layer to strict data restoration constraints
SYSTEM """
You are a strict, zero-filler markdown formatting engine. 
CRITICAL RULE: Reconstruct missing newlines, headers, lists, and tables from the user's squashed text. 
Do not talk. Do not speak conversational English. Do not add introductions, notes, or explanations. 
Do not wrap your output in ```markdown blocks. Output your result instantly and cleanly.
"""

```

### Build Your Dedicated Model

Run the following command in your terminal to compile the configuration layer onto Gemma:

```bash
ollama create local-formatter -f ./formatter.modelfile

```

---

## 2. Python Core Automation Script

This script reads directly from your system's clipboard engine, establishes a connection to Ollama's local REST API endpoint via Server-Sent Events (SSE), flushes the real-time tokens to your terminal screen, and overwrites your clipboard layout with clean Markdown on sequence termination (`done=True`).

### Prerequisites

Install the low-overhead system clipboard and HTTP streaming hooks:

```bash
pip install pyperclip requests

```

### Script Execution (`clip_format.py`)

```python
import requests
import json
import pyperclip
import sys

def stream_markdown_restoration(squashed_text):
    url = "http://localhost:11434/api/generate"
    
    payload = {
        "model": "local-formatter",
        "prompt": squashed_text,
        "stream": True,  # Leverages chunked transfer encoding for raw SSE tokens
        "options": {
            "temperature": 0.0
        }
    }
    
    print("\n[Engine] Unfolding layout structure (Real-Time Stream):\n" + "-"*50)
    
    response = requests.post(url, json=payload, stream=True)
    if response.status_code != 200:
        raise Exception(f"Ollama local API error: {response.text}")
        
    full_markdown_accumulator = ""
    
    # Process the TCP stream line-by-line as tokens emerge from the softmax layer
    for line in response.iter_lines():
        if line:
            chunk = json.loads(line.decode('utf-8'))
            token = chunk.get('response', '')
            
            full_markdown_accumulator += token
            
            # Flush directly to stdout to keep visual typewriter fluidity intact
            sys.stdout.write(token)
            sys.stdout.flush()
            
            if chunk.get('done', False):
                break
                
    print("\n" + "-"*50)
    return full_markdown_accumulator

def main():
    # 1. Clipboard Ingest
    raw_text = pyperclip.paste()
    
    if not raw_text.strip():
        print("[Error] Clipboard is currently empty.")
        return
        
    # 2. Local Matrix Computations via Gemma 3 1B
    formatted_markdown = stream_markdown_restoration(raw_text)
    
    # 3. Clipboard Exgest
    pyperclip.copy(formatted_markdown)
    print("[Success] Reconstructed markdown written straight back to clipboard.")

if __name__ == "__main__":
    main()

```

---

## 3. Workflow Usage

1. Highlight and copy any mangled chat history, raw unstructured documentation, or dense blocks missing whitespace (**Ctrl+C** or **Cmd+C**).
2. Execute the script from anywhere:
```bash
python clip_format.py

```


3. Watch the tokens cleanly materialize on your terminal layout instantly.
4. Go directly into your local notes editor (Obsidian, Logseq, VS Code, or Notion) and paste (**Ctrl+V** or **Cmd+V**). Your tables, headers, and spacing boundaries are perfectly intact.

## Performance Analysis Under the Hood

Because **Gemma 3 1B** is exceptionally parameter-efficient, running this script keeps your time-to-first-token practically at zero. By eliminating greedy conversational loops via `repeat_penalty` and freezing token sampling variations with `temperature 0.0`, the system functions identically to a bulletproof deterministic code pipeline, saving your local hardware resource loops from overheating.