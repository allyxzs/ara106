import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from terminal_amigavel import core
from terminal_amigavel.cli import main as cli_main
from terminal_amigavel.server import fazer_handler


class TestSessao(unittest.TestCase):
    def setUp(self):
        self.s = core.Sessao()

    def rodar(self, comando):
        return self.s.executar(comando)

    def test_pwd_e_prompt(self):
        r = self.rodar("pwd")
        self.assertTrue(r["ok"])
        self.assertEqual(r["saida"], "/home/voce")
        self.assertEqual(r["prompt"], "voce@ara106:~$")

    def test_ls_mostra_pastas_com_barra(self):
        saida = self.rodar("ls")["saida"]
        self.assertIn("documentos/", saida)
        self.assertIn("boas-vindas.txt", saida)
        self.assertIn("receita-de-bolo.txt", self.rodar("ls documentos")["saida"])

    def test_cd_entra_volta_e_casa(self):
        self.rodar("cd documentos")
        self.assertEqual(self.rodar("pwd")["saida"], "/home/voce/documentos")
        self.rodar("cd ..")
        self.assertEqual(self.rodar("pwd")["saida"], "/home/voce")
        self.rodar("cd fotos")
        self.rodar("cd")
        self.assertEqual(self.s.cwd, core.CASA)

    def test_cd_erros_amigaveis(self):
        r = self.rodar("cd nao-existe")
        self.assertFalse(r["ok"])
        self.assertIn("ls mostra", r["saida"])
        r = self.rodar("cd boas-vindas.txt")
        self.assertFalse(r["ok"])
        self.assertIn("é um arquivo", r["saida"])

    def test_cat_le_e_explica(self):
        r = self.rodar("cat boas-vindas.txt")
        self.assertIn("quintal seguro", r["saida"])
        self.assertIn("cat despeja", r["explicacao"])
        self.assertFalse(self.rodar("cat documentos")["ok"])

    def test_echo_grava_e_acrescenta(self):
        self.assertEqual(self.rodar("echo olá mundo")["saida"], "olá mundo")
        self.rodar("echo primeira linha > notas.txt")
        self.rodar("echo segunda linha >> notas.txt")
        self.assertEqual(self.rodar("cat notas.txt")["saida"],
                         "primeira linha\nsegunda linha")

    def test_mkdir_touch_e_duplicados(self):
        self.assertTrue(self.rodar("mkdir treino")["ok"])
        self.assertFalse(self.rodar("mkdir treino")["ok"])
        self.rodar("touch treino/ola.txt")
        self.assertIn("ola.txt", self.rodar("ls treino")["saida"])
        r = self.rodar("touch treino/ola.txt")
        self.assertTrue(r["ok"])
        self.assertIn("já existia", r["dica"])

    def test_grep_wc_head(self):
        r = self.rodar("grep cenoura documentos/receita-de-bolo.txt")
        self.assertIn("3 cenouras", r["saida"])
        r = self.rodar("wc lista-de-compras.txt")
        self.assertIn("7 linhas", r["saida"])
        r = self.rodar("head -n 2 lista-de-compras.txt")
        self.assertEqual(r["saida"], "café\nleite")
        r = self.rodar("grep abacaxi lista-de-compras.txt")
        self.assertIn("nenhuma linha", r["saida"])

    def test_cano_liga_comandos(self):
        r = self.rodar("cat lista-de-compras.txt | grep café")
        self.assertEqual(r["saida"], "café")
        self.assertIn("Cano", r["explicacao"])
        r = self.rodar("cat lista-de-compras.txt | wc")
        self.assertIn("7 linhas", r["saida"])

    def test_rm_e_sudo_recusados_com_explicacao(self):
        r = self.rodar("rm lista-de-compras.txt")
        self.assertFalse(r["ok"])
        self.assertIn("sem lixeira", r["saida"])
        # e o arquivo continua lá
        self.assertTrue(self.rodar("cat lista-de-compras.txt")["ok"])
        r = self.rodar("sudo apt install nada")
        self.assertFalse(r["ok"])
        self.assertIn("chave-mestra", r["saida"])

    def test_desconhecido_sugere_parecido(self):
        r = self.rodar("sl")
        self.assertFalse(r["ok"])
        self.assertIn("ls", r["saida"])
        r = self.rodar("voar")
        self.assertFalse(r["ok"])

    def test_tree_history_whoami_date_clear(self):
        self.assertIn("documentos/", self.rodar("tree")["saida"])
        self.assertEqual(self.rodar("whoami")["saida"], "voce")
        self.assertIn("2026", self.rodar("date")["saida"])
        r = self.rodar("history")
        self.assertIn("tree", r["saida"])
        self.assertTrue(self.rodar("clear").get("limpar"))

    def test_aliases_em_portugues(self):
        self.assertTrue(self.rodar("ajuda")["ok"])
        self.assertTrue(self.rodar("arvore")["ok"])
        self.assertTrue(self.rodar("historico")["ok"])

    def test_sessoes_nao_vazam_uma_para_outra(self):
        self.rodar("mkdir so-aqui")
        outra = core.Sessao()
        self.assertNotIn("so-aqui", outra.executar("ls")["saida"])

    def test_conquistas_acompanham_o_progresso(self):
        self.rodar("pwd")
        feitas = {c["id"] for c in self.s.conquistas() if c["feita"]}
        self.assertEqual(feitas, {"primeiros-passos"})
        self.rodar("echo oi > oi.txt")
        self.rodar("cat oi.txt | wc")
        feitas = {c["id"] for c in self.s.conquistas() if c["feita"]}
        self.assertTrue({"escritor", "leitor", "encanador"} <= feitas)


