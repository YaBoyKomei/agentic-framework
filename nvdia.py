
import requests, base64 , json


def chat(prompt):
  invoke_url = "https://integrate.api.nvidia.com/v1/chat/completions"
  stream = True


  headers = {
    "Authorization": "Bearer api_key_goes_here",
    "Accept": "text/event-stream" if stream else "application/json"
  }

  payload = {
    "model": "openai/gpt-oss-120b",
    "messages": [{"role":"system","content":str(prompt)}],
    "max_tokens": 16384,
    "temperature": 0.30,
    "top_p": 1.00,
    "stream": stream,
    "chat_template_kwargs": {"thinking":True},
  }



  response = requests.post(invoke_url, headers=headers, json=payload)
  full_response = ""

  for line in response.iter_lines():
      if line:
          # Decode the byte line into a standard string
          decoded_line = line.decode('utf-8').strip()
          
          if decoded_line.startswith("data: "):
              decoded_line = decoded_line[6:]
              
          if not decoded_line or decoded_line == "[DONE]":
              continue
              
          try:
              chunk_data = json.loads(decoded_line)
              choices = chunk_data.get("choices", [])
              if choices:
                  delta = choices[0].get("delta", {})
                  content = delta.get("content")
                  if content:
                      full_response += content
                      
          except json.JSONDecodeError:
              continue
  return full_response
