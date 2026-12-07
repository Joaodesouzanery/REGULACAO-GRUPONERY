#!/usr/bin/env python3
"""Indicações de diretores de agências reguladoras federais ao Senado (MSF = mensagens do Presidente da República).

Fonte única: Dados Abertos do Senado (público, abre da nuvem e do Mac):
  lista do ano  https://legis.senado.leg.br/dadosabertos/processo?sigla=MSF&ano=AAAA
  detalhe       https://legis.senado.leg.br/dadosabertos/processo/<id>   (informes: sabatina, votação, DOU)
  página oficial da matéria  https://www25.senado.leg.br/web/atividade/materias/-/materia/<codigoMateria>

Agências: ANAC, ANATEL, ANEEL, ANP, ANM, ANTAQ, ANTT, ANA, ANVISA, ANS, ANPD (a ARTESP é estadual e fica fora;
ANCINE, ANSN, CVM, CADE, Banco Central e DNIT não estão no escopo e só entram na contagem «fora do escopo»).

Saída
  data/sabatinas.json          lista ordenada da apresentação mais recente para a mais antiga (lida por pipeline/radar.py)
  data/fontes_senado/AAAA.json cache bruto (só as MSF de agência do ano, com os informes úteis); não é gravado se o
                               conjunto dos caches passar de 2 MB
Registros sem o campo "origem" == "senado_indicacoes.py" (ex.: sabatina cadastrada à mão) são preservados.

Regras: nunca inventar data, ato ou número; sem fonte o campo fica null e o que falta vai em "verificar".
Datas só do texto da ementa/informes do Senado. "reconducao": true só quando o informe do Senado/DOU diz «recondução»,
false quando o DOU diz «a nomeação», null no resto. "data" (lida pelo radar) = data da sabatina na comissão (ou a agendada), senão a
votação em Plenário, senão null. Não atribui motivo a ninguém: "vaga_texto" é a frase literal da ementa.

Uso (da raiz do repositório):
  python3 pipeline/senado_indicacoes.py                  # 2018 até o ano corrente
  python3 pipeline/senado_indicacoes.py --desde 2023
  python3 pipeline/senado_indicacoes.py --ano 2025
  python3 pipeline/senado_indicacoes.py --atualizar       # só o ano corrente e o anterior (checagem mensal)
  python3 pipeline/senado_indicacoes.py --sem-detalhe     # só a lista (sem sabatina/votação/DOU; mais rápido)
  python3 pipeline/senado_indicacoes.py --offline         # refaz o JSON a partir do cache, sem rede

Rede: urllib com o proxy das variáveis de ambiente (HTTPS_PROXY); verificação de TLS sempre ligada. Se houver bundle de
CA em SSL_CERT_FILE/REQUESTS_CA_BUNDLE/CURL_CA_BUNDLE (ou /root/.ccr/ca-bundle.crt na nuvem), ele é usado.
Tolerante a falha: 3 tentativas por pedido; ano que falha usa o cache (ou mantém o que já estava no sabatinas.json).
Idempotente: rodar duas vezes seguidas dá o mesmo arquivo.
"""
import argparse
import datetime
import json
import os
import re
import ssl
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "data" / "sabatinas.json"
CACHE_DIR = RAIZ / "data" / "fontes_senado"
CACHE_MAX = 2 * 1024 * 1024
ORIGEM = "senado_indicacoes.py"
BASE = "https://legis.senado.leg.br/dadosabertos/processo"
URL_MATERIA = "https://www25.senado.leg.br/web/atividade/materias/-/materia/{}"
ANO_MIN = 2018
PAUSA = 0.4  # segundos entre pedidos (gentileza com o servidor)

