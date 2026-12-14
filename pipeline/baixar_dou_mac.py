#!/usr/bin/env python3
"""Baixa do DOU (Seção 2 e edições extras, oficial, via INLABS da Imprensa Nacional) os atos de pessoal de cada agência (nomeação, exoneração, recondução, designação/convocação de substituto, vacância, posse) — rodar NO MAC.
INLABS = serviço oficial e gratuito de download do DOU em XML (https://inlabs.in.gov.br); cadastro uma vez no site.

Uso (padrão: todas as agências, últimos 14 dias):
  python3 pipeline/baixar_dou_mac.py --todas   # pergunta e-mail e senha no Terminal; nada é gravado em arquivo/log/índice
  python3 pipeline/baixar_dou_mac.py                       # = --todas --dias 14 (DO2 + DO2E)
  python3 pipeline/baixar_dou_mac.py --agencia anac --dias 30
  python3 pipeline/baixar_dou_mac.py --de 2026-10-01 --ate 2026-11-15 --todas
  python3 pipeline/baixar_dou_mac.py --com-periodos --periodos-desde 2026-01-01   # soma à janela os dias dos atos conhecidos de pipeline/dou_buscas.json
  python3 pipeline/baixar_dou_mac.py --teste               # mede a retenção da INLABS (1 dia por mês, 18 meses); não grava atos
  python3 pipeline/baixar_dou_mac.py --so-cache            # reanalisa só os ZIPs já baixados (sem login, sem rede)
  python3 pipeline/baixar_dou_mac.py --pessoa "Nome Completo" --dias 60   # só atos que citam essa pessoa

Como seleciona: em cada ZIP do dia varre TODOS os XML da Seção 2 e guarda os que citam a agência (nome por extenso, sigla ou órgão do cabeçalho) COM verbo/cargo de pessoal
(nomear, exonerar, reconduzir, designar, substituir, convocar, aposentar, declarar vago, posse, renúncia; diretor-presidente, diretor-geral, conselheiro), mais os nomes de pipeline/dou_buscas.json como reforço.
Saída: data/fontes_dou/<ag>/<data>_<edicao>_<idMateria>.{xml,txt} + indice.jsonl (deduplicado por data+id do ato; nunca linha vazia; atos já existentes não são reescritos)
e um LOG por execução (impresso e em data/fontes_dou/log_execucao.jsonl): cada dia classificado (fim de semana, feriado, ZIP baixado/cache, sem edição, sessão expirada, fora da retenção provável, erro) + resumo.
Cache dos ZIPs em ~/.cache/dou_inlabs. Depois: git add data && git commit -m 'DOU' && git pull --no-edit && git push (ver docs/BAIXAR_DOU_NO_MAC.md)."""
import argparse, datetime, hashlib, html, http.cookiejar, io, json, os, re, sys, time, traceback, unicodedata, urllib.error, urllib.parse, urllib.request, zipfile
from pathlib import Path

VERSAO = "3"
URL_LOGIN = "https://inlabs.in.gov.br/logar.php"
URL_ZIP = "https://inlabs.in.gov.br/index.php?p={d}&dl={d}-{ed}.zip"
EDICOES = ("DO2", "DO2E")
MODO = {"normas": False, "pasta": "fontes_dou"}   # --normas: Seção 1 (DO1/DO1E), atos normativos → data/normas/<ag>/
NORMA_TIPO_RX = re.compile(r"^(resolu[çc][ãa]o|delibera[çc][ãa]o|portaria|instru[çc][ãa]o normativa|s[úu]mula|aviso de consulta p[úu]blica|aviso de audi[êe]ncia p[úu]blica|despacho)", re.I)

def classe_norma(art):
    """normativa | consulta_publica | revoga | caso (autorização, outorga, multa, despacho)."""
    t = (art["attrs"].get("artType") or "") + " " + art["ident"] + " " + art["corpo"][:1500]
    if re.search(r"consulta p[úu]blica|audi[êe]ncia p[úu]blica|tomada de subs[íi]dios", t, re.I): return "consulta_publica"
    if re.search(r"resolu[çc][ãa]o normativa|aprova o regulamento|estabelece (os |as )?(procedimentos|crit[ée]rios|regras|requisitos|diretrizes)|disp[õo]e sobre|altera a resolu[çc][ãa]o|regulamenta", t, re.I): return "normativa"
    if re.search(r"\brevoga", t, re.I): return "revoga"
    return "caso"

STATUS_ZIP = ("zip_baixado", "zip_cache")
DIAS_SEMANA = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
# nomes por extenso (reserva; data/<ag>/config_agencia.json["nome"] entra por cima). Siglas = o próprio código da agência.
NOMES_PADRAO = {
    "antt": ["Agência Nacional de Transportes Terrestres"],
    "antaq": ["Agência Nacional de Transportes Aquaviários"],
    "anm": ["Agência Nacional de Mineração"],
    "anac": ["Agência Nacional de Aviação Civil"],
    "anatel": ["Agência Nacional de Telecomunicações"],
    "aneel": ["Agência Nacional de Energia Elétrica"],
    "anp": ["Agência Nacional do Petróleo, Gás Natural e Biocombustíveis", "Agência Nacional do Petróleo"],
    "ana": ["Agência Nacional de Águas e Saneamento Básico", "Agência Nacional de Águas"],
    "anvisa": ["Agência Nacional de Vigilância Sanitária"],
    "ans": ["Agência Nacional de Saúde Suplementar"],
    "ancine": ["Agência Nacional do Cinema"],
    "anpd": ["Agência Nacional de Proteção de Dados", "Autoridade Nacional de Proteção de Dados"],
}
# verbos de pessoal (texto normalizado: sem acento, minúsculo)
VERBOS = {
    "nomear": r"\bnome(?:ar|ia|iam|ado|ada|ados|adas|acao|acoes)\b",
    "exonerar": r"\bexoner(?:ar|a|am|ado|ada|ados|adas|acao|acoes)\b",
    "reconduzir": r"\brecondu(?:zir|z|zem|zido|zida|cao|coes)\b",
    "designar": r"\bdesign(?:ar|a|am|ado|ada|ados|adas|acao|acoes)\b",
    "substituir": r"\bsubstitu(?:ir|i|em|ido|ida|icao|icoes|to|ta|tos|tas)\b",
    "convocar": r"\bconvoc(?:ar|a|am|ado|ada|ados|adas|acao|acoes)\b",
    "aposentar": r"\baposent(?:ar|a|am|ado|ada|ados|adas|adoria|adorias)\b",
    "declarar vago": r"\bdeclar\w* vag[oa]s?\b|\bvacancia\b",
    "posse": r"\b(?:posse|empossar|empossad[oa]s?)\b",
    "renuncia": r"\brenunci\w*",
}
CARGOS = {
    "diretor-presidente": r"\bdiretor(?:a)?[- ]presidente\b",
    "diretor-geral": r"\bdiretor(?:a)?[- ]geral\b",
    "conselheiro": r"\bconselheir[oa]s?\b",
}
VERBOS_RX = {k: re.compile(v) for k, v in VERBOS.items()}
CARGOS_RX = {k: re.compile(v) for k, v in CARGOS.items()}
PRIORIDADE_TIPO = ["reconduzir", "nomear", "exonerar", "convocar", "designar", "substituir", "renuncia", "posse", "declarar vago", "aposentar"]
# «O DIRETOR-GERAL DA AGÊNCIA ..., no uso das atribuições»: abertura padrão de portaria; não conta como menção de cargo
PREAMBULO_RX = re.compile(r"\bo (?:diretor|diretora)[- ](?:geral|presidente)(?: substitut[oa])?(?: interin[oa])? d[aeo]s? [^,;]{0,220}?,")
PORTA_NOME_RX = re.compile(r"agencia nacional d[eao]|\bdiretor|conselho diretor|presidente da republica")

