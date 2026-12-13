#!/usr/bin/env node
/* =====================================================================
   oc-detect.js — descobre o servidor OpenCode e atualiza oc-config.js
   ---------------------------------------------------------------------
   A porta do serviço do OpenCode pode mudar (normalmente só se você
   rodar `opencode service set port`, mas também ao trocar de versão).
   Este script:
     1. pergunta a URL ao próprio OpenCode  (opencode service status)
     2. se falhar, procura a porta pelos processos opencode* em listen
     3. confere cada candidata com GET /api/info (Basic auth)
     4. grava a que respondeu em oc-config.js (senha preservada)
   Uso:  node oc-detect.js
   Sai com código 0 em sucesso e 1 em falha.
   ===================================================================== */

const fs = require("fs");
const path = require("path");
const os = require("os");
const { execSync } = require("child_process");

const RAIZ = __dirname;
const ARQ_CONFIG = path.join(RAIZ, "oc-config.js");
const ARQ_SERVICO = path.join(os.homedir(), ".config", "opencode", "service.json");

const USUARIO = "opencode";

function falar(msg) {
  console.log(msg);
}

/* ---------------- senha ---------------- */
function senhaConhecida() {
  /* 1) arquivo oficial do serviço */
  try {
    const j = JSON.parse(fs.readFileSync(ARQ_SERVICO, "utf8"));
    if (j && typeof j.password === "string" && j.password.trim()) return j.password.trim();
  } catch (_) { /* segue */ }

  /* 2) oc-config.js já existente */
  try {
    const t = fs.readFileSync(ARQ_CONFIG, "utf8");
    const m = t.match(/password\s*:\s*"([^"]*)"/);
    if (m && m[1].trim()) return m[1].trim();
  } catch (_) { /* segue */ }

  return "";
}

/* ---------------- localizar a CLI do OpenCode ---------------- */
function ordenarPorVersao(a, b) {
  return a.localeCompare(b, undefined, { numeric: true, sensitivity: "base" });
}

function acharCLI() {
  const base = path.join(process.env.APPDATA || "", "ai.opencode.desktop", "cli");
  try {
    const pastas = fs.readdirSync(base).filter((d) => /^\d/.test(d)).sort(ordenarPorVersao).reverse();
    for (const pasta of pastas) {
      const exe = path.join(base, pasta, "opencode-cli.exe");
      if (fs.existsSync(exe)) return exe;
    }
  } catch (_) { /* segue */ }
  return null;
}

function urlPelaCLI(cli) {
  try {
    const saida = execSync(`"${cli}" service status`, {
      encoding: "utf8",
      timeout: 10000,
      stdio: ["ignore", "pipe", "ignore"],
      windowsHide: true
    });
    const m = saida.match(/https?:\/\/[^\s"']+/);
    if (m) return m[0].replace(/\/+$/, "");
  } catch (_) { /* segue */ }
  return null;
}

/* ---------------- localizar a porta pelos processos ---------------- */
function urlsPelosProcessos() {
  const ps = [
    "Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue |",
    "ForEach-Object { $p = Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue;",
    "if ($p -and $p.ProcessName -like 'opencode*') { $_.LocalPort } } |",
    "Sort-Object -Unique"
  ].join(" ");

  try {
    const saida = execSync(
      `powershell -NoProfile -NonInteractive -Command "${ps}"`,
      { encoding: "utf8", timeout: 20000, stdio: ["ignore", "pipe", "ignore"], windowsHide: true }
    );
    return saida
      .split(/\r?\n/)
      .map((l) => l.trim())
      .filter((l) => /^\d+$/.test(l))
      .map((porta) => "http://127.0.0.1:" + porta);
  } catch (_) {
    return [];
  }
}

/* ---------------- testar um candidato ---------------- */
async function testar(url, senha) {
  try {
    const r = await fetch(url + "/api/info", {
      headers: {
        Authorization: "Basic " + Buffer.from(USUARIO + ":" + senha).toString("base64")
      },
      signal: AbortSignal.timeout(2500)
    });
    if (r.status !== 200) return null;
    const j = await r.json();
    return { url, versao: j.version || "?" };
  } catch (_) {
    return null;
  }
}

/* ---------------- gravar a configuração ---------------- */
function gravarConfig(url, senha) {
  const texto = `/* =====================================================================
   Configuração LOCAL do OpenCode para a página tradingview.html
   ---------------------------------------------------------------------
   ATENÇÃO: este arquivo contém uma credencial local. Ele está no
   .gitignore e não deve ser enviado ao Git nem compartilhado.

   Gerado automaticamente por oc-detect.js em ${new Date().toLocaleString("pt-BR")}
   Para atualizar:  node oc-detect.js   (ou use o abrir-tradingview.bat)
   ===================================================================== */
window.OPENCODE_CONFIG = {
  server: ${JSON.stringify(url)},
  password: ${JSON.stringify(senha)}
};
`;
  fs.writeFileSync(ARQ_CONFIG, texto, "utf8");
}

/* ---------------- principal ---------------- */
(async function principal() {
  const senha = senhaConhecida();
  if (!senha) {
    falar("");
    falar("ERRO: não encontrei a senha do servidor OpenCode.");
    falar("Ela fica em: " + ARQ_SERVICO + "  (campo \"password\")");
    process.exitCode = 1;
    return;
  }

  const candidatos = [];
  const adicionar = (u) => {
    if (!u) return;
    const limpo = String(u).trim().replace(/\/+$/, "");
    if (limpo && !candidatos.includes(limpo)) candidatos.push(limpo);
  };

  /* 1) resposta oficial da CLI */
  const cli = acharCLI();
  if (cli) {
    falar("Consultando o OpenCode (service status)…");
    adicionar(urlPelaCLI(cli));
  } else {
    falar("CLI do OpenCode não localizada; usando os processos em listen.");
  }

  /* 2) processos opencode* escutando */
  urlsPelosProcessos().forEach(adicionar);

  /* 3) configuração atual e portas tradicionais */
  try {
    const t = fs.readFileSync(ARQ_CONFIG, "utf8");
    const m = t.match(/server\s*:\s*"([^"]*)"/);
    if (m) adicionar(m[1]);
  } catch (_) { /* segue */ }
  adicionar("http://127.0.0.1:4096");
  adicionar("http://127.0.0.1:28894");

  falar("Testando " + candidatos.length + " endereço(s)…");

  let achado = null;
  for (const url of candidatos) {
    const ok = await testar(url, senha);
    if (ok) { achado = ok; break; }
  }

  if (!achado) {
    falar("");
    falar("ERRO: nenhum servidor OpenCode respondeu.");
    falar("Abra o OpenCode Desktop e rode este script de novo.");
    process.exitCode = 1;
    return;
  }

  gravarConfig(achado.url, senha);
  falar("");
  falar("Servidor encontrado: " + achado.url + "  (versão " + achado.versao + ")");
  falar("oc-config.js atualizado.");
})();
