from llm_setup import query as llm_query, semantic_search, load_pdf
import os
import importlib


# ===============================
# CONSTANTES PARA MENSAGENS
# ===============================

INFO = "ℹ️ "
OK = "✅ "
ERROR = "❌ "
ASK = "🧠 "
SEARCH = "🔍 "
UPLOAD = "📤 "
END = "👋 "


# ===============================
# HELP / MANUAL
# ===============================

def print_help() -> None:
    print(f"""
{INFO}Comandos disponíveis:

  help                  - mostra esta ajuda
  search <texto>        - busca semântica nos documentos
  ask <pergunta>        - pergunta ao LLM usando RAG (se houver contexto)
  upload <caminho>      - faz upload e tenta indexar um PDF
  exit | quit | sair    - encerra o programa

Exemplos:
  search energia solar
  ask O que diz o contrato sobre rescisão?
  upload documentos/contrato.pdf
""")


# ===============================
# BUSCA SEMÂNTICA
# ===============================

def do_search(query: str) -> None:
    if semantic_search is None:
        print(ERROR + "Função `semantic_search` não encontrada em `llm_setup`.")
        return

    print(f"{SEARCH}Executando busca semântica...\n")

    try:
        docs = semantic_search(query)
    except Exception as e:
        print(ERROR + f"Erro ao buscar: {e}")
        return

    if not docs:
        print(ERROR + "Nenhum documento relevante foi encontrado.")
        return

    print(OK + f"{len(docs)} documentos encontrados:\n")

    for i, d in enumerate(docs, 1):
        preview = (
            d.get("text") if isinstance(d, dict)
            else getattr(d, "page_content", str(d))
        )
        preview = preview or "(vazio)"

        print(f"[{i}] {preview[:300]}")
        print("-" * 60)


# ===============================
# CONSULTA AO MODELO (ASK)
# ===============================

def do_ask(prompt: str) -> None:
    if llm_query is None:
        print(ERROR + "Função `query` não encontrada em `llm_setup`.")
        return

    print(f"{ASK}Gerando resposta...\n")

    try:
        answer = llm_query(prompt)
    except Exception as e:
        print(ERROR + f"Erro ao consultar o modelo: {e}")
        return

    print("📌 Resposta:\n")
    print(answer)
    print("\n" + "-" * 60 + "\n")


# ===============================
# UPLOAD E INDEXAÇÃO DE PDF
# ===============================

def do_upload(path: str) -> None:
    path = path.strip('"').strip()

    if not os.path.exists(path):
        print(ERROR + f"Arquivo não encontrado: {path}")
        return

    print(f"{UPLOAD}Processando PDF...")

    try:
        saved = load_pdf(file_path=path)
    except Exception as e:
        print(ERROR + f"Erro ao salvar PDF: {e}")
        return

    print(OK + f"PDF salvo em: {saved}")

    # Verificar se existe função index_pdf
    try:
        llm_mod = importlib.import_module("llm_setup")
        index_fn = getattr(llm_mod, "index_pdf", None)
    except Exception as e:
        print(ERROR + f"Erro ao acessar módulo llm_setup: {e}")
        return

    if not callable(index_fn):
        print(INFO + "Função `index_pdf` não encontrada em `llm_setup`.")
        print("Crie uma função index_pdf(path) para indexar automaticamente.")
        return

    print(SEARCH + "Indexando documento...")

    try:
        index_fn(saved)
        print(OK + "Indexação concluída.")
    except Exception as e:
        print(ERROR + f"Erro na indexação: {e}")


# ===============================
# LOOP PRINCIPAL
# ===============================

def main():
    print("\n🤖 Assistente Interativo (RAG + LLM)")
    print(INFO + "Digite `help` para ver os comandos.\n")

    while True:
        try:
            text = input("> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n" + END + "Encerrando.")
            break

        if not text:
            continue

        parts = text.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else ""

        if cmd in ("exit", "quit", "sair"):
            print(END + "Encerrando.")
            break

        elif cmd == "help":
            print_help()

        elif cmd == "search":
            if not arg:
                print(ERROR + "Uso: search <texto>")
            else:
                do_search(arg)

        elif cmd == "ask":
            if not arg:
                print(ERROR + "Uso: ask <texto>")
            else:
                do_ask(arg)

        elif cmd == "upload":
            if not arg:
                print(ERROR + "Uso: upload <caminho_para_pdf>")
            else:
                do_upload(arg)

        else:
            # fallback: tratar como pergunta ao modelo
            do_ask(text)


if __name__ == "__main__":
    main()
