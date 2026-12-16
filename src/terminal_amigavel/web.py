"""Interface do ARA 106: preto com verde-lima neon, janela de
terminal de vidro como herói, chips de comandos clicáveis e
conquistas em pílulas. O estado é a lista de comandos digitados;
cada envio repete a sequência no servidor (simulação determinística,
sem sessão guardada)."""
import json


def pagina_html(demo):
    dados = json.dumps(demo, ensure_ascii=False).replace("<", "\\u003c")
    return """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 106 · Terminal Amigável</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family:"Segoe UI", system-ui, sans-serif; color:#ecfccb;
    background: radial-gradient(1000px 560px at 88% -10%, #1a2e05 0%, transparent 55%),
                radial-gradient(800px 500px at -10% 112%, #14240a 0%, transparent 55%),
                linear-gradient(165deg, #030503, #071007 60%, #050805);
    min-height:100vh; padding:28px 20px 44px; }
  .wrap { max-width:1060px; margin:0 auto; }
  header { display:flex; flex-wrap:wrap; gap:14px; align-items:center; justify-content:space-between; }
  .marca { display:flex; gap:14px; align-items:center; }
  .logo { width:52px; height:52px; border-radius:15px; display:grid; place-items:center;
    background:#0a120a; border:1px solid #a3e63566; box-shadow:0 0 22px #a3e63533;
    font-family:ui-monospace, monospace; font-size:21px; color:#a3e635; font-weight:700; }
  h1 { margin:0; font-size:27px; }
  h1 .num { color:#a3e635; }
  .sub { margin:2px 0 0; color:#a3b18a; font-size:14px; }
  .selo { padding:7px 14px; border-radius:999px; font-size:12.5px; color:#d9f99d;
    background:#a3e63514; border:1px solid #a3e63544; }
  .vidro { background:linear-gradient(155deg, #ffffff10, #ffffff04);
    border:1px solid #a3e6352e; border-radius:22px; backdrop-filter:blur(14px);
    box-shadow:0 18px 40px #00000066; }
  .grade { margin-top:22px; display:grid; grid-template-columns:1.65fr 1fr; gap:16px; }
  @media (max-width:840px){ .grade{grid-template-columns:1fr;} }
  .terminal { overflow:hidden; }
  .barra { display:flex; align-items:center; gap:8px; padding:13px 18px;
    background:#ffffff08; border-bottom:1px solid #a3e63522; }
  .ponto { width:12px; height:12px; border-radius:50%; }
  .barra .titulo { margin-left:8px; color:#a3b18a; font-size:13px;
    font-family:ui-monospace, monospace; }
  .tela { padding:18px 20px 8px; height:430px; overflow-y:auto;
    font-family:ui-monospace, "Cascadia Mono", Consolas, monospace;
    font-size:14px; line-height:1.55; background:#02040288; }
  .linha-prompt { color:#a3e635; font-weight:700; }
  .linha-comando { color:#f7fee7; }
  .saida { color:#d9f99d; white-space:pre-wrap; word-break:break-word; margin:2px 0 2px; }
  .explica { color:#84cc16; font-size:12.5px; margin:0 0 12px; font-family:"Segoe UI", system-ui, sans-serif; }
  .explica::before { content:"↳ "; }
  .dica { color:#65a30d; }
  .erro-saida { color:#fda4af; }
  .entrada { display:flex; gap:10px; align-items:center; padding:14px 20px 18px;
    background:#02040288; border-top:1px solid #a3e6351f; }
  .entrada .prompt { color:#a3e635; font-family:ui-monospace, monospace;
    font-weight:700; font-size:14px; white-space:nowrap; }
  .entrada input { flex:1; background:transparent; border:none; outline:none;
    color:#f7fee7; font-family:ui-monospace, monospace; font-size:15px; caret-color:#a3e635; }
  .lateral { display:flex; flex-direction:column; gap:16px; }
  .cartao { padding:18px 20px; }
  .cartao h2 { margin:0 0 12px; font-size:15px; color:#d9f99d; }
  .chips { display:flex; flex-wrap:wrap; gap:8px; }
  .chip { padding:8px 14px; border-radius:999px; cursor:pointer; font-size:13px;
    font-family:ui-monospace, monospace; color:#d9f99d;
    background:#a3e63510; border:1px solid #a3e6353d; transition:all .25s; }
  .chip:hover { background:#a3e635; color:#0a1403; font-weight:700;
    box-shadow:0 6px 18px #a3e63555; }
  .conquista { display:flex; gap:10px; align-items:flex-start; padding:8px 0;
    border-bottom:1px dashed #a3e63522; font-size:13.5px; }
  .conquista:last-child { border-bottom:none; }
  .conquista .medalha { width:26px; height:26px; flex:none; border-radius:50%;
    display:grid; place-items:center; font-size:13px;
    border:1px solid #a3e63544; color:#4d7c0f; }
  .conquista.feita .medalha { background:#a3e635; color:#0a1403;
    box-shadow:0 0 14px #a3e63588; }
  .conquista b { color:#ecfccb; display:block; }
  .conquista span { color:#a3b18a; }
  .conquista:not(.feita) { opacity:.55; }
  .numeros { display:grid; grid-template-columns:1fr 1fr; gap:14px; }
  .numero { padding:14px 18px; }
  .numero b { display:block; font-size:32px; line-height:1.05;
    background:linear-gradient(120deg,#f7fee7,#a3e635);
    -webkit-background-clip:text; background-clip:text; color:transparent; }
  .numero span { color:#a3b18a; font-size:12px; }
  footer { margin-top:22px; color:#4d621f; font-size:12.5px; text-align:center; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="marca">
      <div class="logo" aria-hidden="true">&gt;_</div>
      <div>
        <h1><span class="num">ARA 106</span> · Terminal Amigável</h1>
        <p class="sub">Primeiros comandos e confiança na linha de comando — um quintal seguro onde nada quebra.</p>
      </div>
    </div>
    <span class="selo">simulação local · 127.0.0.1:1060 · nenhum arquivo real é tocado</span>
  </header>

  <div class="grade">
    <section class="vidro terminal" aria-label="Janela de terminal simulado">
      <div class="barra">
        <span class="ponto" style="background:#a3e635"></span>
        <span class="ponto" style="background:#365314"></span>
        <span class="ponto" style="background:#365314"></span>
        <span class="titulo">voce@ara106 — quintal seguro</span>
      </div>
      <div class="tela" id="tela"></div>
      <div class="entrada">
        <span class="prompt" id="prompt">voce@ara106:~$</span>
        <input id="linha" aria-label="Digite um comando" autocomplete="off"
               spellcheck="false" placeholder="digite um comando e aperte Enter (comece com help)">
      </div>
    </section>

    <div class="lateral">
      <div class="numeros">
        <div class="vidro numero"><b id="n-comandos">0</b><span>comandos digitados</span></div>
        <div class="vidro numero"><b id="n-conquistas">0/8</b><span>conquistas desbloqueadas</span></div>
      </div>
      <section class="vidro cartao">
        <h2>Chips de comandos — clique para rodar</h2>
        <div class="chips" id="chips"></div>
      </section>
      <section class="vidro cartao">
        <h2>Conquistas</h2>
        <div id="conquistas"></div>
      </section>
    </div>
  </div>

  <footer>ARA 106 · sistema de arquivos virtual: crie, leia e navegue sem medo. rm e sudo ficam de fora — e a gente explica o porquê.</footer>
</div>
<script>
const DEMO = __DADOS__;
const historico = [];
let posHistorico = -1;
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));

function desenharConquistas(lista) {
  $("conquistas").innerHTML = lista.map(c =>
    '<div class="conquista' + (c.feita ? " feita" : "") + '">' +
    '<span class="medalha">' + (c.feita ? "★" : "☆") + "</span>" +
    "<div><b>" + esc(c.nome) + "</b><span>" + esc(c.descricao) + "</span></div></div>"
  ).join("");
  $("n-conquistas").textContent = lista.filter(c => c.feita).length + "/" + lista.length;
}

function bloco(r) {
  let html = '<div><span class="linha-prompt">' + esc(r.prompt) + '</span> ' +
    '<span class="linha-comando">' + esc(r.comando) + "</span></div>";
  if (r.saida) {
    html += '<div class="saida' + (r.ok ? "" : " erro-saida") + '">' + esc(r.saida) + "</div>";
  }
  html += '<p class="explica">' + esc(r.explicacao);
  if (r.dica) html += ' <span class="dica">' + esc(r.dica) + "</span>";
  html += "</p>";
  return html;
}

async function rodar(comando) {
  comando = comando.trim();
  if (!comando) return;
  historico.push(comando);
  posHistorico = historico.length;
  const r = await fetch("/api/comando", { method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ comandos: historico }) });
  const d = await r.json();
  if (!r.ok) {
    $("tela").innerHTML += '<p class="explica erro-saida">' + esc(d.erro || "algo deu errado") + "</p>";
    return;
  }
  const ultimo = d.resultados[d.resultados.length - 1];
  if (ultimo.limpar) $("tela").innerHTML = "";
  $("tela").innerHTML += bloco(ultimo);
  $("tela").scrollTop = $("tela").scrollHeight;
  $("prompt").textContent = ultimo.prompt_depois;
  $("n-comandos").textContent = historico.length;
  desenharConquistas(d.conquistas);
}

$("linha").addEventListener("keydown", e => {
  if (e.key === "Enter") { rodar($("linha").value); $("linha").value = ""; }
  if (e.key === "ArrowUp") {
    e.preventDefault();
    if (posHistorico > 0) { posHistorico--; $("linha").value = historico[posHistorico] || ""; }
  }
  if (e.key === "ArrowDown") {
    e.preventDefault();
    if (posHistorico < historico.length) {
      posHistorico++;
      $("linha").value = historico[posHistorico] || "";
    }
  }
});

$("chips").innerHTML = "";
DEMO.catalogo.forEach(c => {
  const b = document.createElement("button");
  b.className = "chip";
  b.textContent = c.nome;
  b.title = c.resumo + " — ex.: " + c.exemplo;
  b.onclick = () => rodar(c.exemplo);
  $("chips").appendChild(b);
});

$("tela").innerHTML =
  '<div class="saida">Bem-vindo ao Terminal Amigável! Este é um quintal seguro:\\n' +
  'os arquivos são de mentirinha e nada aqui quebra.\\n' +
  'Digite help, clique num chip ao lado, ou comece com ls.</div>' +
  '<p class="explica">Cada comando responde com a saída e uma explicação do que aconteceu.</p>';
desenharConquistas(DEMO.conquistas.map(c => ({...c, feita: false})));
$("linha").focus();
</script>
</body>
</html>
""".replace("__DADOS__", dados)