# (ag, sigla, trecho do nome oficial sem acento e em minúsculas)
AGENCIAS = [
    ("anac", "ANAC", r"agencia nacional de aviacao civil"),
    ("anatel", "ANATEL", r"agencia nacional de telecomunicacoes"),
    ("aneel", "ANEEL", r"agencia nacional de energia eletrica"),
    ("anp", "ANP", r"agencia nacional do petroleo"),
    ("anm", "ANM", r"agencia nacional de mineracao"),
    ("antaq", "ANTAQ", r"agencia nacional de transportes aquaviarios"),
    ("antt", "ANTT", r"agencia nacional de transportes terrestres"),
    ("ana", "ANA", r"agencia nacional de aguas"),
    ("anvisa", "ANVISA", r"agencia nacional de vigilancia sanitaria"),
    ("ans", "ANS", r"agencia nacional de saude suplementar"),
    ("anpd", "ANPD", r"autoridade nacional de protecao de dados"),
]
AGENCIAS = [(a, s, re.compile(p)) for a, s, p in AGENCIAS]
ORDEM_AG = [a for a, _, _ in AGENCIAS]

MESES = {m: i + 1 for i, m in enumerate("janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split())}
PARTICULAS = {"de", "da", "do", "dos", "das", "e"}
_PAL = r"[A-ZÀ-ÖØ-Þ][\wÀ-ÿ]*(?:['’\-]\s?[\wÀ-ÿ]+)*"
NOMEPAT = rf"{_PAL}(?:\s+(?:(?:de|da|do|dos|das|e|DE|DA|DO|DOS|DAS|E)\b|{_PAL}))*"
RX_NOME = re.compile(rf"(?:nome|indica[çc][ãa]o|escolha)\s+d[aeo]s?\s+(?:Senhor[a]?|Doutor[a]?|Sr[a]?\.?)\s+({NOMEPAT})")
RX_CARGO = re.compile(r"cargo\s+de\s+(.+?)\s+d[aoe]s?\s+(?:Ag[êe]ncia|Autoridade)")
RX_VAGA_INI = re.compile(r"(?:,\s*|\s)(?:(?:na|em)\s+vaga\b|no\s+mandato\s+a\s+iniciar|em\s+decorr[êe]ncia\b)")
RX_VAGA_DE = re.compile(rf"(?:mandato|ren[úu]ncia|vaga|indica[çc][ãa]o|posse|aposentadoria|falecimento|exonera[çc][ãa]o)\s+d[aeo]s?\s+(?:(?:Senhor[a]?|Ministr[oa]|Doutor[a]?)\s+)?({NOMEPAT})")
_DATA_EXT = r"\d+\s*º?\s+de\s+\w+\s+de\s+\d{4}"
RX_MANDATO = re.compile(rf"(com\s+mandato\s+de\s+[\w ]+?\banos?\b|com\s+mandato\s+at[ée]\s+{_DATA_EXT}|no\s+mandato\s+a\s+iniciar\s+em\s+{_DATA_EXT})")
RX_INFORME_UTIL = re.compile(r"agendad|pauta|arguiç|Parecer|aprovad|Aprovad|aprova |Publicad|retirad|Retirad|resultado|prejudic|rejeit|DOU|Di[áa]rio Oficial|Recebida a Mensagem", re.I)
RX_SAB = re.compile(r"aprova\w*\b[^.]{0,60}?[Pp]arecer|opina\s+(?:favor|contr)\w+|aprovad[ao]\s+(?:a\s+)?sua\s+(?:indica|recondu)\w*|conclui\s+pela\s+(?:aprova|escolha|rejei)|rejeit\w+\s+(?:a|sua)\s+indica", re.S)
RX_DATA_REUNIAO = re.compile(r"realizada\s+(?:em\s+)?(\d{2}/\d{2}/\d{4})")
RX_AGENDADA = re.compile(r"agendada\s+para\s+(?:o\s+dia\s+)?(\d{2}/\d{2}/\d{4})", re.I)
RX_VOTOS = re.compile(r"\bsim\b\W*\d+.{0,80}?\btotal\b\W*\d+", re.I | re.S)
RX_DOU = re.compile(r"Publicad[ao]\s+no\s+(?:DOU|Di[áa]rio(?:\s+Oficial(?:\s+da\s+Uni[ãa]o)?)?)\s+n[ºo°.]*\s*(\w+(?:\s*-\s*\w+)?)\s*\(Se[çc][ãa]o\s*([IVX\d]+)([^)]*)\),?\s*de\s*(\d{2}/\d{2}/\d{2,4}),?\s*p[áa]gs?\.?\s*([\d.]+)", re.I)
RX_MANDATO_ATE = re.compile(r"mandato\s+at[ée]\s+(\d{1,2})\s*º?\s+de\s+([a-zç]+)\s+de\s+(\d{4})", re.I)

SITUACAO_SIGLA = {
    "APROVADA_NO_PLENARIO": "Aprovada pelo Plenário",
    "RETIRADO_PELO_AUTOR": "Retirada pelo autor",
    "PREJUDICADO": "Prejudicada",
}


# ---------------------------------------------------------------- rede
def _contexto_tls():
    for var in ("SSL_CERT_FILE", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE"):
        p = os.environ.get(var)
        if p and os.path.isfile(p):
            return ssl.create_default_context(cafile=p)
    if os.path.isfile("/root/.ccr/ca-bundle.crt"):
        return ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
    return ssl.create_default_context()  # padrão do sistema; a verificação nunca é desligada


_OPENER = None


def _opener():
    global _OPENER
    if _OPENER is None:
        _OPENER = urllib.request.build_opener(urllib.request.ProxyHandler(), urllib.request.HTTPSHandler(context=_contexto_tls()))
    return _OPENER


def baixar_json(url, tentativas=3):
    """GET com Accept: application/json; 3 tentativas (2 repetições). Devolve o objeto JSON ou None."""
    espera = [2, 6]
    for t in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "pesquisa-regulatoria/1.0"})
            with _opener().open(req, timeout=60) as r:
                corpo = r.read().decode("utf-8")
            if corpo.lstrip().startswith("<"):
                raise ValueError("resposta em XML/HTML em vez de JSON")
            time.sleep(PAUSA)
            return json.loads(corpo)
        except urllib.error.HTTPError as e:
            msg = f"HTTP {e.code}"
            if e.code == 404:
                print(f"  ! {msg} em {url}", file=sys.stderr)
                return None
            extra = 10 if e.code == 429 else 0
        except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError, OSError) as e:
            msg, extra = f"{type(e).__name__}: {e}", 0
        if t < tentativas - 1:
            print(f"  ! {msg} em {url}; nova tentativa em {espera[t] + extra}s", file=sys.stderr)
            time.sleep(espera[t] + extra)
        else:
            print(f"  ! desisti de {url} ({msg})", file=sys.stderr)
    return None


