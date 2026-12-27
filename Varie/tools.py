import requests
from bs4 import BeautifulSoup
import json

def fetch_arxiv_hep_ex_new() -> str:
    """Scarica e parsa le nuove sottomissioni da arXiv hep-ex/new."""
    url = "https://arxiv.org/list/hep-ex/new"
    headers = {'User-Agent': 'Mozilla/5.0 (PhysicsResearchAgent/1.0)'}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    
    soup = BeautifulSoup(response.text, 'html.parser')
    articles = []
    
    # arXiv struttura la lista in coppie <dt> (metadati/link) e <dd> (titolo/abstract)
    dts = soup.find_all('dt')
    dds = soup.find_all('dd')
    
    for dt, dd in zip(dts, dds):
        # Estrae ID e Link
        abs_link = dt.find('a', title='Abstract')
        if not abs_link:
            continue
        arxiv_id = abs_link.text.strip().replace('arXiv:', '')
        link = f"https://arxiv.org{arxiv_id}"
        
        # Estrae Titolo
        title_div = dd.find('div', class_='list-title')
        title = title_div.text.replace('Title:', '').strip() if title_div else ""
        
        # Estrae Abstract
        abstract_p = dd.find('p', class_='mathjax')
        abstract = abstract_p.text.strip() if abstract_p else ""
        
        articles.append({
            "title": title,
            "abstract": abstract,
            "link": link
        })
        
    return json.dumps(articles, ensure_ascii=False)
