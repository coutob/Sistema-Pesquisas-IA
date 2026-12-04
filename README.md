# Catálogo de Produtos com Tags Automáticas (Tabela Hash + IA)

## Visão geral
Este é um pequeno aplicativo de linha de comando escrito em **Python** que demonstra como usar uma **tabela hash** para indexar produtos e buscar por eles usando **tags geradas automaticamente** por um modelo de IA local (Ollama).

- O catálogo começa vazio e todos os produtos e tags são mantidos **apenas na memória** durante a execução – nada é carregado de arquivo nem gravado no disco.
- A busca ordena os resultados por relevância, priorizando os produtos que combinam com mais tags da consulta.
- O programa funciona totalmente offline, desde que o **Ollama** esteja rodando e o modelo `qwen2.5-coder:1.5b` esteja disponível.

## Por que eu fiz isso?
Estou no segundo período do curso de **Sistemas de Informação** e, enquanto aprendia sobre **estruturas de dados**, quis colocar a teoria de tabelas hash em prática. Também foi a primeira vez que configurei o Ollama para gerar sugestões de tags a partir de textos. O objetivo foi unir a teoria (hash) com algo mais “real” (IA).

## Como usar
### Requisitos
1. **Python 3.9+**
2. **Ollama** instalado e rodando localmente (`http://127.0.0.1:11434`).
3. Modelo `qwen2.5-coder:1.5b` (ou outro compatível) instalado no Ollama.

### Passo a passo
```bash
# 1. Clone o repositório (ou copie a pasta)
git clone <seu-repositorio>.git   # ou copie a pasta projeto_ed1
cd projeto_ed1

# 2. Dependências
#    Usa apenas a biblioteca padrão do Python (json, urllib.request, sys, io), nada extra para instalar.

# 3. Certifique-se de que o Ollama está ativo
ollama serve &   # deixa o servidor rodando em background

# 4. Execute o programa
python3 main.py
```

### Menu interativo
```text
1 - Cadastrar produto
2 - Buscar produto
3 - Listar produtos
4 - Ver tabela hash
0 - Sair
```
Todas as operações são temporárias; ao fechar o programa nada é salvo.

## Estrutura de arquivos
```text
projeto_ed1/
├── main.py          # código principal
└── README.md        # este arquivo
```

## Pontos de aprendizagem
- **Tabela hash**: implementei `hash_tag`, `inserir`, `buscar_tag` e `buscar` usando uma tabela de 30 buckets (`tamanho = 30`) com tratamento de colisões por lista dentro de cada bucket e ranqueamento por quantidade de tags encontradas.
- **IA local**: usei a API REST do Ollama (`http://127.0.0.1:11434/api/generate`) com `urllib.request` na função `gerar_tags` para extrair palavras-chave em JSON a partir do nome do produto ou da busca.
- **Persistência zero**: todo o catálogo fica em memória RAM (`produtos` e `tabela`), facilitando testes rápidos sem depender de arquivos externos.
- **Fallback**: quando o Ollama está offline ou não responde, a função `tags_simples` extrai palavras-chave do próprio texto filtrando pontuação e *stopwords*.

---
*Feito por um estudante curioso que ainda tem muito a aprender, mas já deu os primeiros passos na união de estruturas de dados e IA.*