# ---------------------------------------------------------------- texto
def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def limpar(s):
    return re.sub(r"\s+", " ", s or "").strip()


def nome_proprio(s):
    s = limpar(s).strip(" ,.;")
    s = re.sub(r"(['’])\s+", r"\1", s)
    partes = s.split()
    while partes and partes[-1].lower() in PARTICULAS:
        partes.pop()
    s = " ".join(partes)
    if s.isupper():
        s = " ".join(w.lower() if i and w.lower() in PARTICULAS else w.lower().title() for i, w in enumerate(s.split()))
    return s


def data_br(s):
    """dd/mm/aaaa ou dd/mm/aa -> aaaa-mm-dd (None se inválida)."""
    try:
        d, m, a = s.split("/")
        a = int(a) + (2000 if len(a) == 2 else 0)
        return datetime.date(a, int(m), int(d)).isoformat()
    except (ValueError, AttributeError):
        return None


def agencia_da_ementa(ementa):
    t = sem_acento(limpar(ementa))
    for ag, sigla, rx in AGENCIAS:
        if rx.search(t):
            return ag, sigla
    return None


def cargo_normalizado(cargo_texto):
    if not cargo_texto:
        return None
    t = sem_acento(cargo_texto)
    if "ouvidor" in t:
        return "ouvidor"
    if "presidente" in t:
        return "diretor-presidente"
    if "geral" in t:
        return "diretor-geral"
    return "diretor"


