import os
import json
from openai import OpenAI
from tools import fetch_arxiv_hep_ex_new

# Connessione al server locale Ollama su MacBook Pro (Apple Silicon)
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"  # Chiave dummy richiesta dall'SDK OpenAI
)

# 1. Definizione dello schema del tool (identico a OpenAI, formato Chat Completions)
tools = [{
    "type": "function",
    "function": {
        "name": "fetch_arxiv_hep_ex_new",
        "description": "Recupera la data del bollettino e la lista aggiornata dei nuovi articoli su arXiv hep-ex/new con titolo, abstract e link.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
}]

# 2. Stesso identico prompt usato nello script OpenAI e Anthropic
user_prompt = (
    "Controlla i nuovi articoli su arXiv hep-ex. Riporta innanzitutto la data del bollettino. "
    "Poi trova quelli che contengono 'Artificial Intelligence' nel titolo o nell'abstract. "
    "Per ognuno fornisci: Titolo, Summary (massimo 50 parole) e Link arXiv."
)

messages = [
    {"role": "user", "content": user_prompt}
]

# 3. Prima chiamata: il modello decide se invocare il tool
response = client.chat.completions.create(
    model="qwen3.8:27b-q4_K_M",
    messages=messages,
    tools=tools,
    temperature=0.1,
    extra_body={"options": {"num_ctx": 32768}}  # Evita il troncamento della lista abstract
)

msg = response.choices[0].message
messages.append(msg)

# 4. Raccolta ed esecuzione degli eventuali tool richiesti dal modello
if msg.tool_calls:
    for tool_call in msg.tool_calls:
        if tool_call.function.name == "fetch_arxiv_hep_ex_new":
            print("[Agente Locale] Eseguo scraping di arXiv...")
            tool_result = fetch_arxiv_hep_ex_new()
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(tool_result)
            })

    # 5. Seconda chiamata: il modello elabora i dati ricevuti dal tool
    final_response = client.chat.completions.create(
        model="qwen3.8:27b-q4_K_M",
        messages=messages,
        tools=tools,
        temperature=0.1,
        extra_body={"options": {"num_ctx": 32768}}
    )
    print("\n--- RISULTATO AGENTE LOCALE (QWEN 3.8 27B) ---")
    print(final_response.choices[0].message.content)
else:
    print("\n--- RISULTATO AGENTE LOCALE (QWEN 3.8 27B) ---")
    print(msg.content)
