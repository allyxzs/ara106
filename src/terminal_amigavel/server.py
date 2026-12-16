"""Servidor local do ARA 106: só 127.0.0.1:1060, sem log de acesso.
A API é sem estado: o cliente manda a lista de comandos digitados e
o servidor repete a sequência numa sessão virtual nova."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import pagina_html

PORTA_PADRAO = 1060
LIMITE_CORPO = 64 * 1024


def fazer_handler():
    demo = core.demo()
    pagina = pagina_html(demo)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, dados):
            self._enviar(codigo, json.dumps(dados, ensure_ascii=False))

        def do_GET(self):
            if self.path == "/":
                self._enviar(200, pagina, "text/html; charset=utf-8")
            elif self.path == "/api/health":
                self._json(200, {"ok": True, "agente": "ara106",
                                 "nome": "Terminal Amigável",
                                 "versao": core.VERSAO, "porta": PORTA_PADRAO})
            elif self.path == "/api/demo":
                self._json(200, {"ok": True, **demo})
            else:
                self._json(404, {"ok": False, "erro": "rota não encontrada"})

        def do_POST(self):
            if self.path != "/api/comando":
                self._json(404, {"ok": False, "erro": "rota não encontrada"})
                return
            try:
                tamanho = int(self.headers.get("Content-Length", 0))
                if tamanho > LIMITE_CORPO:
                    raise core.ErroTerminal("corpo da requisição grande demais")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                if not isinstance(corpo, dict):
                    raise core.ErroTerminal("corpo precisa ser um objeto JSON")
                resultado = core.executar_sequencia(corpo.get("comandos"))
                self._json(200, {"ok": True, **resultado})
            except (ValueError, core.ErroTerminal) as e:
                self._json(400, {"ok": False, "erro": str(e) or "corpo não é JSON válido"})

    return Handler


def servir(porta=PORTA_PADRAO):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 106 · Terminal Amigável em http://127.0.0.1:{porta}/ (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
