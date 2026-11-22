import requests
from bs4 import BeautifulSoup
from tqdm import tqdm
import pandas as pd

url = "https://www.residentevildatabase.com/personagens/alex-wesker/"
headers = {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/jxl,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'accept-language': 'en-US,en;q=0.9',
        'cache-control': 'max-age=0',
        'priority': 'u=0, i',
        'referer': 'https://www.residentevildatabase.com/personagens/',
        'sec-ch-ua': '"Chromium";v="158", "Not.A/Brand";v="24", "Google Chrome";v="158"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'document',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-site': 'same-origin',
        'sec-fetch-user': '?1',
        'upgrade-insecure-requests': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36',
        # 'cookie': '_ga=GA1.1.1074303536.1795281290; FCCDCF=%5Bnull%2Cnull%2Cnull%2Cnull%2Cnull%2Cnull%2C%5B%5B32%2C%22%5B%5C%22d9ce6149-b856-4caf-9c24-832d144c67a7%5C%22%2C%5B1795281289%2C907000000%5D%5D%22%5D%5D%5D; _ga_DJLCSW50SC=GS2.1.s1795354020$o2$g1$t1795354052$j60$l0$h0; _ga_D6NF5QC4QT=GS2.1.s1795354021$o2$g1$t1795354052$j29$l0$h0; FCNEC=%5B%5B%22AKsRol-IDs88p45lzZbSrxU230uqhYpVDedJOP47KgNinAIjoxuL-Ae48aIprvJvDiaza6ylgcp_4pC1RwDsH3mKb4oDktFu7Q%3D%3D%22%5D%5D',
}

def get_content(url):
   
    resp = requests.get(url, headers=headers, timeout=10)
    return resp

def get_basic_infos(soup):
    div_page = soup.find("div", class_ = "td-page-content")
    paragrafo = div_page.find_all("p")[1]
    ems = paragrafo.find_all("em")

    # texto solto no <p> (fora dos <em>), tipo "Ano"
    soltos = [t.strip() for t in paragrafo.find_all(string=True, recursive=False)]
    soltos = [t for t in soltos if t]
    inicio = soltos[0] if soltos else ""

    data = {}
    for i in ems:
        chave, valor, *_ = i.text.split(":")
        chave = chave.strip()
        valor = valor.strip()

        # chave começa minúscula = pedaço ficou fora do <em>
        if inicio and chave[0].islower():
            chave = f"{inicio} {chave}"   # "Ano de nascimento"

        data[chave] = valor

    return data

def get_aparicoes(soup):
    
    lis = (soup.find("div", class_ = "td-page-content")
            .find("h4")
            .find_next()
            .find_all("li")        
            )
    aparicoes = [i.text for i in lis]
    return aparicoes

def get_character_info(url):
    resp = get_content(url)
    if resp.status_code != 200:
        print("Não foi possivel obter os dados...")
        return {}

    else:
        soup = BeautifulSoup(resp.text, "html.parser")
        dados_personagem = get_basic_infos(soup)
        dados_personagem["Aparicoes"] = get_aparicoes(soup)

    return dados_personagem

def get_links_characters():
    url = "https://www.residentevildatabase.com/personagens"
    resp = requests.get(url, headers=headers, timeout=10)
    soup_personagens = BeautifulSoup(resp.text, "html.parser")
    ancoras = soup_personagens.find("div", class_="td-page-content").find_all('a')

    links = [i["href"] for i in ancoras]

    return links

def get_data_frame_raw():
    links = get_links_characters()
    data_novo = []
    for i in tqdm(links):

        try:
            d = get_character_info(i)

        except Exception as e:
            print(f"Erro em {i}: {e}")

        d["links"] = i
        nome = i.strip("/").split("/")[-1].replace("-", " ").title()
        d["nome"] = nome
        data_novo.append(d)

    return pd.DataFrame(data_novo)

def pipiline_re():
    df_re = get_data_frame_raw()
    i, j = df_re.shape
    print(f"Dados carregados com sucesso! [{i}] linhas e [{j}] colunas..")
    return df_re


if __name__ == '__main__':
    print("Pipiline começando!!")
    df = pipiline_re()
    print(df.head(5))