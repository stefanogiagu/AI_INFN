import os
import json
from openai import OpenAI
from tools import fetch_arxiv_hep_ex_new

client = OpenAI()

# Definizione dello schema del tool per l'API
tools = [{
    "type": "function",
    "function": {
        "name": "fetch_arxiv_hep_ex_new",
        "description": "Recupera la lista aggiornata dei nuovi articoli su arXiv hep-ex/new con titolo, abstract e link.",
        "parameters": {"type": "object", "properties": {}, "required": []}
    }
}]

messages = [
    {"role": "system", "content": "Sei un ricercatore di fisica. Usa gli strumenti forniti per rispondere con precisione."},
    {"role": "user", "content": "Controlla i nuovi articoli su arXiv hep-ex. Trova quelli che contengono 'Artificial Intelligence' nel titolo o nell'abstract. Per ognuno fornisci: Titolo, Summary (massimo 50 parole) e Link arXiv."}
]

# 1. Prima chiamata: il modello decide di usare il tool
response = client.chat.completions.create(
    model="astra-6.3", # Sostituire con l'ID esatto del modello disponibile nel proprio account
    messages=messages,
    tools=tools,
    tool_choice="auto"
)

response_message = response.choices[0].message
messages.append(response_message)

# 2. Esecuzione del tool richiesto dal modello
if response_message.tool_calls:
    for tool_call in response_message.tool_calls:
        if tool_call.function.name == "fetch_arxiv_hep_ex_new":
            print("[Agente] Eseguo scraping di arXiv...")
            tool_result = fetch_arxiv_hep_ex_new()
            messages.append({
                "tool_call_id": tool_call.id,
                "role": "tool",
                "name": "fetch_arxiv_hep_ex_new",
                "content": tool_result
            })

    # 3. Seconda chiamata: il modello elabora i dati ricevuti dal tool
    final_response = client.chat.completions.create(
        model="astra-6.3",
        messages=messages
    )
    print("\n--- RISULTATO AGENTE OPENAI ---")
    print(final_response.choices[0].message.content)