norm = lambda s: re.sub(r"\s+", " ", unicodedata.normalize("NFKD", re.sub("[\u2010-\u2015\u2212\u00ad]", "-", s or "")).encode("ascii", "ignore").decode().lower()).strip()


# ----------------------------------------------------------------------------------------------- calendário
def pascoa(ano):
    a, b, c = ano % 19, ano // 100, ano % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31; dia = (h + l - 7 * m + 114) % 31 + 1
    return datetime.date(ano, mes, dia)


def feriados_nacionais(ano):
    p = pascoa(ano); um = datetime.timedelta(days=1)
    f = {datetime.date(ano, 1, 1): "Confraternização Universal", p - 2 * um: "Sexta-feira Santa", datetime.date(ano, 4, 21): "Tiradentes",
         datetime.date(ano, 5, 1): "Dia do Trabalho", datetime.date(ano, 9, 7): "Independência", datetime.date(ano, 10, 12): "Nossa Senhora Aparecida",
         datetime.date(ano, 11, 2): "Finados", datetime.date(ano, 11, 15): "Proclamação da República", datetime.date(ano, 12, 25): "Natal"}
    if ano >= 2024: f[datetime.date(ano, 11, 20)] = "Consciência Negra"
    return f


def pontos_facultativos(ano):
    """Dias em que o DOU costuma sair mesmo assim: o script PEDE a edição e só anota no detalhe."""
    p = pascoa(ano); um = datetime.timedelta(days=1)
    return {p - 48 * um: "Carnaval (segunda)", p - 47 * um: "Carnaval (terça)", p - 46 * um: "Quarta-feira de Cinzas", p + 60 * um: "Corpus Christi",
            datetime.date(ano, 12, 24): "Véspera de Natal", datetime.date(ano, 12, 31): "Véspera de Ano-Novo"}


def tipo_dia(d):
    """('util'|'fim_de_semana'|'feriado', nota)"""
    if d.weekday() >= 5: return "fim_de_semana", None
    f = feriados_nacionais(d.year).get(d)
    if f: return "feriado", f
    return "util", pontos_facultativos(d.year).get(d)


# ----------------------------------------------------------------------------------------------- INLABS
class ErroUso(Exception):
    """Erro de quem digitou o comando (agência inexistente, datas inválidas): mensagem curta, sem traceback."""


class Resultado:
    def __init__(self, status, dados=None, detalhe=""):
        self.status, self.dados, self.detalhe = status, dados, detalhe


def _trecho_html(corpo, n=100):
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", corpo[:6000].decode("utf-8", "ignore")))).strip()
    return t[:n]


def _parece_login(corpo):
    t = corpo[:30000].decode("utf-8", "ignore").lower()
    return "logar.php" in t or 'type="password"' in t or "type='password'" in t or 'name="password"' in t


class ClienteInlabs:
    """Login + download de ZIP com a classificação de cada resposta (nunca devolve None mudo)."""
    ESPERAS = (5, 20, 60)

    def __init__(self, email, senha, pausa=1.0, dormir=time.sleep):
        self.email, self.senha, self.pausa, self.dormir = email, senha, pausa, dormir
        self.cj = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cj))

    def limpar(self, s):
        s = str(s)
        for segredo in (self.email, self.senha):
            if segredo and len(segredo) >= 3: s = s.replace(segredo, "***")
        return s

    def _tem_cookie(self):
        return any(c.name == "inlabs_session_cookie" for c in self.cj)

    def login(self):
        dados = urllib.parse.urlencode({"email": self.email, "password": self.senha}).encode()
        try:
            self.op.open(urllib.request.Request(URL_LOGIN, data=dados, headers={"User-Agent": "Mozilla/5.0 (Macintosh) dou-inlabs/" + VERSAO}), timeout=60).read()
        except urllib.error.HTTPError as e:
            return False, f"HTTP {e.code} no login"
        except Exception as e:
            return False, f"{type(e).__name__} no login: {self.limpar(e)}"
        if not self._tem_cookie(): return False, "login sem cookie de sessão (e-mail/senha incorretos?)"
        return True, ""

    def _get(self, url):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Macintosh) dou-inlabs/" + VERSAO})
        try:
            with self.op.open(req, timeout=180) as r: return r.getcode(), r.read()
        except urllib.error.HTTPError as e:
            try: corpo = e.read()
            except Exception: corpo = b""
            return e.code, corpo

    def baixar(self, dia, edicao):
        url = URL_ZIP.format(d=dia.isoformat(), ed=edicao)
        relogou, tent = False, 0
        while True:
            try:
                cod, corpo = self._get(url)
            except Exception as e:  # rede, TLS, tempo esgotado: tenta de novo e, no fim, REGISTRA
                det = f"{type(e).__name__}: {self.limpar(e)}"
                if tent < len(self.ESPERAS): self.dormir(self.ESPERAS[tent]); tent += 1; continue
                return Resultado("erro_rede", None, det)
            self.dormir(self.pausa)  # cortesia com o servidor, em qualquer resposta
            if cod == 200 and corpo[:2] == b"PK":
                return Resultado("zip_baixado", corpo, f"{len(corpo)} bytes")
            if cod in (429, 500, 502, 503, 504):
                if tent < len(self.ESPERAS): self.dormir(self.ESPERAS[tent]); tent += 1; continue
                return Resultado("erro_http", None, f"HTTP {cod} após {tent + 1} tentativas")
            if cod == 404: return Resultado("sem_edicao", None, "HTTP 404")
            if cod in (401, 403) or (cod == 200 and _parece_login(corpo)):
                if not relogou:
                    relogou = True; ok, det = self.login()
                    if ok: continue
                    return Resultado("sessao_expirada", None, f"HTTP {cod}; novo login falhou: {det}")
                return Resultado("sessao_expirada", None, f"HTTP {cod}: voltou a pedir login mesmo após novo login")
            if cod == 200: return Resultado("sem_edicao", None, "HTTP 200 sem ZIP: " + self.limpar(_trecho_html(corpo)))
            return Resultado("erro_http", None, f"HTTP {cod}")