# ---------------------------------------------------------------- detalhe (informes)
def reduzir_detalhe(det):
    """Guarda só o que o parser usa: informes úteis (truncados), deliberação, mensagem da Presidência."""
    informes = []
    for a in det.get("autuacoes") or []:
        for i in a.get("informesLegislativos") or []:
            txt = limpar(i.get("descricao"))
            if RX_INFORME_UTIL.search(txt):
                informes.append({"data": (i.get("data") or "")[:10], "colegiado": (i.get("colegiado") or {}).get("sigla"), "descricao": txt[:600]})
    informes.sort(key=lambda x: x["data"])
    return {
        "mensagem": (det.get("identificacaoExterna") or {}).get("identificacao"),
        "deliberacao": det.get("deliberacao") or None,
        "informes": informes,
    }


def analisar_informes(det):
    """Extrai sabatina (data, comissão), pauta agendada, votação em Plenário e ato do DOU. Tudo null se não constar."""
    r = {"comissao_sabatina": None, "data_sabatina": None, "data_sabatina_agendada": None, "votacao_plenario": None, "dou": None, "mandato_ate": None, "reconducao": None}
    agendada = None
    for i in det["informes"]:
        t, col = i["descricao"], i["colegiado"]
        ag = RX_AGENDADA.search(t)
        if ag and col not in (None, "PLEN"):
            agendada = data_br(ag.group(1))
        elif re.search(r"retirada da pauta", t, re.I):
            agendada = None
        if col not in (None, "PLEN") and RX_SAB.search(t) and not re.search(r"REQ\s*\d+/\d{4}.*urg[êe]ncia", t):
            r["comissao_sabatina"] = col
            if re.search(r"recondu[çc][ãa]o", t, re.I):
                r["reconducao"] = True
            expl = RX_DATA_REUNIAO.search(t)
            if expl:
                r["data_sabatina"] = data_br(expl.group(1))
            elif re.search(r"\b(?:nessa|nesta)\s+data\b", t):
                r["data_sabatina"] = i["data"] or None
        v = RX_VOTOS.search(t)
        if v and col in (None, "PLEN") and re.search(r"aprovad|rejeitad", t, re.I):
            txt = limpar(v.group(0))
            num = lambda rx: (lambda m: int(m.group(1)) if m else None)(re.search(rx, txt, re.I))
            r["votacao_plenario"] = {"texto": txt, "sim": num(r"\bsim\b\W*(\d+)"), "nao": num(r"\bn[ãa]o\b\W*(\d+)"), "abstencoes": num(r"\babst\w*\.?\W*(\d+)"), "total": num(r"\btotal\b\W*(\d+)")}
        d = RX_DOU.search(t) if t.lstrip().lower().startswith("publicad") else None
        if d and r["dou"] is None and re.search(r"nomea|o nome d|designa|recondu", t, re.I):
            r["dou"] = {"data": data_br(d.group(4)), "edicao": re.sub(r"\s*-\s*", "-", d.group(1)).upper(), "secao": d.group(2), "pagina": d.group(5), "edicao_extra": bool(re.search(r"extra", d.group(3), re.I)), "texto": t[:500]}
            if re.search(r"recondu[çc][ãa]o", t, re.I):
                r["reconducao"] = True
            elif r["reconducao"] is None and re.search(r"\ba\s+nomea[çc][ãa]o\b", t, re.I):
                r["reconducao"] = False
            m = RX_MANDATO_ATE.search(t)
            if m and MESES.get(m.group(2).lower()):
                try:
                    r["mandato_ate"] = datetime.date(int(m.group(3)), MESES[m.group(2).lower()], int(m.group(1))).isoformat()
                except ValueError:
                    pass
    if r["data_sabatina"] is None:
        r["data_sabatina_agendada"] = agendada
    return r


