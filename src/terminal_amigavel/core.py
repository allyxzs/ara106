"""Núcleo do ARA 106 Terminal Amigável.

Um terminal de mentirinha, mas com comandos de verdade: sistema de
arquivos virtual em memória, navegação, leitura, criação de pastas e
arquivos, busca de texto, redirecionamento (``>``/``>>``) e cano
(``|``) entre comandos. Nada toca o disco real — é um quintal seguro
para ganhar confiança na linha de comando. Cada comando responde
com a saída E com uma explicação em português do que acabou de
acontecer. ``rm`` e ``sudo`` são recusados com carinho e explicação.
"""
import copy
import difflib
import shlex

VERSAO = "1.0.0"
DATA_REFERENCIA = "2026-12-16"
USUARIO = "voce"
MAQUINA = "ara106"
CASA = ["home", USUARIO]


class ErroTerminal(Exception):
    """Erro amigável, já em português claro."""


# Catálogo: nome -> (resumo, exemplo, explicação)
CATALOGO = {
    "pwd": ("mostra onde você está", "pwd",
            "pwd = print working directory: imprime a pasta atual. É o seu \"onde estou?\"."),
    "ls": ("lista o que há na pasta", "ls documentos",
           "ls = list: lista arquivos e pastas. Pastas terminam com / para você reconhecer."),
    "cd": ("entra numa pasta (cd .. volta)", "cd documentos",
           "cd = change directory: muda de pasta. cd .. sobe um nível e cd sozinho volta para casa."),
    "cat": ("mostra o conteúdo de um arquivo", "cat boas-vindas.txt",
            "cat despeja o texto do arquivo na tela. Serve para ler arquivos curtos."),
    "echo": ("escreve um texto (ou grava com >)", "echo olá > ola.txt",
             "echo repete o texto. Com > ele grava num arquivo; com >> acrescenta no fim."),
    "mkdir": ("cria uma pasta nova", "mkdir treino",
              "mkdir = make directory: cria a pasta com o nome que você der."),
    "touch": ("cria um arquivo vazio", "touch notas.txt",
              "touch cria o arquivo vazio se ele não existir — ou só \"encosta\" nele se já existir."),
    "grep": ("procura uma palavra num arquivo", "grep cenoura receita-de-bolo.txt",
             "grep filtra as linhas que contêm a palavra procurada. Ótimo para arquivos longos."),
    "wc": ("conta linhas, palavras e letras", "wc lista-de-compras.txt",
           "wc = word count: conta linhas, palavras e caracteres do arquivo."),
    "head": ("mostra só o começo do arquivo", "head -n 3 lista-de-compras.txt",
             "head mostra as primeiras linhas (5 por padrão) sem despejar o arquivo inteiro."),
    "tree": ("desenha a árvore de pastas", "tree",
             "tree desenha pastas e arquivos como galhos, para enxergar a estrutura de uma vez."),
    "history": ("mostra os comandos já digitados", "history",
                "history lista o que você já digitou nesta sessão — no terminal real, a seta ↑ também traz de volta."),
    "whoami": ("diz quem você é aqui", "whoami",
               "whoami responde o nome do usuário da sessão. Aqui é você, sem senha nenhuma."),
    "date": ("mostra a data (relógio da simulação)", "date",
             "date mostra data e hora. Aqui o relógio é o da simulação, fixo para a demo ser sempre igual."),
    "clear": ("limpa a tela", "clear",
              "clear limpa a janela. Os comandos continuam no history, nada se perde."),
    "help": ("lista os comandos que existem", "help",
             "help é o mapa do quintal: todos os comandos desta simulação, com exemplo de cada um."),
}

ALIASES = {"ajuda": "help", "historico": "history", "arvore": "tree",
           "limpar": "clear", "quem": "whoami"}