def obter_zip(dia, ed, cliente, cache, hoje, so_cache=False, refazer=False, usar_cache=True):
    """Cache primeiro; depois a rede. usar_cache=False (modo --teste) nem lê nem grava o cache."""
    f = Path(cache) / f"{dia.isoformat()}-{ed}.zip" if usar_cache else None
    nota = ""
    if usar_cache and f.exists() and not refazer:
        if not zipfile.is_zipfile(f):
            f.unlink(); nota = "cache corrompido removido; "
        elif so_cache or not (dia < hoje and datetime.date.fromtimestamp(f.stat().st_mtime) <= dia):
            return Resultado("zip_cache", f.read_bytes(), str(f))
        else: nota = "cache baixado no próprio dia da edição; baixando de novo; "
    if so_cache: return Resultado("sem_cache", None, "--so-cache: ZIP não está no cache")
    r = cliente.baixar(dia, ed)
    if r.status == "zip_baixado":
        if not zipfile.is_zipfile(io.BytesIO(r.dados)): return Resultado("zip_corrompido", None, nota + "resposta começa com PK mas não abre como ZIP")
        if usar_cache:
            f.parent.mkdir(parents=True, exist_ok=True)
            tmp = f.with_name(f.name + ".tmp"); tmp.write_bytes(r.dados); os.replace(tmp, f)
    r.detalhe = nota + r.detalhe
    return r


# ----------------------------------------------------------------------------------------------- leitura do XML
def parse_artigo(nm, raw):
    x = raw.decode("utf-8", "ignore").lstrip("﻿")
    m = re.search(r"<article\b([^>]*)>", x)
    at = {k: html.unescape(v) for k, v in re.findall(r'(\w+)="([^"]*)"', m.group(1))} if m else {}

    def campo(tag):
        mm = re.search(rf"<{tag}>(.*?)</{tag}>", x, re.S)
        if not mm: return ""
        cd = re.search(r"<!\[CDATA\[(.*?)\]\]>", mm.group(1), re.S)
        return cd.group(1) if cd else mm.group(1)
    plano = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
    ident, ementa, texto = plano(campo("Identifica")), plano(campo("Ementa")), plano(campo("Texto"))
    if not (ident or texto):  # XML fora do padrão: guarda o texto cru em vez de perder o ato
        texto = plano(x)
    corpo = " ".join(p for p in (ident, ementa, texto) if p)
    stem = re.sub(r"[^0-9A-Za-z_-]", "_", Path(nm).stem)
    id_ato = re.sub(r"[^0-9A-Za-z_-]", "_", at.get("idMateria") or at.get("id") or stem.rsplit("_", 1)[-1])
    return {"nm": nm, "raw": raw, "attrs": at, "ident": ident, "corpo": corpo, "id_ato": id_ato, "orgao": at.get("artCategory", ""),
            "n_corpo": norm(corpo), "n_orgao": norm(at.get("artCategory", ""))}


def regex_sigla(sig):
    if sig == "ANA":  # coincide com o prenome «Ana»: só caixa alta, depois de «-», «(», «/» ou «da/na/pela/à/desta», e sem sobrenome em caixa alta logo depois
        return re.compile(r"(?:^|[-–(/]\s*|\b(?i:da|na|pela|à|desta)\s+)ANA\b(?!\s+[A-ZÀ-Ý]{2,})")
    return re.compile(r"(?<![A-Za-zÀ-ÿ0-9])" + re.escape(sig) + r"(?![A-Za-zÀ-ÿ0-9])", re.I)


class Agencia:
    def __init__(self, cod, raiz):
        self.cod = cod; nomes = list(NOMES_PADRAO.get(cod, []))
        cfg = Path(raiz) / "data" / cod / "config_agencia.json"
        if cfg.exists():
            try:
                n = json.loads(cfg.read_text("utf-8")).get("nome")
                if n and n not in nomes: nomes.append(n)
            except Exception as e: print(f"  aviso: {cfg} ilegível ({type(e).__name__})")
        self.nomes = [norm(n) for n in nomes]; self.rx_sigla = regex_sigla(cod.upper())

    def vias(self, art):
        v = []
        if any(n in art["n_orgao"] for n in self.nomes): v.append("orgao")
        if any(n in art["n_corpo"] for n in self.nomes): v.append("nome_extenso")
        if self.rx_sigla.search(art["corpo"]): v.append("sigla")
        return v


class Reforco:
    """Uma linha de pipeline/dou_buscas.json: pessoa (+ apelidos), período de busca e, se for ato conhecido, os dados do ato."""
    def __init__(self, ag, e):
        self.ag, self.e = ag, e
        self.nomes = [norm(e["nome"])] + [norm(a) for a in e.get("aliases", [])]
        self.rx = [re.compile(r"(?<![a-z0-9])" + re.escape(n) + r"(?![a-z0-9])") for n in self.nomes]
        p = e.get("periodo")
        self.periodo = tuple(datetime.date.fromisoformat(x) for x in p) if p else None
        self.achados = []

    def cita(self, n_corpo): return any(r.search(n_corpo) for r in self.rx)
    def cobre(self, dia): return self.periodo is None or self.periodo[0] <= dia <= self.periodo[1]


def verbos_cargos(art):
    t = art["n_corpo"]
    verbos = [k for k, rx in VERBOS_RX.items() if rx.search(t)]
    t2 = PREAMBULO_RX.sub(" ", t)
    if len(t2) > 240: t2 = t2[:-120]  # tira o bloco de assinatura («NOME / Diretor-Presidente»)
    return verbos, [k for k, rx in CARGOS_RX.items() if rx.search(t2)]