# ---------------------------------------------------------------- registro
def montar_registro(lista, detalhe, ag, sigla):
    ementa = limpar(lista["ementa"])
    ident = lista["identificacao"]  # "MSF 34/2025"
    num, ano = re.search(r"(\d+)/(\d{4})", ident).groups()
    m_nome = RX_NOME.search(ementa)
    nome = nome_proprio(m_nome.group(1)) if m_nome else None
    resto = ementa[m_nome.end():] if m_nome else ementa
    m_cargo = RX_CARGO.search(ementa)
    cargo_texto = re.sub(r"\s*-\s*", "-", limpar(m_cargo.group(1))) if m_cargo else None
    m_vaga = RX_VAGA_INI.search(resto)
    vaga_texto = limpar(resto[m_vaga.start():]).strip(" ,.;") if m_vaga else None
    vaga_de = None
    if vaga_texto:
        mv = RX_VAGA_DE.search(vaga_texto)
        vaga_de = nome_proprio(mv.group(1)) if mv else None
    m_mand = RX_MANDATO.search(resto)
    sigla_delib = lista.get("siglaTipoDeliberacao")
    aprovada = sigla_delib == "APROVADA_NO_PLENARIO"
    tramitando = lista.get("tramitando") == "Sim"
    info = analisar_informes(detalhe) if detalhe else {"comissao_sabatina": None, "data_sabatina": None, "data_sabatina_agendada": None, "votacao_plenario": None, "dou": None, "mandato_ate": None, "reconducao": None}
    delib_det = (detalhe or {}).get("deliberacao") or {}
    if sigla_delib:
        situacao = delib_det.get("tipoDeliberacao") or SITUACAO_SIGLA.get(sigla_delib) or sigla_delib.replace("_", " ").capitalize()
    else:
        situacao = "Em tramitação" if tramitando else None
    data_aprov = lista.get("dataDeliberacao") if aprovada else None
    url = URL_MATERIA.format(lista["codigoMateria"])
    verificar = []
    if detalhe is None:
        verificar.append("Detalhe do processo no Senado não obtido (falha de rede); sabatina, votação e DOU ausentes até a próxima coleta.")
    if nome is None:
        verificar.append("Nome do indicado não extraído da ementa; ler a ementa.")
    if cargo_texto is None:
        verificar.append("Cargo não extraído da ementa; ler a ementa.")
    if vaga_de is None:
        verificar.append("Ementa não informa de quem é a vaga (vaga_de)." if not vaga_texto else "Nome de quem deixou a vaga não extraído; ver vaga_texto.")
    if detalhe is not None and aprovada and info["data_sabatina"] is None:
        verificar.append(f"Data da sabatina na comissão não consta de forma explícita nos informes do processo; ver tramitação em {url}.")
    if detalhe is not None and aprovada and info["dou"] is None:
        verificar.append("Ato de nomeação no DOU não consta no processo do Senado; confirmar no Diário Oficial da União.")
    if tramitando or (sigla_delib is None):
        verificar.append("Indicação ainda em tramitação no Senado (sem decisão do Plenário na coleta).")
    data_radar = info["data_sabatina"] or info["data_sabatina_agendada"] or data_aprov
    return {
        "ag": ag,
        "agencia": sigla,
        "nome": nome,
        "cargo": cargo_normalizado(cargo_texto),
        "cargo_texto": cargo_texto,
        "vaga_de": vaga_de,
        "vaga_texto": vaga_texto,
        "mandato_texto": limpar(m_mand.group(1)) if m_mand else None,
        "numero_msf": ident,
        "ano": int(ano),
        "mensagem_presidencia": (detalhe or {}).get("mensagem"),
        "reconducao": info["reconducao"],
        "data_apresentacao": lista.get("dataApresentacao"),
        "comissao_sabatina": info["comissao_sabatina"],
        "data_sabatina": info["data_sabatina"],
        "data_sabatina_agendada": info["data_sabatina_agendada"],
        "data_aprovacao_plenario": data_aprov,
        "data_deliberacao": lista.get("dataDeliberacao"),
        "situacao": situacao,
        "situacao_codigo": sigla_delib,
        "votacao_plenario": info["votacao_plenario"],
        "dou": info["dou"],
        "mandato_ate": info["mandato_ate"],
        "data": data_radar,
        "fonte": url,
        "url": url,
        "url_documento": lista.get("urlDocumento"),
        "url_dados": f"{BASE}/{lista['id']}",
        "ementa": ementa,
        "origem": ORIGEM,
        "verificar": verificar,
    }


