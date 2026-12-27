import os
import anthropic
from tools import fetch_arxiv_hep_ex_new

client = anthropic.Anthropic()

tools = [{
    "name": "fetch_arxiv_hep_ex_new",
    "description": "Recupera la data del bollettino e la lista aggiornata dei nuovi articoli su arXiv hep-ex/new con titolo, abstract e link.",
    "input_schema": {"type": "object", "properties": {}, "required": []}
}]

user_prompt = (
    "Controlla i nuovi articoli su arXiv hep-ex. Riporta innanzitutto la data del bollettino. "
    "Poi trova quelli che contengono 'Artificial Intelligence' nel titolo o nell'abstract. "
    "Per ognuno fornisci: Titolo, Summary (massimo 50 parole) e Link arXiv."
)

messages = [
    {"role": "user", "content": user_prompt}
]

# 1. Prima chiamata con Opus 5.6 e effort medium esplicito
response = client.messages.create(
    model="claude-opus-5-6",
    max_tokens=4096,
    output_config={"effort": "medium"},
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
        model="claude-opus-5-6",
        max_tokens=4096,
        output_config={"effort": "medium"},
        tools=tools,
        messages=messages
    )

    print("\n--- RISULTATO AGENTE ANTHROPIC ---")
    for block in final_response.content:
        if block.type == "text":
            print(block.text)
else:
    print("\n--- RISULTATO AGENTE ANTHROPIC ---")
    for block in response.content:
        if block.type == "text":
            print(block.text)