class TestDemoEGrafico(unittest.TestCase):
    def test_demo_deterministica_e_completa(self):
        a, b = core.demo(), core.demo()
        self.assertEqual(a, b)
        self.assertEqual(a["ok"], a["total"])
        self.assertTrue(all(c["feita"] for c in a["conquistas"]))
        self.assertEqual(len(a["catalogo"]), len(core.CATALOGO))

    def test_relatorio_da_demo(self):
        texto = core.relatorio_demo()
        self.assertIn("ARA 106", texto)
        self.assertIn("voce@ara106:~$ pwd", texto)
        self.assertIn("Conquistas desbloqueadas (8/8)", texto)

    def test_grafico_deterministico(self):
        svg = core.grafico_svg()
        self.assertEqual(svg, core.grafico_svg())
        self.assertTrue(svg.startswith("<svg"))
        self.assertIn("cat", svg)

    def test_sequencia_invalida(self):
        with self.assertRaises(core.ErroTerminal):
            core.executar_sequencia("pwd")
        with self.assertRaises(core.ErroTerminal):
            core.executar_sequencia(["pwd"] * 101)


class TestCli(unittest.TestCase):
    def test_comandos_basicos(self):
        self.assertEqual(cli_main(["--version"]), 0)
        self.assertEqual(cli_main(["help"]), 0)
        self.assertEqual(cli_main(["comandos"]), 0)
        self.assertEqual(cli_main(["voar"]), 2)

    def test_executar_exemplo(self):
        exemplo = Path(__file__).resolve().parent.parent / "exemplo" / "comandos-exemplo.json"
        self.assertEqual(cli_main(["executar", str(exemplo)]), 0)
        self.assertEqual(cli_main(["executar", "nao-existe.json"]), 1)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        cls.base = f"http://127.0.0.1:{cls.servidor.server_address[1]}"
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(self.base + caminho, timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def _post(self, caminho, corpo):
        pedido = urllib.request.Request(
            self.base + caminho,
            data=json.dumps(corpo).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(pedido, timeout=5) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode("utf-8"))

    def test_health(self):
        status, corpo = self._get("/api/health")
        d = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual((d["ok"], d["agente"], d["porta"]), (True, "ara106", 1060))

    def test_pagina_tem_terminal_e_chips(self):
        status, html = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Terminal Amigável", html)
        self.assertIn("chips", html)
        self.assertIn("Conquistas", html)

    def test_demo_e_comando(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["total"], len(core.COMANDOS_DEMO))
        status, d = self._post("/api/comando", {"comandos": ["cd documentos", "ls"]})
        self.assertEqual(status, 200)
        self.assertIn("receita-de-bolo.txt", d["resultados"][-1]["saida"])
        self.assertEqual(d["cwd_final"], "/home/voce/documentos")

    def test_post_torto_e_rota_errada(self):
        status, d = self._post("/api/comando", {"comandos": "pwd"})
        self.assertEqual(status, 400)
        self.assertIn("erro", d)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/nada")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
