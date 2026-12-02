#%%
import requests
import pandas as pd
import datetime
import json
import os
import time


def get_response(**kwargs):
    ##valores nao obrigatórios
    url = "https://www.tabnews.com.br/api/v1/contents"
    resp = requests.get(url, params=kwargs)
    return resp

resp = get_response(page=1, per_page=100, strategy="new")
data = resp.json()

def save_data(data, option='json'):

    now = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S.%f")
    if option == 'json':
        os.makedirs("data/contents/json", exist_ok=True)
        with open(f"data/contents/json/{now}.json", 'w') as open_file:
            json.dump(data, open_file, indent=4)

    elif option == 'dataframe':
        os.makedirs("data/contents/parquet", exist_ok=True)
        df = pd.DataFrame(data)
        df.to_parquet(f"data/contents/parquet/{now}.parquet", index=False)

#%%

def main():
    page = 1
    date_stop = pd.to_datetime('2024-03-01', utc=True)

    while True:
        print(page)
        resp = get_response(page=page, per_page=100, strategy="new")
        if resp.status_code == 200:
            data = resp.json()
            if not data:
                break
            save_data(data)

            date = pd.to_datetime(data[-1]["updated_at"], utc=True)

            if len(data) < 100 or date < date_stop:
                break

            page += 1
            time.sleep(5)
        else:
            time.sleep(60 * 15 )

main()

# %%
