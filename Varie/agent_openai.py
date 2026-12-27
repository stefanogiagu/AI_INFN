import os
import json
from openai import OpenAI
from tools import fetch_arxiv_hep_ex_new

client = OpenAI()

# 1. Definizione dello schema del tool (formato Responses API)
tools = [{
    "type": "function",
    "name": "fetch_arxiv_hep_ex_new",
    "description": "Recupera la data del bollettino e la lista aggiornata dei nuovi articoli su arXiv hep-ex/new con titolo, abstract e link.",
    "parameters": {
        "type": "object",
        "properties": {},
        "required": []
    }
}]

# 2. Stesso prompt/istruzioni dello script Anthropic
user_prompt = (
    "Controlla i nuovi articoli su arXiv hep-ex. Riporta innanzitutto la data del bollettino. "
    "Poi trova quelli che contengono 'Artificial Intelligence' nel titolo o nell'abstract. "
    "Per ognuno fornisci: Titolo, Summary (massimo 50 parole) e Link arXiv."
)

# 3. Prima chiamata: il modello decide se invocare il tool con reasoning medium
response = client.responses.create(
    model="gpt-6.3-astra",
    input=user_prompt,
    tools=tools,
    reasoning={"effort": "medium"}
)

# 4. Raccolta ed esecuzione degli eventuali tool richiesti dal modello
tool_outputs = []
for item in response.output:
    if item.type == "function_call" and item.name == "fetch_arxiv_hep_ex_new":
        print("[Agente] Eseguo scraping di arXiv...")
        tool_result = fetch_arxiv_hep_ex_new()
        tool_outputs.append({
            "type": "function_call_output",
            "call_id": item.call_id,
            "output": str(tool_result)
        })

# 5. Seconda chiamata: il modello elabora i dati ricevuti dal tool
if tool_outputs:
    final_response = client.responses.create(
        model="gpt-6.3-astra",
        previous_response_id=response.id,
        input=tool_outputs,
        tools=tools,
        reasoning={"effort": "medium"}
    )
    print("\n--- RISULTATO AGENTE OPENAI ---")
    print(final_response.output_text)
else:
    print("\n--- RISULTATO AGENTE OPENAI ---")
    print(response.output_text)
