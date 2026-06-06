import requests
import json
import pyperclip
import sys

def stream_markdown_from_qwen(squashed_text):
    url = "http://localhost:11434/api/generate"
    
    system_prompt = (
        "You are a strict markdown formatting engine. Reconstruct the missing newlines, "
        "headers, lists, and tables from the squashed text. Do not add any introductory text, "
        "do not add explanations, and do not wrap your output in ```markdown blocks. "
        "Ensure all markdown tables have valid, matching column counts."
    )
    
    payload = {
        "model": "gemma3:1b",
        "prompt": f"{system_prompt}\n\nInput Text:\n{squashed_text}",
        "stream": True,  # flip the architecture switch to stream
        "options": {
            "temperature": 0.0,
            "top_p": 0.1
        }
    }
    
    print("Processing text (Streaming response):\n" + "-"*40)
    
    # Open the connection with stream=True
    response = requests.post(url, json=payload, stream=True)
    
    if response.status_code != 200:
        raise Exception(f"Ollama API Error: {response.text}")
        
    full_response_text = ""
    
    # Iterate over the server-sent events line by line
    for line in response.iter_lines():
        if line:
            # Parse the JSON chunk sent by Ollama
            chunk = json.loads(line.decode('utf-8'))
            token = chunk.get('response', '')
            
            # Append token to our final string accumulator
            full_response_text += token
            
            # Flush the token directly to stdout in real-time
            sys.stdout.write(token)
            sys.stdout.flush()
            
            # Check if the model hit the EOS token or max length
            if chunk.get('done', False):
                break
                
    print("\n" + "-"*40)
    return full_response_text

def main():
    raw_text = pyperclip.paste()
    
    if not raw_text.strip():
        print("Clipboard is empty!")
        return
        
    # The function now streams to the screen while recording the output
    formatted_markdown = stream_markdown_from_qwen(raw_text)
    
    # Copy the completely aggregated string back to clipboard at the end
    pyperclip.copy(formatted_markdown)
    print("Success! Pristine markdown copied back to clipboard.")

if __name__ == "__main__":
    main()