CONQUISTAS = [
    ("primeiros-passos", "Primeiros passos", "descobrir onde você está (pwd)", {"pwd"}),
    ("olhar-ao-redor", "Olhar ao redor", "listar uma pasta (ls)", {"ls"}),
    ("entrar-e-sair", "Entrar e sair", "mudar de pasta (cd)", {"cd"}),
    ("leitor", "Leitor", "ler um arquivo (cat)", {"cat"}),
    ("construtor", "Construtor", "criar pasta ou arquivo (mkdir/touch)", {"mkdir", "touch"}),
    ("escritor", "Escritor", "gravar texto num arquivo (echo >)", {"echo>"}),
    ("detetive", "Detetive", "procurar palavra num texto (grep)", {"grep"}),
    ("encanador", "Encanador", "ligar dois comandos com cano (|)", {"|"}),
]


def sistema_inicial():
    """A árvore virtual de partida (cópia nova a cada sessão)."""
    return {
        "home": {
            USUARIO: {
                "boas-vindas.txt": (
                    "Bem-vindo ao Terminal Amigável!\n"
                    "Aqui nada quebra: é um quintal seguro para treinar.\n"
                    "Digite help para ver os comandos e ls para olhar ao redor.\n"
                ),
                "lista-de-compras.txt": (
                    "café\nleite\npão de queijo\ncenoura\nchocolate\n"
                    "ovos\nfarinha\n"
                ),
                "documentos": {
                    "receita-de-bolo.txt": (
                        "Bolo de cenoura\n"
                        "3 cenouras médias\n"
                        "4 ovos\n"
                        "2 xícaras de açúcar\n"
                        "2 e 1/2 xícaras de farinha\n"
                        "1 colher de fermento\n"
                        "Cobertura: chocolate derretido por cima.\n"
                    ),
                    "ideias.txt": (
                        "aprender o terminal\n"
                        "organizar as fotos\n"
                        "fazer backup no domingo\n"
                    ),
                },
                "fotos": {
                    "praia-2026.txt": "(aqui moraria uma foto da praia)\n",
                    "aniversario.txt": "(aqui moraria uma foto de aniversário)\n",
                },
                "projetos": {
                    "meu-primeiro-projeto": {
                        "README.txt": "Meu primeiro projeto. Começou no terminal.\n",
                    },
                },
            },
        },
    }


