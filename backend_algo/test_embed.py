import requests
import numpy as np
import extract as ext

URL = "http://10.176.64.152:11435/v1/embeddings"

MODEL = "bge-m3"
folder_path = "../pdfs"

sentences = ext.extract_pdf(folder_path)

for sentence in sentences:
    response = requests.post(URL, json={
        "model": MODEL,
        "input": sentence,
    }).json()  # 将input中的每条文本转换为向量

for data in response["data"]:
    print(len(data["embedding"]))  # embedding是第i条文本的向量，这里打印向量维度
print()

embeddings = [np.array(data["embedding"]) for data in response["data"]]

for i in range(0, 1):
    for j in range(1, 4):
        print(sentences[i])
        print(sentences[j])
        print('distance:', np.sum((embeddings[i] - embeddings[j])**2))
        print()