def tipo_provavel(verbos):
    return next((v for v in PRIORIDADE_TIPO if v in verbos), "outro")


# ----------------------------------------------------------------------------------------------- índice e gravação
def id_do_arquivo(row):
    return Path(row.get("arquivo") or row.get("xml") or "").stem.rsplit("_", 1)[-1]


def chave_linha(r):
    i = r.get("id_materia") or id_do_arquivo(r)
    return f"{r.get('data')}|{i}" if (r.get("data") and i) else None


def compactar_indice(path):
    """Remove linhas vazias/ilegíveis e duplicadas (data+id), unindo as pessoas; só reescreve se algo mudou."""
    st = {"linhas": 0, "vazias_ou_invalidas": 0, "duplicadas": 0}
    if not path.exists() or path.stat().st_size == 0: return st
    saida, vistos = [], {}
    for linha in path.read_text("utf-8", "ignore").splitlines():
        st["linhas"] += 1
        if not linha.strip(): st["vazias_ou_invalidas"] += 1; continue
        try: r = json.loads(linha)
        except ValueError: st["vazias_ou_invalidas"] += 1; continue
        if not isinstance(r, dict) or not r: st["vazias_ou_invalidas"] += 1; continue
        k = chave_linha(r)
        if k and k in vistos:
            st["duplicadas"] += 1; a = vistos[k]
            pe = set(a.get("pessoas") or ([a["pessoa"]] if a.get("pessoa") else [])) | set(r.get("pessoas") or ([r["pessoa"]] if r.get("pessoa") else []))
            if pe: a["pessoas"] = sorted(pe); a["pessoa"] = ", ".join(sorted(pe))
            continue
        if k: r.setdefault("id_materia", k.split("|", 1)[1]); vistos[k] = r
        saida.append(r)
    if st["duplicadas"] or st["vazias_ou_invalidas"]:
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in saida), "utf-8"); os.replace(tmp, path)
    return st


class Saida:
    """Estado de gravação por agência: chaves já no índice, chaves com arquivo, escrita preguiçosa do índice."""
    def __init__(self, raiz, ags):
        self.raiz = Path(raiz); self.chaves_indice, self.arquivos, self.compactacao = {}, {}, {}
        for ag in ags:
            d = self.dir(ag); self.chaves_indice[ag], self.arquivos[ag] = set(), {}
            if not d.exists(): continue
            idx = d / "indice.jsonl"
            st = compactar_indice(idx)
            if st["duplicadas"] or st["vazias_ou_invalidas"]:
                self.compactacao[ag] = st; print(f"  índice {ag}: {st['duplicadas']} duplicadas e {st['vazias_ou_invalidas']} vazias/ilegíveis removidas ({st['linhas']} linhas lidas)")
            if idx.exists():
                for linha in idx.read_text("utf-8", "ignore").splitlines():
                    try: k = chave_linha(json.loads(linha))
                    except ValueError: k = None
                    if k: self.chaves_indice[ag].add(k)
            for x in d.glob("*.xml"):
                m = re.match(r"(\d{4}-\d{2}-\d{2})_", x.name)
                if m: self.arquivos[ag][f"{m.group(1)}|{x.stem.rsplit('_', 1)[-1]}"] = x

    def dir(self, ag): return self.raiz / "data" / MODO["pasta"] / ag

    def escrever_indice(self, ag, row, chave):
        d = self.dir(ag); d.mkdir(parents=True, exist_ok=True); p = d / "indice.jsonl"
        prefixo = ""
        if p.exists() and p.stat().st_size:
            with open(p, "rb") as fb: fb.seek(-1, os.SEEK_END); prefixo = "" if fb.read(1) == b"\n" else "\n"
        with open(p, "a", encoding="utf-8") as f: f.write(prefixo + json.dumps(row, ensure_ascii=False) + "\n")
        self.chaves_indice[ag].add(chave)

    def rel(self, p): return Path(p).resolve().relative_to(self.raiz.resolve()).as_posix()


def cabecalho_txt(art, dia, ed):
    a = art["attrs"]
    return (f"DOU {dia} | {a.get('pubName', ed)} | pág. {a.get('numberPage', '?')} | {a.get('artType', '')} | {art['orgao']} | idMateria {art['id_ato']}\n"
            f"PDF/versão certificada: {a.get('pdfPage', '(sem link no XML)')}\n\n")


def gravar_ato(art, sel, dia, ed, S):
    ag = sel["agencia"]; chave = f"{dia}|{art['id_ato']}"
    if chave in S.chaves_indice[ag]: return "existente"
    d = S.dir(ag); a = art["attrs"]
    if chave in S.arquivos[ag]:  # arquivos já existem (índice incompleto): não reescreve, só repara o índice
        xml = S.arquivos[ag][chave]; txt = xml.with_suffix(".txt"); reparo = True
    else:
        d.mkdir(parents=True, exist_ok=True)
        base = f"{dia}_{ed.lower()}_{art['id_ato']}"; xml, txt = d / f"{base}.xml", d / f"{base}.txt"; reparo = False
        if not xml.exists(): xml.write_bytes(art["raw"])
        if not txt.exists(): txt.write_text(cabecalho_txt(art, dia, ed) + art["corpo"] + "\n", "utf-8")
        S.arquivos[ag][chave] = xml
    row = {"data": str(dia), "agencia": ag, "edicao": ed, "id_materia": art["id_ato"], "id_artigo": a.get("id"), "arquivo": S.rel(txt), "xml": S.rel(xml),
           "identifica": art["ident"], "tipo_ato": a.get("artType"), "orgao": art["orgao"], "pagina": a.get("numberPage"), "url_pdf": a.get("pdfPage"),
           "pessoa": ", ".join(sel["nomes"]) or None, "pessoas": sel["nomes"], "tipo_provavel": tipo_provavel(sel["verbos"]), "forca": sel["forca"], "origem": sel["origem"],
           "gatilhos": {"agencia_via": sel["vias"], "verbos": sel["verbos"], "cargos": sel["cargos"]}, "baixado_em": datetime.datetime.now().isoformat(timespec="seconds")}
    if reparo: row["reparo_indice"] = True
    S.escrever_indice(ag, row, chave)
    return "existente" if reparo else "novo"