class Sessao:
    """Uma sessão do terminal virtual: pasta atual, arquivos, histórico."""

    def __init__(self):
        self.fs = sistema_inicial()
        self.cwd = list(CASA)
        self.historico = []
        self.feitos = set()

    # ---------- caminhos ----------
    def caminho_texto(self, partes=None):
        partes = self.cwd if partes is None else partes
        return "/" + "/".join(partes)

    def prompt(self):
        onde = "~" if self.cwd == CASA else self.caminho_texto().replace(
            "/home/" + USUARIO, "~", 1)
        return f"{USUARIO}@{MAQUINA}:{onde}$"

    def _resolver(self, alvo):
        if alvo in ("~", "~/"):
            return list(CASA)
        if alvo.startswith("~/"):
            partes = list(CASA) + alvo[2:].split("/")
        elif alvo.startswith("/"):
            partes = alvo.split("/")
        else:
            partes = list(self.cwd) + alvo.split("/")
        limpo = []
        for p in partes:
            if p in ("", "."):
                continue
            if p == "..":
                if limpo:
                    limpo.pop()
            else:
                limpo.append(p)
        return limpo

    def _no(self, partes):
        no = self.fs
        for p in partes:
            if not isinstance(no, dict) or p not in no:
                return None
            no = no[p]
        return no

    def _pasta_atual(self):
        return self._no(self.cwd)

    # ---------- execução ----------
    def executar(self, linha):
        """Executa uma linha e devolve saída + explicação (nunca levanta)."""
        linha = (linha or "").strip()
        prompt_antes = self.prompt()
        base = {"comando": linha, "prompt": prompt_antes, "ok": True,
                "saida": "", "explicacao": "", "dica": ""}
        if not linha:
            base["explicacao"] = "Linha vazia: o terminal só esperou. Sem problema nenhum."
            return self._fechar(base)
        self.historico.append(linha)
        try:
            saida, explicacao, dica, limpar = self._executar_linha(linha)
            base.update(saida=saida, explicacao=explicacao, dica=dica)
            if limpar:
                base["limpar"] = True
        except ErroTerminal as e:
            base.update(ok=False, saida=f"ops: {e}",
                        explicacao="Nada quebrou — o terminal só não entendeu o pedido.",
                        dica="Digite help para ver os comandos, ou ls para olhar ao redor.")
        return self._fechar(base)

    def _fechar(self, resultado):
        resultado["cwd"] = self.caminho_texto()
        resultado["prompt_depois"] = self.prompt()
        resultado["conquistas"] = self.conquistas()
        return resultado

    def conquistas(self):
        return [
            {"id": cid, "nome": nome, "descricao": desc,
             "feita": bool(precisa & self.feitos)}
            for cid, nome, desc, precisa in CONQUISTAS
        ]

    def _executar_linha(self, linha):
        # Cano: a saída de um comando vira a entrada do próximo.
        if "|" in linha:
            pedacos = [p.strip() for p in linha.split("|")]
            if any(not p for p in pedacos):
                raise ErroTerminal("o cano | precisa de um comando de cada lado")
            entrada = None
            explicacoes = []
            for pedaco in pedacos:
                saida, explicacao, _, _ = self._executar_simples(pedaco, entrada)
                entrada = saida
                explicacoes.append(explicacao)
            self.feitos.add("|")
            return (entrada,
                    "Cano (|): a saída do primeiro comando virou a entrada do próximo. "
                    + explicacoes[-1],
                    "Experimente: cat lista-de-compras.txt | grep café", False)
        return self._executar_simples(linha, None)

    def _executar_simples(self, linha, entrada):
        try:
            tokens = shlex.split(linha)
        except ValueError:
            raise ErroTerminal("aspas sem fechar — confira o comando")
        if not tokens:
            return "", "", "", False
        nome = ALIASES.get(tokens[0].lower(), tokens[0].lower())
        args = tokens[1:]

        if nome in ("rm", "rmdir", "del"):
            raise ErroTerminal(
                "aqui a gente não apaga nada. No terminal de verdade, rm apaga "
                "sem lixeira e sem desfazer — por isso ele fica de fora do treino")
        if nome == "sudo":
            raise ErroTerminal(
                "sudo é a chave-mestra do sistema; neste quintal ela não é "
                "necessária para nada. Respire: você já pode tudo aqui dentro")
        if nome in ("exit", "sair", "quit"):
            return ("", "No terminal de verdade, exit fecha a janela. "
                    "Aqui a janela continua aberta para você treinar mais.",
                    "Quando quiser recomeçar do zero, recarregue a página.", False)
        if nome not in CATALOGO:
            parecidos = difflib.get_close_matches(nome, list(CATALOGO) + list(ALIASES), n=1, cutoff=0.5)
            sugestao = f" Você quis dizer {parecidos[0]}?" if parecidos else ""
            raise ErroTerminal(f"não conheço o comando {nome!r}.{sugestao}")

        metodo = getattr(self, "_cmd_" + nome)
        saida, dica = metodo(args, entrada)
        self.feitos.add(nome)
        return saida, CATALOGO[nome][2], dica, nome == "clear"

    # ---------- comandos ----------
    def _cmd_help(self, args, entrada):
        linhas = ["Comandos deste quintal (todos seguros, nada sai daqui):", ""]
        for nome, (resumo, exemplo, _) in CATALOGO.items():
            linhas.append(f"  {nome:<9} {resumo:<42} ex.: {exemplo}")
        linhas.append("")
        linhas.append("Truques: > grava num arquivo, >> acrescenta, | liga dois comandos.")
        return "\n".join(linhas), "Comece com pwd e ls — são os dois primeiros passos de qualquer sessão."

    def _cmd_pwd(self, args, entrada):
        return self.caminho_texto(), "O ~ nos prompts é apelido da sua pasta casa: " + self.caminho_texto(CASA)

    def _cmd_ls(self, args, entrada):
        alvo = args[0] if args else None
        partes = self._resolver(alvo) if alvo else list(self.cwd)
        no = self._no(partes)
        if no is None:
            raise ErroTerminal(f"não achei {alvo!r} — confira o nome com ls")
        if isinstance(no, str):
            return alvo, "Isso é um arquivo; para ler o conteúdo, use cat."
        nomes = sorted(no, key=lambda n: (isinstance(no[n], str), n))
        if not nomes:
            return "(pasta vazia)", "Pasta vazia também é resposta. mkdir cria uma pasta nova aqui dentro."
        return ("  ".join(n + ("/" if isinstance(no[n], dict) else "") for n in nomes),
                "Nomes com / no fim são pastas: dá para entrar nelas com cd.")

    def _cmd_cd(self, args, entrada):
        if not args:
            self.cwd = list(CASA)
            return "", "cd sozinho volta para casa (~), de onde você estiver."
        partes = self._resolver(args[0])
        no = self._no(partes)
        if no is None:
            raise ErroTerminal(f"não existe a pasta {args[0]!r} aqui — ls mostra o que há")
        if isinstance(no, str):
            raise ErroTerminal(f"{args[0]!r} é um arquivo, não uma pasta; para ler, cat {args[0]}")
        self.cwd = partes
        return "", "Confira onde você chegou com pwd, e o que há aqui com ls."

    def _ler_arquivo(self, nome):
        partes = self._resolver(nome)
        no = self._no(partes)
        if no is None:
            raise ErroTerminal(f"não achei o arquivo {nome!r} — ls mostra os nomes certos")
        if isinstance(no, dict):
            raise ErroTerminal(f"{nome!r} é uma pasta; entre com cd {nome} ou liste com ls {nome}")
        return no

    def _cmd_cat(self, args, entrada):
        if entrada is not None and not args:
            return entrada, "cat também mostra o que veio pelo cano."
        if not args:
            raise ErroTerminal("cat precisa do nome do arquivo: cat boas-vindas.txt")
        return self._ler_arquivo(args[0]).rstrip("\n"), "Arquivo longo demais? head mostra só o começo."

    def _cmd_echo(self, args, entrada):
        if ">>" in args or ">" in args:
            marca = ">>" if ">>" in args else ">"
            i = args.index(marca)
            texto = " ".join(args[:i])
            if i + 1 >= len(args):
                raise ErroTerminal(f"depois do {marca} vem o nome do arquivo: echo olá {marca} ola.txt")
            nome = args[i + 1]
            partes = self._resolver(nome)
            pai = self._no(partes[:-1])
            if not isinstance(pai, dict):
                raise ErroTerminal(f"a pasta de {nome!r} não existe — crie com mkdir antes")
            if isinstance(pai.get(partes[-1]), dict):
                raise ErroTerminal(f"{nome!r} é uma pasta; escolha um nome de arquivo")
            if marca == ">>" and partes[-1] in pai:
                pai[partes[-1]] += texto + "\n"
                acao = "acrescentei no fim de"
            else:
                pai[partes[-1]] = texto + "\n"
                acao = "gravei em"
            self.feitos.add("echo>")
            return "", f"Pronto: {acao} {nome}. Confira com cat {nome}."
        return " ".join(args), "Com > no fim, o echo grava num arquivo em vez de mostrar na tela."

    def _cmd_mkdir(self, args, entrada):
        if not args:
            raise ErroTerminal("mkdir precisa de um nome: mkdir treino")
        partes = self._resolver(args[0])
        pai = self._no(partes[:-1])
        if not isinstance(pai, dict):
            raise ErroTerminal(f"a pasta-mãe de {args[0]!r} não existe")
        if partes[-1] in pai:
            raise ErroTerminal(f"já existe {args[0]!r} aqui — ls confirma")
        pai[partes[-1]] = {}
        return "", f"Pasta {args[0]} criada. Entre nela com cd {args[0]}."

    def _cmd_touch(self, args, entrada):
        if not args:
            raise ErroTerminal("touch precisa de um nome: touch notas.txt")
        partes = self._resolver(args[0])
        pai = self._no(partes[:-1])
        if not isinstance(pai, dict):
            raise ErroTerminal(f"a pasta-mãe de {args[0]!r} não existe")
        if partes[-1] in pai:
            return "", f"{args[0]} já existia; touch só encostou nele, sem apagar nada."
        pai[partes[-1]] = ""
        return "", f"Arquivo vazio {args[0]} criado. Escreva nele com echo texto > {args[0]}."

    def _texto_de(self, args, entrada, comando):
        """Texto vindo de arquivo (último argumento) ou do cano."""
        if entrada is not None:
            return entrada, None
        if not args:
            raise ErroTerminal(f"{comando} precisa de um arquivo (ou de um cano |)")
        return self._ler_arquivo(args[-1]), args[-1]

    def _cmd_grep(self, args, entrada):
        if not args:
            raise ErroTerminal("grep precisa da palavra: grep cenoura receita-de-bolo.txt")
        termo = args[0]
        resto = args[1:]
        texto, _ = self._texto_de(resto, entrada, "grep")
        achadas = [l for l in texto.splitlines() if termo.lower() in l.lower()]
        if not achadas:
            return f"(nenhuma linha com {termo!r})", "grep não diferencia maiúsculas aqui; tente uma palavra mais curta."
        return "\n".join(achadas), f"{len(achadas)} linha(s) com {termo!r}."

    def _cmd_wc(self, args, entrada):
        texto, nome = self._texto_de(args, entrada, "wc")
        linhas = len(texto.splitlines())
        palavras = len(texto.split())
        letras = len(texto)
        rotulo = f" {nome}" if nome else ""
        return (f"{linhas} linhas, {palavras} palavras, {letras} caracteres{rotulo}",
                "No terminal real a saída é só os três números; aqui eles vêm com nome.")

    def _cmd_head(self, args, entrada):
        n = 5
        resto = list(args)
        if "-n" in resto:
            i = resto.index("-n")
            try:
                n = int(resto[i + 1])
            except (IndexError, ValueError):
                raise ErroTerminal("head -n precisa de um número: head -n 3 arquivo.txt")
            resto = resto[:i] + resto[i + 2:]
        texto, _ = self._texto_de(resto, entrada, "head")
        return "\n".join(texto.splitlines()[:n]), f"Mostrei só as primeiras {n} linhas."

    def _cmd_tree(self, args, entrada):
        linhas = [self.caminho_texto()]

        def desenhar(no, prefixo):
            nomes = sorted(no, key=lambda n: (isinstance(no[n], str), n))
            for i, nome in enumerate(nomes):
                ultimo = i == len(nomes) - 1
                galho = "└── " if ultimo else "├── "
                eh_pasta = isinstance(no[nome], dict)
                linhas.append(prefixo + galho + nome + ("/" if eh_pasta else ""))
                if eh_pasta:
                    desenhar(no[nome], prefixo + ("    " if ultimo else "│   "))

        desenhar(self._pasta_atual(), "")
        return "\n".join(linhas), "A árvore inteira da pasta atual, de uma vez."

    def _cmd_history(self, args, entrada):
        if not self.historico:
            return "(nada ainda)", "Digite qualquer comando e ele aparece aqui."
        return ("\n".join(f"{i + 1:>3}  {c}" for i, c in enumerate(self.historico)),
                "No terminal real, a seta ↑ traz o comando anterior de volta.")

    def _cmd_whoami(self, args, entrada):
        return USUARIO, "É você — sem senha, sem conta, sem nuvem."

    def _cmd_date(self, args, entrada):
        return (f"quarta-feira, 16 de dezembro de 2026 (relógio da simulação, {DATA_REFERENCIA})",
                "O relógio aqui é fixo para a demonstração ser sempre igual.")

    def _cmd_clear(self, args, entrada):
        return "", "Tela limpa. O history guarda tudo o que você digitou."


