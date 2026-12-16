"""CLI do ARA 106 Terminal Amigável."""
import argparse
import json
import sys
from pathlib import Path

from . import core
from .server import PORTA_PADRAO, servir

AJUDA = """ARA 106 · Terminal Amigável — primeiros comandos sem medo.

Um terminal simulado com sistema de arquivos virtual: navegue, leia,
crie pastas e arquivos, procure palavras e ligue comandos com cano —
sem tocar em nenhum arquivo real. Cada comando explica o que fez.

Uso: ara106 <comando> [opções]

Comandos:
  demo                          sessão de demonstração offline
  demo --json                   a mesma demo em JSON
  executar ARQUIVO.json         roda a lista {"comandos": [...]} do arquivo
  executar ARQUIVO.txt          roda um comando por linha
  comandos                      catálogo de comandos com exemplos
  grafico [ARQUIVO]             gera assets/grafico.svg (ou o caminho dado)
  serve [--porta N]             terminal web em 127.0.0.1:1060
  --version / --help

rm e sudo ficam de fora de propósito — e o terminal explica o porquê.
"""


def _ler_comandos(caminho):
    texto = Path(caminho).read_text(encoding="utf-8")
    if caminho.endswith(".json"):
        dados = json.loads(texto)
        if not isinstance(dados, dict) or "comandos" not in dados:
            raise core.ErroTerminal('o JSON precisa ter a chave "comandos"')
        return dados["comandos"]
    return [l.strip() for l in texto.splitlines()
            if l.strip() and not l.strip().startswith("#")]


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(AJUDA)
        return 0
    if argv[0] in ("--version", "version"):
        print(f"ara106 {core.VERSAO}")
        return 0
    comando, resto = argv[0], argv[1:]
    p = argparse.ArgumentParser(prog=f"ara106 {comando}")
    try:
        if comando == "demo":
            d = core.demo()
            if "--json" in resto:
                print(json.dumps({"ok": True, **d}, ensure_ascii=False, indent=2))
            else:
                sys.stdout.write(core.relatorio_demo(d))
        elif comando == "executar":
            p.add_argument("arquivo")
            p.add_argument("--json", action="store_true")
            a = p.parse_args(resto)
            resultado = core.executar_sequencia(_ler_comandos(a.arquivo))
            if a.json:
                print(json.dumps({"ok": True, **resultado}, ensure_ascii=False, indent=2))
            else:
                for r in resultado["resultados"]:
                    print(f"{r['prompt']} {r['comando']}")
                    if r["saida"]:
                        print("\n".join("  " + l for l in r["saida"].splitlines()))
                    print(f"  ↳ {r['explicacao']}")
                print(f"\n{resultado['ok']}/{resultado['total']} comandos deram certo; "
                      f"pasta final: {resultado['cwd_final']}")
        elif comando == "comandos":
            for nome, (resumo, exemplo, _) in core.CATALOGO.items():
                print(f"  {nome:<9} {resumo:<42} ex.: {exemplo}")
        elif comando == "grafico":
            p.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
            a = p.parse_args(resto)
            destino = Path(a.arquivo)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(core.grafico_svg(), encoding="utf-8")
            print(f"gráfico em {destino}")
        elif comando == "serve":
            p.add_argument("--porta", type=int, default=PORTA_PADRAO)
            a = p.parse_args(resto)
            servir(a.porta)
        else:
            print(f"comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except (core.ErroTerminal, OSError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