# ---------------------------------------------------------------- cache
def ler_cache(ano):
    p = CACHE_DIR / f"{ano}.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def detalhe_completo(item):
    """Detalhe já definitivo: dispensa nova consulta (arquivada e, se aprovada, com o ato do DOU)."""
    det = item.get("detalhe")
    if not det or item["lista"].get("tramitando") == "Sim":
        return False
    if item["lista"].get("siglaTipoDeliberacao") == "APROVADA_NO_PLENARIO":
        return analisar_informes(det)["dou"] is not None
    return True


def processar_ano(ano, com_detalhe, hoje, offline=False):
    """Devolve (registros, cache_do_ano, resumo) ou None se a lista do ano não pôde ser obtida nem lida do cache."""
    antigo = ler_cache(ano)
    por_id_antigo = {i["lista"]["id"]: i for i in (antigo or {}).get("msf_agencias", [])}
    lista_ano = None if offline else baixar_json(f"{BASE}?sigla=MSF&ano={ano}")
    if not isinstance(lista_ano, list):
        if antigo is None:
            return None
        if not offline:
            print(f"  ! {ano}: lista indisponível; usando o cache de {antigo.get('coletado_em')}", file=sys.stderr)
        itens, total, autor_outras = antigo["msf_agencias"], antigo.get("total_msf"), antigo.get("indicacoes_fora_do_escopo")
    else:
        itens, autor_outras = [], 0
        for m in lista_ano:
            if "autoridade" not in sem_acento(m.get("tipoConteudo", "")) or "indica" not in sem_acento(m.get("tipoConteudo", "")):
                continue
            alvo = agencia_da_ementa(m["ementa"])
            if not alvo:
                autor_outras += 1
                continue
            ant = por_id_antigo.get(m["id"])
            if ant and detalhe_completo(ant) and ant["lista"] == m:
                det = ant["detalhe"]
            elif com_detalhe:
                bruto = baixar_json(f"{BASE}/{m['id']}")
                det = reduzir_detalhe(bruto) if isinstance(bruto, dict) else (ant or {}).get("detalhe")
            else:
                det = (ant or {}).get("detalhe")
            itens.append({"lista": m, "detalhe": det})
        total = len(lista_ano)
    registros = []
    for it in itens:
        alvo = agencia_da_ementa(it["lista"]["ementa"])
        registros.append(montar_registro(it["lista"], it.get("detalhe"), *alvo))
    itens.sort(key=lambda i: i["lista"]["id"])
    cache = {"ano": ano, "fonte": f"{BASE}?sigla=MSF&ano={ano}", "total_msf": total, "indicacoes_fora_do_escopo": autor_outras, "msf_agencias": itens}
    if antigo and {k: v for k, v in antigo.items() if k != "coletado_em"} == cache:
        cache["coletado_em"] = antigo.get("coletado_em")  # conteúdo igual: mantém a data antiga (idempotente)
    else:
        cache["coletado_em"] = hoje.isoformat()
    return registros, cache, {"total": total, "agencias": len(itens), "fora": autor_outras}