def executar_sequencia(comandos):
    """Roda uma lista de comandos numa sessão nova (determinístico)."""
    if not isinstance(comandos, list) or not all(isinstance(c, str) for c in comandos):
        raise ErroTerminal('informe "comandos" como lista de textos')
    if len(comandos) > 100:
        raise ErroTerminal("no máximo 100 comandos por vez neste quintal")
    sessao = Sessao()
    resultados = [sessao.executar(c) for c in comandos]
    return {
        "resultados": resultados,
        "conquistas": sessao.conquistas(),
        "cwd_final": sessao.caminho_texto(),
        "total": len(resultados),
        "ok": sum(1 for r in resultados if r["ok"]),
    }


COMANDOS_DEMO = [
    "pwd",
    "ls",
    "cat boas-vindas.txt",
    "cd documentos",
    "grep cenoura receita-de-bolo.txt",
    "cd ..",
    "mkdir treino",
    "echo meu primeiro arquivo > treino/ola.txt",
    "cat treino/ola.txt",
    "cat lista-de-compras.txt | wc",
    "tree",
]


def demo():
    resultado = executar_sequencia(COMANDOS_DEMO)
    resultado["referencia"] = DATA_REFERENCIA
    resultado["catalogo"] = [
        {"nome": nome, "resumo": resumo, "exemplo": exemplo}
        for nome, (resumo, exemplo, _) in CATALOGO.items()
    ]
    return resultado


