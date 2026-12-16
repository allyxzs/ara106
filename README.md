# ARA 106 — Terminal Amigável

![Demonstração do ARA 106](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo: janela de terminal com prompt verde-lima">

**Primeiros comandos e confiança na linha de comando — um quintal seguro onde nada quebra.**

O terminal assusta quem está começando porque parece que qualquer tecla errada
apaga o computador. O ARA 106 é o treino sem risco: um terminal simulado com
sistema de arquivos virtual (pastas `documentos/`, `fotos/`, `projetos/` e
arquivos de mentirinha), comandos de verdade e, a cada comando, uma explicação
em português do que acabou de acontecer. Nada toca os seus arquivos reais.

## O que ele faz

- **16 comandos essenciais** — `pwd`, `ls`, `cd`, `cat`, `echo`, `mkdir`,
  `touch`, `grep`, `wc`, `head`, `tree`, `history`, `whoami`, `date`, `clear`
  e `help`, cada um com resumo, exemplo e explicação. Apelidos em português
  funcionam: `ajuda`, `arvore`, `historico`, `limpar`.
- **Truques de verdade** — `echo texto > arquivo.txt` grava, `>>` acrescenta e
  o cano liga comandos: `cat lista-de-compras.txt | grep café`.
- **Erros que ensinam** — pasta que não existe, arquivo confundido com pasta e
  comando digitado errado (`sl` → "você quis dizer ls?") viram explicação, não
  código críptico.
- **`rm` e `sudo` de fora, com o porquê** — apagar sem lixeira e a chave-mestra
  do sistema não fazem parte do treino; o terminal recusa e explica.
- **8 conquistas** — Primeiros passos, Olhar ao redor, Entrar e sair, Leitor,
  Construtor, Escritor, Detetive e Encanador, desbloqueadas conforme você usa
  os comandos.
- **Sessões isoladas e determinísticas** — cada sessão começa do mesmo quintal;
  a demo é sempre idêntica, 100% offline.

## Demonstração (valores conferidos)

A demo embutida roda uma sessão de 11 comandos (referência 2026-12-16):
descobrir onde está, olhar ao redor, ler as boas-vindas, entrar em
`documentos/`, procurar "cenoura" na receita, voltar, criar a pasta `treino/`,
gravar `treino/ola.txt`, lê-lo, contar a lista de compras pelo cano
(**7 linhas, 9 palavras, 55 caracteres**) e desenhar a árvore final.

```console
$ ./bin/ara106 demo
```

Resultado: **11/11 comandos deram certo** e as **8/8 conquistas** foram
desbloqueadas.

![Interface: terminal de vidro preto com verde-lima neon, chips e conquistas](assets/print.png)

![Gráfico: comandos usados na demonstração](assets/grafico.svg)

## Como rodar

Pré-requisito: Python 3.10+. Sem dependências externas.

```bash
./bin/ara106 demo                                   # sessão de demonstração
./bin/ara106 executar exemplo/comandos-exemplo.json # roda a lista do arquivo
./bin/ara106 executar meus-comandos.txt             # um comando por linha
./bin/ara106 comandos                               # catálogo com exemplos
./bin/ara106 grafico                                # gera assets/grafico.svg
./bin/ara106 serve                                  # terminal web em 127.0.0.1:1060
./bin/ara106 --version
```

Na interface web, a janela de terminal de vidro é a heroína: digite comandos
no prompt (a seta ↑ traz o anterior de volta, como no terminal real) ou clique
nos **chips de comandos** ao lado para rodar o exemplo de cada um. As
conquistas acendem conforme você avança.

## API local

Servidor só em `127.0.0.1:1060`, sem log de acesso e sem estado guardado — o
cliente manda a lista de comandos digitados e o servidor repete a sequência
numa sessão virtual nova:

| Rota | Método | O que devolve |
| --- | --- | --- |
| `/` | GET | interface do terminal |
| `/api/health` | GET | `{"ok":true,"agente":"ara106","porta":1060,…}` |
| `/api/demo` | GET | sessão da demo, catálogo e conquistas |
| `/api/comando` | POST | `{"comandos":["pwd","ls"]}` → resultados e conquistas |

## Testes

```bash
make check   # testes + gráfico byte a byte + demo + exemplo
```

25 testes (comandos, cano, redirecionamento, recusas do `rm`/`sudo`,
conquistas, demo/gráfico determinísticos, CLI e servidor), todos offline.

## Privacidade

Local e privado por desenho: servidor só em `127.0.0.1`, sem CDN, sem
telemetria e sem tocar o disco — o sistema de arquivos é virtual, em memória,
e some quando a sessão acaba.

## Licença

MIT © 2026 allyxzs. Veja [LICENSE](LICENSE).
