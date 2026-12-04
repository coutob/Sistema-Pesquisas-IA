import json
import urllib.request
import sys
import io

# estava dando erro em pesquisas com mais de uma palavra, isso resolveu
sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8', errors='ignore')

tamanho = 30
tabela = [[] for i in range(tamanho)]
produtos = []


# soma o codigo das letras e pega o resto da divisao
def hash_tag(tag):
    soma = 0
    for letra in tag:
        soma += ord(letra)
    return soma % tamanho


# guarda o produto dentro da tag na tabela
def inserir(tag, produto):
    tag = tag.strip().lower()
    pos = hash_tag(tag)
    for item in tabela[pos]:
        if item[0] == tag:  # tag ja existe nesse bucket
            if produto not in item[1]:
                item[1].append(produto)
            return
    tabela[pos].append([tag, [produto]])  # tag nova (ou colisao)


# devolve os produtos de uma tag
def buscar_tag(tag):
    tag = tag.strip().lower()
    pos = hash_tag(tag)
    for item in tabela[pos]:
        if item[0] == tag:
            return item[1]
    return []


# plano B: pega as palavras do proprio texto
def tags_simples(texto):
    palavras = texto.lower().replace(",", " ").replace(".", " ").replace("-", " ").split()
    stopwords = ["para", "com", "sem", "por", "dos", "das", "uma", "uns", "que", "mais", "manga"]
    return [p for p in palavras if len(p) > 2 and p not in stopwords]


# pede pra IA (ollama) gerar as tags
def gerar_tags(texto, max_tags=5):
    prompt = (f"Extraia de 2 a {max_tags} palavras-chave curtas e diretas sobre este produto ou busca: '{texto}'. "
              'Responda SOMENTE em JSON no formato: {"tags": ["tag1", "tag2"]}. '
              "Não inclua explicações ou texto adicional.")
    dados = {"model": "qwen2.5-coder:1.5b", "prompt": prompt,
             "stream": False, "format": "json"}
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate",
                                 data=json.dumps(dados).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    try:
        resp = urllib.request.urlopen(req, timeout=15)
        corpo = json.loads(resp.read().decode("utf-8"))
        # a resposta da IA vem como texto, por isso outro json.loads
        texto_resposta = corpo.get("response", "{}")
        lista = json.loads(texto_resposta).get("tags", [])
        tags = [t.strip().lower() for t in lista if isinstance(t, str) and t.strip()]
        if tags:
            return tags[:max_tags]
    except Exception:
        pass
    # se a IA nao funcionar usa as palavras do texto
    return tags_simples(texto)[:max_tags]


def buscar(tags):
    pontos = {}  # id -> quantidade de tags que bateram
    achados = {}  # id -> produto
    for tag in tags:
        for p in buscar_tag(tag):
            if p["id"] in pontos:
                pontos[p["id"]] += 1
            else:
                pontos[p["id"]] = 1
                achados[p["id"]] = p
    # mais pontos primeiro
    ids = sorted(pontos, key=lambda i: pontos[i], reverse=True)
    return [achados[i] for i in ids]


proximo_id = 1

print("=== CATALOGO COM TABELA HASH ===")
print("Os produtos ficam so na memoria (somem ao fechar o programa)")

while True:
    print("\n1 - Cadastrar produto")
    print("2 - Buscar produto")
    print("3 - Listar produtos")
    print("4 - Ver tabela hash")
    print("0 - Sair\n")
    op = input("Opcao: ")

    if op == "1":
        nome = input("Nome: ")
        print("Gerando tags com a IA...")
        tags = gerar_tags(nome + " ")
        print("Tags:", tags)
        produto = {"id": proximo_id, "nome": nome, "tags": tags}
        proximo_id += 1
        produtos.append(produto)
        for t in tags:
            inserir(t, produto)
        print("Produto cadastrado!")

    elif op == "2":
        consulta = input("O que procura? ")
        tags = gerar_tags(consulta, 4)
        # separa tags com mais de uma palavra (ex: "cafe preto" vira "cafe" e "preto")
        tags = [t for tag in tags for t in tag.split() if t]
        print("Tags da busca:", tags)
        resultado = buscar(tags)
        if len(resultado) == 0:
            print("Nenhum produto encontrado")
        for p in resultado[:10]:
            print("-", p["id"], p["nome"], "|")

    elif op == "3":
        for p in produtos:
            print(p["id"], p["nome"], p["tags"])

    elif op == "4":
        for i in range(tamanho):
            if len(tabela[i]) > 0:
                print("Bucket", i, "->", [item[0] for item in tabela[i]])

    elif op == "0":
        break

    else:
        print("Opcao invalida")