# ----------------------------------------------------------------------------------------------- seleção
class Ctx:
    def __init__(self, ags, reforcos, S, so_forte, so_pessoa):
        self.ags, self.reforcos, self.S, self.so_forte, self.so_pessoa = ags, reforcos, S, so_forte, so_pessoa
        self.por_agencia, self.por_forca = {}, {}


def selecionar(art, dia, ctx):
    if MODO["normas"]:
        if not (NORMA_TIPO_RX.search(art["attrs"].get("artType") or "") or NORMA_TIPO_RX.search(art["ident"])): return
        cl = classe_norma(art)
        if cl == "caso" and not re.search(r"(?i)\b(resolu[çc][ãa]o|delibera[çc][ãa]o)\b", art["attrs"].get("artType") or ""): return   # despachos/portarias de caso: fora (volume); entram só via cliente na leitura
        for ag in ctx.ags.values():
            vias = ag.vias(art)
            if vias:
                yield {"agencia": ag.cod, "vias": vias, "verbos": [], "cargos": [], "nomes": [], "forca": cl, "origem": "norma"}
        return
    verbos, cargos = verbos_cargos(art)
    for ag in ctx.ags.values():
        vias_reais = ag.vias(art)
        vias = [] if ctx.so_pessoa else vias_reais
        nomes = []
        for rf in ctx.reforcos.get(ag.cod, []):
            if rf.cita(art["n_corpo"]) and (vias_reais or PORTA_NOME_RX.search(art["n_corpo"])):
                nomes.append(rf.e["nome"])
                if rf.cobre(dia): rf.achados.append({"data": str(dia), "id_materia": art["id_ato"], "identifica": art["ident"]})
        por_agencia = bool(vias and (verbos or cargos))
        if not (por_agencia or nomes): continue
        forca = "forte" if (vias and verbos) else ("fraca" if por_agencia else "nome")
        if ctx.so_forte and forca == "fraca": continue
        yield {"agencia": ag.cod, "vias": vias_reais, "verbos": verbos, "cargos": cargos, "nomes": sorted(set(nomes)), "forca": forca,
               "origem": "agencia+nome" if (por_agencia and nomes) else ("agencia" if por_agencia else "nome")}


def processar_zip(dados, dia, ed, ctx, avisos):
    st = {"artigos": 0, "selecionados": 0, "novos": 0, "ja_existentes": 0, "erros_leitura": 0}
    with zipfile.ZipFile(io.BytesIO(dados)) as z:
        for info in z.infolist():
            nm = info.filename
            if not nm.lower().endswith(".xml"): continue
            try: raw = z.read(nm)
            except Exception as e:
                st["erros_leitura"] += 1; avisos.append(f"{dia} {ed} {nm}: {type(e).__name__}: {e}"); continue
            st["artigos"] += 1
            art = parse_artigo(nm, raw)
            for sel in selecionar(art, dia, ctx):
                st["selecionados"] += 1
                r = gravar_ato(art, sel, dia, ed, ctx.S)
                st["novos" if r == "novo" else "ja_existentes"] += 1
                ctx.por_agencia.setdefault(sel["agencia"], {"novos": 0, "ja_existentes": 0})["novos" if r == "novo" else "ja_existentes"] += 1
                if r == "novo": ctx.por_forca[sel["forca"]] = ctx.por_forca.get(sel["forca"], 0) + 1
    return st


# ----------------------------------------------------------------------------------------------- execução
def mascarar(txt, cliente):
    if cliente is not None and hasattr(cliente, "limpar"): return cliente.limpar(txt)
    return txt


def gravar_log(raiz, linhas, cliente):
    if not linhas: return
    d = Path(raiz) / "data" / MODO["pasta"]; d.mkdir(parents=True, exist_ok=True)
    with open(d / "log_execucao.jsonl", "a", encoding="utf-8") as f:
        for l in linhas: f.write(mascarar(json.dumps(l, ensure_ascii=False), cliente) + "\n")