def relatorio_demo(d=None):
    d = d or demo()
    linhas = [
        "ARA 106 · Terminal Amigável — demonstração",
        f"(sessão simulada, referência {d['referencia']}; nenhum arquivo real é tocado)",
        "",
    ]
    for r in d["resultados"]:
        linhas.append(f"{r['prompt']} {r['comando']}")
        if r["saida"]:
            linhas.extend("  " + l for l in r["saida"].splitlines())
        linhas.append(f"  ↳ {r['explicacao']}")
    feitas = [c["nome"] for c in d["conquistas"] if c["feita"]]
    linhas.append("")
    linhas.append(f"{d['ok']}/{d['total']} comandos deram certo; pasta final: {d['cwd_final']}")
    linhas.append(f"Conquistas desbloqueadas ({len(feitas)}/{len(d['conquistas'])}): "
                  + ", ".join(feitas))
    return "\n".join(linhas) + "\n"


def grafico_svg():
    """Barras: quantas vezes cada comando aparece na demo (determinístico)."""
    contagem = {}
    for comando in COMANDOS_DEMO:
        nome = comando.split()[0]
        contagem[nome] = contagem.get(nome, 0) + 1
    if any("|" in c for c in COMANDOS_DEMO):
        contagem["| (cano)"] = sum(1 for c in COMANDOS_DEMO if "|" in c)
    itens = sorted(contagem.items(), key=lambda kv: (-kv[1], kv[0]))
    largura, altura = 920, 110 + len(itens) * 36 + 40
    maior = max(v for _, v in itens)
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura} {altura}" '
        'role="img" aria-label="Comandos usados na demonstração">',
        f'<rect width="{largura}" height="{altura}" rx="18" fill="#050805"/>',
        '<text x="36" y="46" font-family="Verdana, sans-serif" font-size="21" '
        'font-weight="bold" fill="#ecfccb">ARA 106 · Os primeiros comandos, em uso</text>',
        '<text x="36" y="72" font-family="Verdana, sans-serif" font-size="13" '
        f'fill="#84cc16">demonstração com {len(COMANDOS_DEMO)} comandos no quintal seguro (simulação local)</text>',
    ]
    for i, (nome, vezes) in enumerate(itens):
        y = 100 + i * 36
        w = max(14, round(520 * vezes / maior))
        partes.append(
            f'<text x="36" y="{y + 17}" font-family="Verdana, sans-serif" '
            f'font-size="14" fill="#d9f99d">{nome}</text>')
        partes.append(
            f'<rect x="220" y="{y}" width="{w}" height="22" rx="11" fill="#a3e635"/>')
        partes.append(
            f'<text x="{232 + w}" y="{y + 16}" font-family="Verdana, sans-serif" '
            f'font-size="13" fill="#ecfccb">{vezes}x</text>')
    partes.append(
        f'<text x="36" y="{altura - 16}" font-family="Verdana, sans-serif" '
        'font-size="12" fill="#4d7c0f">pwd onde estou · ls olhar · cd entrar · cat ler · '
        'echo escrever · grep procurar</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
