import os
import anthropic
from tools import fetch_arxiv_hep_ex_new

client = anthropic.Anthropic()

tools = [{
    "name": "fetch_arxiv_hep_ex_new",
    "description": "Recupera la lista aggiornata dei nuovi articoli su arXiv hep-ex/new con titolo, abstract e link.",
    "input_schema": {"type": "object", "properties": {}, "required": []}
}]

messages = [
    {"role": "user", "content": "Controlla i nuovi articoli su arXiv hep-ex. Trova quelli che contengono 'Artificial Intelligence' nel titolo o nell'abstract. Per ognuno fornisci: Titolo, Summary (massimo 50 parole) e Link arXiv."}
]

# 1. Prima chiamata
response = client.messages.create(
    model="claude-opus-5-x", # Sostituire con l'ID esatto del modello
    max_tokens=4096,
    tools=tools,
    messages=messages
)

# 2. Controllo se il modello vuole invocare un tool
if response.stop_reason == "tool_use":
    messages.append({"role": "assistant", "content": response.content})
    
    for block in response.content:
        if block.type == "tool_use" and block.name == "fetch_arxiv_hep_ex_new":
            print("[Agente] Eseguo scraping di arXiv...")
            tool_result = fetch_arxiv_hep_ex_new()
            
            messages.append({
                "role": "user",
                "content": [{
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": tool_result
                }]
            })

    # 3. Seconda chiamata per la risposta finale
    final_response = client.messages.create(
        model="claude-opus-5-x",
        max_tokens=4096,
        tools=tools,
        messages=messages
    )
    print("\n--- RISULTATO AGENTE ANTHROPIC ---")
    print(final_response.content[0].text)
