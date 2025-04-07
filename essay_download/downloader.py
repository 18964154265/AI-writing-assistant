import requests

def download_paper(url: str, save_path: str):
    response = requests.get(url)
    if response.status_code == 200:
        with open(save_path, 'wb') as f:
            f.write(response.content)
        print(f"论文下载成功: {save_path}")
        return save_path
    else:
        print("下载失败")
        return None
