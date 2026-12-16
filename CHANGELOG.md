# Changelog — ARA 106 Terminal Amigável

## 1.0.0 — 2026-12-16

- Primeira versão: terminal simulado e seguro (sistema de arquivos virtual)
  para aprender os primeiros comandos sem medo de quebrar nada.
- Comandos com explicação em português: `pwd`, `ls`, `cd`, `cat`, `echo`
  (com `>` e `>>`), `mkdir`, `touch`, `grep`, `wc`, `head`, `tree`,
  `history`, `whoami`, `date`, `help`; cano (`|`) entre comandos.
- `rm` e `sudo` são recusados com explicação — aqui nada é apagado.
- CLI `demo`, `executar`, `comandos`, `grafico`, `serve` e `--version`.
- Interface web preta com verde-lima neon e janela de terminal de vidro em
  127.0.0.1:1060; API JSON `/api/health`, `/api/demo` e `POST /api/comando`.