def ler_args(argv):
    p = argparse.ArgumentParser(prog="baixar_dou_mac.py", description="Atos de pessoal das agências no DOU via INLABS (rodar no Mac). Detalhes no docstring e em docs/BAIXAR_DOU_NO_MAC.md.")
    p.add_argument("--agencia", action="append", default=[], help="código da agência (antt, anac, ...); repita ou separe por vírgula")
    p.add_argument("--todas", action="store_true", help="todas as agências de dou_buscas.json (padrão)")
    p.add_argument("--dias", type=int, help="janela rolante de N dias até hoje (padrão 14)")
    p.add_argument("--de", help="AAAA-MM-DD (início da janela)")
    p.add_argument("--ate", help="AAAA-MM-DD (fim da janela; padrão hoje)")
    p.add_argument("--com-periodos", action="store_true", help="soma à janela os dias dos períodos de pipeline/dou_buscas.json")
    p.add_argument("--periodos-desde", help="com --com-periodos: só períodos que terminam em/depois desta data")
    p.add_argument("--pessoa", action="append", default=[], help="só atos que citam esta pessoa (ignora a seleção por agência)")
    p.add_argument("--so-forte", action="store_true", help="ignora seleções fracas (só cargo, sem verbo de pessoal)")
    p.add_argument("--fds", action="store_true", help="pede também o DO2 regular em fins de semana/feriados (por padrão só o DO2E)")
    p.add_argument("--so-cache", action="store_true", help="usa só os ZIPs do cache (sem login e sem rede)")
    p.add_argument("--refazer", action="store_true", help="ignora o cache e baixa de novo")
    p.add_argument("--com-teste", action="store_true", help="mede a retenção e, na mesma execução (uma só senha), baixa a janela pedida")
    p.add_argument("--normas", action="store_true", help="Seção 1 (DO1/DO1E): resoluções, deliberações, portarias normativas e consultas públicas de cada agência → data/normas/<ag>/")
    p.add_argument("--teste", action="store_true", help="mede a retenção da INLABS (1 dia por mês, 18 meses); não grava atos")
    p.add_argument("--pausa", type=float, default=1.0, help="segundos entre downloads (padrão 1)")
    p.add_argument("--raiz", help="raiz do repositório (padrão: pasta acima de pipeline/)")
    p.add_argument("--cache", help="pasta do cache de ZIPs (padrão ~/.cache/dou_inlabs)")
    p.add_argument("--hoje", help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    if a.dias is not None and (a.de or a.ate): p.error("use --dias OU --de/--ate")
    if a.dias is not None and a.dias < 1: p.error("--dias deve ser >= 1")
    if a.agencia and a.todas: p.error("use --agencia OU --todas")
    a.agencia = [x.strip().lower() for v in a.agencia for x in v.split(",") if x.strip()]
    if a.pessoa and not a.agencia: p.error("--pessoa exige --agencia (para saber em qual pasta guardar os atos)")
    return a


def definir_janela(a, hoje):
    try:
        dt = datetime.date.fromisoformat
        ate = min(dt(a.ate), hoje) if a.ate else hoje
        de = dt(a.de) if a.de else ate - datetime.timedelta(days=(a.dias or 14) - 1)
    except ValueError as e: raise ErroUso(f"data inválida (use AAAA-MM-DD): {e}")
    if de > ate: raise ErroUso(f"janela vazia: {de} é depois de {ate} (hoje é {hoje})")
    return de, ate


def dias_dos_periodos(reforcos, desde, hoje):
    out = set()
    for lst in reforcos.values():
        for rf in lst:
            if not rf.periodo: continue
            d0, d1 = rf.periodo
            if desde and d1 < desde: continue
            d = d0
            while d <= min(d1, hoje): out.add(d); d += datetime.timedelta(days=1)
    return out


def carregar_buscas(raiz, ags_pedidas, pessoas):
    cfg = json.loads((Path(raiz) / "pipeline" / "dou_buscas.json").read_text("utf-8"))
    listas = {k: v for k, v in cfg.items() if not k.startswith("_") and isinstance(v, list)}
    ags = sorted(listas) if not ags_pedidas else ags_pedidas
    desconhecidas = [x for x in ags if x not in listas and x not in NOMES_PADRAO]
    if desconhecidas: raise ErroUso(f"agência desconhecida: {', '.join(desconhecidas)} (existentes: {', '.join(sorted(listas))})")
    reforcos = {ag: [Reforco(ag, e) for e in listas.get(ag, [])] for ag in ags}
    if pessoas:
        reforcos = {ag: [Reforco(ag, {"nome": n}) for n in pessoas] for ag in ags}
    return ags, reforcos, {k: v for k, v in cfg.items() if k.startswith("_")}


def linha_dia(reg):
    d = datetime.date.fromisoformat(reg["data"]); cab = f"{reg['data']} {DIAS_SEMANA[d.weekday()]} "
    zips = {ed: e for ed, e in reg["edicoes"].items() if e["status"] in STATUS_ZIP}
    if not zips and reg["tipo_dia"] != "util" and reg["status_dia"] in ("fim_de_semana", "feriado"):
        return cab + reg["status_dia"] + (f" ({reg['nota']})" if reg.get("nota") else "")
    partes = []
    for ed, e in reg["edicoes"].items():
        if e["status"] in STATUS_ZIP: partes.append(f"{ed} {e['status']} ({e['artigos']} atos lidos, {e['selecionados']} selecionados: {e['novos']} novos, {e['ja_existentes']} já existentes)")
        elif ed == "DO2E" and e["status"] in ("sem_edicao", "sem_cache"): continue  # extra: na maioria dos dias não existe
        else: partes.append(f"{ed} {e['status']}" + (f" [{e['detalhe']}]" if e.get("detalhe") else ""))
    return cab + " | ".join(partes) + (f"  ({'ponto facultativo: ' if reg['tipo_dia'] == 'util' else ''}{reg['nota']})" if reg.get("nota") else "")


def mes_atras(hoje, k):
    m = hoje.year * 12 + hoje.month - 1 - k
    return m // 12, m % 12 + 1


def dias_amostra_teste(hoje, meses=18):
    """Um dia útil por mês (o dia 15 ou o primeiro útil depois dele; no mês corrente, no máximo hoje), do mais recente ao mais antigo."""
    um, out = datetime.timedelta(days=1), []
    for k in range(meses):
        y, m = mes_atras(hoje, k); d = min(datetime.date(y, m, 15), hoje)
        while tipo_dia(d)[0] != "util" and d < hoje: d += um
        while tipo_dia(d)[0] != "util": d -= um
        if d not in out: out.append(d)
    return out


def executar_teste(a, cliente, hoje, run):
    print(f"== TESTE DE RETENÇÃO da INLABS: DO2 de 1 dia por mês nos últimos 18 meses, até {hoje}; não grava atos nem cache ==", flush=True)
    amostras = []
    for d in dias_amostra_teste(hoje):
        r = obter_zip(d, "DO2", cliente, None, hoje, usar_cache=False)
        det = mascarar(r.detalhe, cliente)
        amostras.append({"data": str(d), "status": r.status, "detalhe": det})
        print(f"  {d} ({DIAS_SEMANA[d.weekday()]}): {r.status}" + (f" [{det}]" if det else ""), flush=True)
    com = [s for s in amostras if s["status"] == "zip_baixado"]
    ruins = [s for s in amostras if s["status"] in ("sessao_expirada", "erro_http", "erro_rede", "zip_corrompido")]
    run["amostras_teste"] = amostras
    if com:
        mais_antiga = min(s["data"] for s in com); run["data_mais_antiga_com_zip"] = mais_antiga
        meses = round((hoje - datetime.date.fromisoformat(mais_antiga)).days / 30.4, 1); run["retencao_aprox_meses"] = meses
        sem = sorted(s["data"] for s in amostras if s["status"] == "sem_edicao" and s["data"] < mais_antiga)
        print(f"\nDATA MAIS ANTIGA DISPONÍVEL (entre as amostras): {mais_antiga} (~{meses} meses atrás).")
        if sem: print(f"Amostras mais antigas SEM arquivo: {', '.join(sem)} -> a retenção termina entre {sem[-1]} e {mais_antiga}.")
        else: print("Todas as amostras (até 18 meses) tinham ZIP: retenção de pelo menos 18 meses.")
        if ruins: print(f"ATENÇÃO: {len(ruins)} amostra(s) com erro/sessão expirada ({', '.join(s['data'] for s in ruins)}): o resultado pode estar subestimado; rode de novo.")
    else:
        print("\nNenhum ZIP obtido nas amostras: não dá para medir a retenção. Confira o login (cadastro ativo em inlabs.in.gov.br) e rode de novo.")
        if ruins: print("Motivos registrados: " + "; ".join(sorted({s["status"] + " " + s["detalhe"] for s in ruins})))
    run["status"] = "ok_teste"
    return 0


def executar(a, run, estado, hoje, dias_log):
    raiz = Path(a.raiz) if a.raiz else Path(__file__).resolve().parent.parent
    cache = Path(a.cache) if a.cache else Path(os.path.expanduser("~/.cache/dou_inlabs"))
    ags_cod, reforcos, extras = carregar_buscas(raiz, a.agencia, a.pessoa)
    run["agencias"] = ags_cod; run["modo"] = "teste" if a.teste else "janela"; cliente = estado["cliente"]
    if a.teste and a.so_cache: print("--teste precisa de rede; não combina com --so-cache"); run["status"] = "argumentos_invalidos"; return 2
    if cliente is None and not a.so_cache:
        email, senha = os.environ.get("INLABS_EMAIL"), os.environ.get("INLABS_SENHA")
        tentativas = 3 if sys.stdin.isatty() else 1
        for tent in range(1, tentativas + 1):
            if not (email and senha) and sys.stdin.isatty():
                import getpass
                if tent == 1: print("Login na INLABS (cadastro gratuito em https://inlabs.in.gov.br). A senha fica só na memória desta execução.")
                email = email or input("E-mail da INLABS: ").strip()
                senha = getpass.getpass("Senha (não aparece enquanto digita; Enter ao terminar): ")
            if not (email and senha):
                print("Defina INLABS_EMAIL e INLABS_SENHA (variáveis de ambiente; cadastro gratuito em https://inlabs.in.gov.br). Nada é gravado em arquivo.")
                run["status"] = "sem_credenciais"; return 2
            cliente = ClienteInlabs(email, senha, pausa=a.pausa)
            ok, det = cliente.login()
            if ok: break
            print(f"LOGIN NA INLABS FALHOU ({tent}/{tentativas}): {cliente.limpar(det)}. Confira e-mail/senha e se o cadastro está ativo (teste em https://inlabs.in.gov.br).")
            run["status"] = "login_falhou"; run["detalhe"] = cliente.limpar(det)
            if tent == tentativas: print("Nada foi baixado."); return 2
            os.environ.pop("INLABS_SENHA", None); senha = None   # ignora senha antiga/errada e pergunta de novo
        estado["cliente"] = cliente
        os.environ["INLABS_EMAIL"], os.environ["INLABS_SENHA"] = email, senha
        print("login na INLABS: ok")
    if a.teste: return executar_teste(a, cliente, hoje, run)
    if a.com_teste:
        try: executar_teste(a, cliente, hoje, dict(run))
        except Exception as e: print(f"(teste de retenção não concluído: {e}; sigo com a janela)")

    de, ate = definir_janela(a, hoje); run["janela"] = [str(de), str(ate)]
    dias = {de + datetime.timedelta(days=i) for i in range((ate - de).days + 1)}
    if a.com_periodos:
        try: desde = datetime.date.fromisoformat(a.periodos_desde) if a.periodos_desde else None
        except ValueError as e: raise ErroUso(f"--periodos-desde inválido (use AAAA-MM-DD): {e}")
        extra = dias_dos_periodos(reforcos, desde, hoje); run["dias_dos_periodos"] = len(extra - dias); dias |= extra
    dias = sorted(dias, reverse=True)  # mais recentes primeiro: se interromper, o que importa já está salvo
    ags = {c: Agencia(c, raiz) for c in ags_cod}
    S = Saida(raiz, ags_cod); run["indices_compactados"] = S.compactacao
    ctx = Ctx(ags, reforcos, S, a.so_forte, bool(a.pessoa)); avisos = []
    print(f"== DOU/INLABS: {len(dias)} dia(s), janela {de} a {ate}" + (f" + {run['dias_dos_periodos']} dia(s) de períodos conhecidos" if a.com_periodos else "") + f"; agências: {', '.join(ags_cod)}" + (" (só cache)" if a.so_cache else "") + " ==", flush=True)
    for dia in dias:
        tp, nota = tipo_dia(dia)
        reg = {"tipo": "dia", "data": str(dia), "dia_semana": DIAS_SEMANA[dia.weekday()], "tipo_dia": tp, "nota": nota, "edicoes": {}}
        eds = (("DO1", "DO1E") if MODO["normas"] else EDICOES) if (tp == "util" or a.fds) else (("DO1E",) if MODO["normas"] else ("DO2E",))
        for ed in eds:
            r = obter_zip(dia, ed, cliente, cache, hoje, so_cache=a.so_cache, refazer=a.refazer)
            e = {"status": r.status, "detalhe": mascarar(r.detalhe, cliente) if r.status not in STATUS_ZIP else "", "artigos": 0, "selecionados": 0, "novos": 0, "ja_existentes": 0, "erros_leitura": 0}
            if r.status in STATUS_ZIP:
                try: e.update(processar_zip(r.dados, dia, ed, ctx, avisos))
                except zipfile.BadZipFile as ex: e["status"], e["detalhe"] = "zip_corrompido", f"{type(ex).__name__}: {ex}"
            if ed == "DO2" and dia == hoje and e["status"] == "sem_edicao": e["detalhe"] = (e["detalhe"] + " (hoje: a edição pode não ter sido publicada ainda)").strip()
            reg["edicoes"][ed] = e
        do2 = reg["edicoes"].get("DO2"); com_zip = [e["status"] for e in reg["edicoes"].values() if e["status"] in STATUS_ZIP]
        reg["tem_zip"] = bool(com_zip)
        reg["status_dia"] = tp if (tp != "util" and not com_zip) else (do2["status"] if do2 else (com_zip[0] if com_zip else next(iter(e["status"] for e in reg["edicoes"].values()), "sem_edicao")))
        dias_log.append(reg); print("  " + linha_dia(reg), flush=True)
        if any(e["status"] == "sessao_expirada" for e in reg["edicoes"].values()):
            print("  >>> sessão expirada/login recusado: pare e confira a conta INLABS; os dias seguintes provavelmente falharão do mesmo jeito.", flush=True)

    # ---- fecho: retenção provável, contagens, reforços
    zips = sorted(r["data"] for r in dias_log if r["tem_zip"])
    mais_antiga = zips[0] if zips else None
    for r in dias_log:
        if r["status_dia"] == "sem_edicao" and r["tipo_dia"] == "util" and mais_antiga and r["data"] < mais_antiga:
            r["status_dia"] = "fora_da_retencao_provavel"; r["reclassificado_de"] = "sem_edicao"
    cont = lambda s: sum(1 for r in dias_log if r["status_dia"] == s)
    erros = sum(1 for r in dias_log if r["status_dia"] in ("erro_http", "erro_rede", "zip_corrompido"))
    novos = sum(v["novos"] for v in ctx.por_agencia.values()); ja = sum(v["ja_existentes"] for v in ctx.por_agencia.values())
    atos_ref = []
    for ag in ags_cod:
        for rf in reforcos[ag]:
            if "ato" not in rf.e: continue
            if rf.achados: motivo = None
            elif rf.periodo is None: motivo = "ato sem data de publicação conhecida: a janela desta execução pode não cobrir; rode --de/--ate cobrindo o mês do ato"
            else:
                cobertos = [r for r in dias_log if rf.cobre(datetime.date.fromisoformat(r["data"]))]
                if not cobertos: motivo = "dias do período fora da janela desta execução (use --com-periodos, sem --periodos-desde que os exclua, ou --de/--ate)"
                elif not any(r["tem_zip"] for r in cobertos): motivo = "sem ZIP nos dias do período (" + ", ".join(sorted({r['status_dia'] for r in cobertos})) + ")"
                else: motivo = "há ZIP nos dias do período mas nenhum ato cita a pessoa (conferir grafia/apelidos em dou_buscas.json)"
            atos_ref.append({"agencia": ag, "ato": rf.e["ato"], "pessoa": rf.e["nome"], "encontrado": bool(rf.achados), "onde": rf.achados[:5], "motivo_se_nao": motivo})
    run.update({"dias_total": len(dias_log), "dias_com_zip": len(zips), "dias_fim_de_semana": cont("fim_de_semana"), "dias_feriado": cont("feriado"),
                "dias_sem_edicao": cont("sem_edicao"), "dias_fora_da_retencao_provavel": cont("fora_da_retencao_provavel"), "dias_sessao_expirada": cont("sessao_expirada"),
                "dias_erro": erros, "dias_sem_cache": cont("sem_cache"), "data_mais_antiga_com_zip": mais_antiga, "atos_novos": novos, "atos_ja_existentes": ja,
                "atos_novos_por_agencia": {k: v["novos"] for k, v in sorted(ctx.por_agencia.items())}, "atos_novos_por_forca": ctx.por_forca,
                "avisos_leitura": avisos[:20], "reforcos_atos": atos_ref, "status": "ok"})
    print("\n== RESUMO ==")
    print(f"Dias: {len(dias_log)} | com ZIP: {len(zips)} | fim de semana: {cont('fim_de_semana')} | feriado: {cont('feriado')} | sem edição: {cont('sem_edicao')} | fora da retenção (provável): {cont('fora_da_retencao_provavel')} | sessão expirada: {cont('sessao_expirada')} | erros: {erros}" + (f" | sem cache: {cont('sem_cache')}" if a.so_cache else ""))
    print(f"Data mais antiga com ZIP: {mais_antiga or 'nenhuma'}")
    por_ag = ", ".join("%s %d" % (k, v["novos"]) for k, v in sorted(ctx.por_agencia.items()) if v["novos"]) or "nenhum"
    print(f"Atos novos: {novos} ({por_ag}; por força: {ctx.por_forca or '-'}) | já existentes: {ja}")
    for x in atos_ref:
        print(f"  reforço {x['agencia']}: {x['ato']} -> " + ("ENCONTRADO em " + ", ".join(sorted({o['data'] for o in x['onde']})) if x["encontrado"] else "não encontrado: " + x["motivo_se_nao"]))
    if extras.get("_fontes_alternativas"): print("Fora do DOU (não coberto por este script; ver _fontes_alternativas em dou_buscas.json): " + ", ".join(f"{k} ({len(v)})" for k, v in extras["_fontes_alternativas"].items()))
    if avisos: print(f"AVISO: {len(avisos)} arquivo(s) dentro de ZIPs não puderam ser lidos (primeiro: {avisos[0]})")
    if not zips and not a.so_cache: print("ATENÇÃO: nenhum ZIP em toda a janela. Se não for período só de fins de semana, confira login/sessão e rode --teste para medir a retenção.")
    if cont("sessao_expirada"): print("ATENÇÃO: houve dias com sessão expirada: o resultado desses dias NÃO vale como «sem ato». Rode de novo.")
    if erros: print("ATENÇÃO: houve dias com erro de rede/HTTP: rode de novo (o cache evita rebaixar os que deram certo).")
    if cont("fora_da_retencao_provavel"): print("ATENÇÃO: dias úteis mais antigos que o ZIP mais antigo ficaram sem arquivo (retenção da INLABS?). Confirme com --teste; veja docs/BAIXAR_DOU_NO_MAC.md.")
    print("Próximo passo: git add data && git commit -m 'DOU: atos novos' && git pull --no-edit && git push")
    return 0


def main(argv=None, cliente=None, hoje=None):
    a = ler_args(sys.argv[1:] if argv is None else argv)
    if getattr(a, "normas", False): MODO.update(normas=True, pasta="normas")
    try: hoje = hoje or (datetime.date.fromisoformat(a.hoje) if a.hoje else datetime.date.today())
    except ValueError: print("--hoje inválido (use AAAA-MM-DD)"); return 2
    raiz = Path(a.raiz) if a.raiz else Path(__file__).resolve().parent.parent
    run = {"tipo": "execucao", "run_id": datetime.datetime.now().strftime("%Y%m%dT%H%M%S"), "inicio": datetime.datetime.now().isoformat(timespec="seconds"),
           "versao_script": VERSAO, "comando": " ".join(sys.argv[1:] if argv is None else argv), "hoje": str(hoje), "status": "iniciado"}
    dias_log, rc, estado = [], 1, {"cliente": cliente}
    try: rc = executar(a, run, estado, hoje, dias_log)
    except ErroUso as e: run["status"] = "argumentos_invalidos"; run["erro"] = str(e); print(f"Erro: {e}"); rc = 2
    except KeyboardInterrupt: run["status"] = "interrompido_pelo_usuario"; print("\ninterrompido (Ctrl-C): o que já foi salvo fica; o log registra até onde foi."); rc = 130
    except Exception as e:
        run["status"] = "interrompido_por_erro"; run["erro"] = f"{type(e).__name__}: {e}"; traceback.print_exc(); rc = 1
    finally:
        run["fim"] = datetime.datetime.now().isoformat(timespec="seconds"); run["codigo_saida"] = rc
        for r in dias_log: r["run_id"] = run["run_id"]
        try: gravar_log(raiz, dias_log + [run], estado["cliente"])
        except Exception as e: print(f"ERRO ao gravar o log: {type(e).__name__}: {e}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