# ---------------------------------------------------------------- principal
def chave_ordem(r):
    return (r.get("data_apresentacao") or r.get("data") or "", r.get("ano") or 0, int(re.search(r"MSF (\d+)/", r.get("numero_msf") or "MSF 0/").group(1)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ano", type=int, help="só este ano (AAAA)")
    ap.add_argument("--desde", type=int, help=f"primeiro ano (padrão {ANO_MIN})")
    ap.add_argument("--atualizar", action="store_true", help="só o ano corrente e o anterior")
    ap.add_argument("--offline", action="store_true", help="não usa a rede: refaz data/sabatinas.json a partir de data/fontes_senado/ (útil após mudar o parser)")
    ap.add_argument("--sem-detalhe", action="store_true", help="não consulta o processo de cada MSF (sem sabatina, votação e DOU)")
    a = ap.parse_args()
    hoje = datetime.date.today()
    if a.ano:
        anos = [a.ano]
    elif a.atualizar:
        anos = [hoje.year - 1, hoje.year]
    else:
        anos = list(range(a.desde or ANO_MIN, hoje.year + 1))
    anos = [x for x in anos if ANO_MIN <= x <= hoje.year]
    if not anos:
        sys.exit("Nenhum ano válido (de %d até %d)." % (ANO_MIN, hoje.year))

    try:
        existentes = json.loads(SAIDA.read_text(encoding="utf-8"))
        if not isinstance(existentes, list):
            existentes = []
    except (OSError, ValueError):
        existentes = []
    manuais = [r for r in existentes if r.get("origem") != ORIGEM]
    do_script = [r for r in existentes if r.get("origem") == ORIGEM]

    novos, caches, falhas, resumo = [], {}, [], {}
    for ano in anos:
        print(f"{ano}: consultando o Senado...", file=sys.stderr)
        res = processar_ano(ano, not a.sem_detalhe, hoje, a.offline)
        if res is None:
            falhas.append(ano)
            print(f"  ! {ano}: sem lista e sem cache; mantendo o que já estava em {SAIDA.name}", file=sys.stderr)
            continue
        regs, cache, rs = res
        novos += regs
        caches[ano] = cache
        resumo[ano] = rs
    if len(falhas) == len(anos):
        sys.exit("Nenhum ano foi obtido (rede?). Nada foi gravado; {} ficou como estava.".format(SAIDA.name))

    refeitos = set(caches)
    mantidos = [r for r in do_script if r.get("ano") not in refeitos]
    saida = sorted(manuais + mantidos + novos, key=chave_ordem, reverse=True)
    SAIDA.write_text(json.dumps(saida, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # cache bruto: só se o conjunto couber em 2 MB
    novos_txt = {ano: json.dumps(c, ensure_ascii=False, indent=1) + "\n" for ano, c in caches.items()}
    outros = sum(p.stat().st_size for p in CACHE_DIR.glob("*.json") if p.stem.isdigit() and int(p.stem) not in caches) if CACHE_DIR.exists() else 0
    total_cache = outros + sum(len(t.encode("utf-8")) for t in novos_txt.values())
    if total_cache <= CACHE_MAX:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        for ano, t in novos_txt.items():
            (CACHE_DIR / f"{ano}.json").write_text(t, encoding="utf-8")
        print(f"cache: {len(novos_txt)} arquivo(s) em {CACHE_DIR.relative_to(RAIZ)} ({total_cache / 1024:.0f} KB no total)", file=sys.stderr)
    else:
        print(f"cache NÃO gravado: {total_cache / 1024 / 1024:.1f} MB passaria de 2 MB", file=sys.stderr)

    # resumo
    print(f"\n{SAIDA.relative_to(RAIZ)}: {len(saida)} registro(s) ({len(novos)} desta rodada, {len(mantidos)} de anos não refeitos, {len(manuais)} manuais)")
    print("ano  MSF no ano  agência  fora do escopo (CVM, CADE, BC, ANCINE, ANSN, DNIT...)")
    for ano in sorted(resumo, reverse=True):
        rs = resumo[ano]
        print(f"{ano}  {rs['total']!s:>10}  {rs['agencias']:>7}  {rs['fora']!s:>14}")
    if falhas:
        print("Anos sem dado nesta rodada:", ", ".join(map(str, falhas)))
    cont = {}
    for r in saida:
        if r.get("origem") == ORIGEM:
            cont.setdefault(r["ag"], 0)
            cont[r["ag"]] += 1
    print("por agência:", ", ".join(f"{ag.upper()} {cont[ag]}" for ag in ORDEM_AG if ag in cont))


if __name__ == "__main__":
    main()
