"""Dados do Documento 2 «Temas mais votados do mês» (pacote cliente completo, docs/PACOTE_CLIENTE_SPEC.md, 04/12/2026).
Biblioteca sem argv: o gerador de páginas é pipeline/temas_mes.py. Agnóstico de agência: setor, nome e foto vêm de design.SETOR_AG / design.NOME_AG e do
empresa.json; nenhum número fixo: tudo vem da base (itens, votos e temas do mês), do calendário oficial e dos vídeos do canal.
Regras que esta biblioteca aplica (docs/erros_documentos.md):
- rótulo de desfecho só por desfecho.rotulo_item (campo «resultado»); retirada, adiamento e vista não são decisão (desfecho.SEM_DECISAO) e não entram em
  divergência nem em % de decisão;
- item = (reunião, item) deduplicado só ENTRE vídeos diferentes da mesma sessão (nunca dentro do mesmo vídeo); votação em bloco não é item;
- votos classificados por pacote_votos (mesma regra de divergência do Doc1A/dossiê); relatoria = relator do item (ata), inclusive ex-diretor sem linha de voto;
- fala literal só do tipo «fala_no_minuto», só segmento com marca de voto em 1ª pessoa, sem tratamento de advogado, sem citar o próprio votante em 3ª pessoa;
- recorte do cliente (skill recorte-entidade): parte, citada, tema com outra parte ou fora; no modo setor («pares» no empresa.json) o recorte é o tema do setor."""
import os, re, json, datetime, collections, unicodedata, difflib, sqlite3
import design as d, desfecho as DF, mapa_tema, prazos, recorte_entidade as RE_, dossie_regras as RG, qualidade_lib as QL, pacote_votos as PV

HOJE = datetime.date.today()
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
E = d.E
def dt(s):
    """date a partir de «AAAA-MM-DD», «AAAA-MM» ou «AAAA» (datas parciais viram o dia 1)."""
    t = str(s)[:10]
    return datetime.date.fromisoformat(t + "-01-01"[len(t) - 4:] if len(t) in (4, 7) else t)
fmtd = lambda s: dt(s).strftime("%d/%m/%Y") if s and re.match(r"\d{4}-\d\d-\d\d", str(s)) else str(s or "—")
mes_extenso = lambda m: f"{MESES[int(m[5:7]) - 1]} de {m[:4]}"
mm_aaaa = lambda s: f"{str(s)[5:7]}/{str(s)[:4]}"
plural = lambda n, s, p: f"{n} {s if n == 1 else p}"


# ------------------------------------------------------------------ base e rótulos
def caminho_db(ag): return "data/regulacao.db" if ag == "antt" else f"data/{ag}/regulacao.db"


def conectar(ag):
    p = caminho_db(ag)
    if not os.path.exists(p): raise SystemExit(f"base da agência {ag} não encontrada: {p}")
    c = sqlite3.connect(p, timeout=60); c.row_factory = sqlite3.Row
    return c


_PAL = {"gas": "gás", "exploracao": "exploração", "producao": "produção", "regulamentacao": "regulamentação", "fiscalizacao": "fiscalização", "sancoes": "sanções",
        "judicializacao": "judicialização", "onibus": "ônibus", "concessoes": "concessões", "rodoviarias": "rodoviárias", "leilao": "leilão", "otimizacao": "otimização",
        "reequilibrio": "reequilíbrio", "participacao": "participação", "pedagio": "pedágio", "inovacao": "inovação", "construcao": "construção", "arrecadacao": "arrecadação",
        "titulos": "títulos", "criticos": "críticos", "seguranca": "segurança", "autorizacao": "autorização", "navegacao": "navegação", "portuarias": "portuárias",
        "governanca": "governança", "servicos": "serviços", "concessao": "concessão", "mediacao": "mediação", "comercializacao": "comercialização", "distribuicao": "distribuição",
        "geracao": "geração", "regulacao": "regulação", "transmissao": "transmissão", "tarifaria": "tarifária", "revisao": "revisão"}
_TEMA_ROT = {"exploracao_producao": "Exploração e produção", "gas_natural": "Gás natural", "tarifa_modicidade": "Tarifa e modicidade", "ambiental_social": "Ambiental e social",
             "agregados_construcao": "Agregados para construção", "leilao_otimizacao": "Leilão e otimização", "cfem_arrecadacao": "CFEM e arrecadação", "garimpo_pla": "Garimpo e PLA",
             "outorga_titulos": "Outorga e títulos", "barragens_seguranca": "Barragens e segurança", "arrendamento_porto_organizado": "Arrendamento em porto organizado",
             "tup_autorizacao": "TUP e autorização", "navegacao_afretamento": "Navegação e afretamento", "governanca_tcu": "Governança e TCU", "servicos_terminais": "Serviços e terminais",
             "concessao_porto_hidrovia": "Concessão de porto e hidrovia", "pedagio_freeflow": "Pedágio e free flow", "sandbox_inovacao": "Sandbox e inovação",
             "onibus_fretamento": "Ônibus: fretamento", "onibus_regular": "Ônibus: serviço regular", "onibus_semiurbano": "Ônibus: semiurbano", "cde_encargos": "CDE e encargos",
             "tarifas_revisao_tarifaria": "Tarifas e revisão tarifária", "distribuicao_qualidade": "Distribuição e qualidade", "outorgas_geracao": "Outorgas de geração"}


def rotulo_tema(slug):
    """Rótulo de tema com acento a partir do slug da base (agnóstico de agência: tabela de rótulos conhecidos + fallback por palavra)."""
    if slug in _TEMA_ROT: return _TEMA_ROT[slug]
    k = slug.replace("_", " ").lower()
    from pdf_leve import TEMAS
    if k in TEMAS: return TEMAS[k]
    return " ".join(_PAL.get(w, w) for w in k.split()).capitalize()


def rotulo_sessao(ag, numero, data):
    """Rótulo curto da sessão: ANP «RD n», ANEEL «nª RPO AAAA» (Extraordinária «RPE»), outras «nª reunião»."""
    n = str(numero or "").strip(); ano = str(data)[:4]
    n = re.sub(r"Reuni[aã]o P[uú]blica Ordin[aá]ria( da Diretoria)?( da ANEEL)?( de)?", "RPO", n)
    n = re.sub(r"Reuni[aã]o P[uú]blica Extraordin[aá]ria( da Diretoria)?( de)?", "RPE", n)
    if n.isdigit(): return f"RD {n}" if ag == "anp" else f"{n}ª RPO {ano}" if ag == "aneel" else f"{n}ª reunião"
    m = re.match(r"(\d+)ª?\s*(Ordin[aá]ria|Extraordin[aá]ria)\s*(\d{4})?", n)
    if m and ag == "aneel": return f"{m.group(1)}ª {'RPO' if m.group(2).lower().startswith('ord') else 'RPE'} {m.group(3) or ano}"
    if re.match(r"\d", n): return ("RD " if ag == "anp" else "") + n
    return n or fmtd(data)


# ------------------------------------------------------------------ itens do mês
def mes_de_referencia(c, mes):
    """O mês pedido, se tem item na base; senão o mês mais recente até ele com item (e, na falta, o mais recente da base)."""
    tem = lambda m: c.execute("select count(*) from itens i join reunioes r on r.id=i.reuniao_id where r.data like ?", (m + "%",)).fetchone()[0] > 0
    if tem(mes): return mes
    ant = [r[0] for r in c.execute("select distinct substr(r.data,1,7) from itens i join reunioes r on r.id=i.reuniao_id where r.data<=? order by 1 desc", (mes + "-31",))]
    if ant: return ant[0]
    return c.execute("select substr(max(data),1,7) from reunioes").fetchone()[0]


def _w5(s): return set(re.findall(r"\w{5,}", (s or "").lower()))


def dedup(its, nv):
    """Mesma sessão gravada em dois vídeos (partes, repetição, data trocada em 1 dia): fica o item com mais votos. NUNCA junta itens do mesmo vídeo/reunião
    (docs/erros_documentos.md 82). Critérios entre vídeos: mesmo nº de item, mesmo processo, ou assunto parecido (Jaccard ≥ 0,6), a ≤ 2 dias."""
    out = []
    for i in its:
        di = dt(i["data"]); ki = prazos.chave(i["processo"]); n_i = str(i["item"]).split()[-1]
        dup = next((j for j in out if j["reuniao_id"] != i["reuniao_id"] and abs((dt(j["data"]) - di).days) <= 2
                    and (str(j["item"]).split()[-1] == n_i or (ki and prazos.chave(j["processo"]) == ki)
                         or (len(_w5(j["assunto"]) | _w5(i["assunto"])) > 0 and len(_w5(j["assunto"]) & _w5(i["assunto"])) / len(_w5(j["assunto"]) | _w5(i["assunto"])) >= 0.6))), None)
        if not dup: out.append(i)
        elif nv.get(i["id"], 0) > nv.get(dup["id"], 0): out[out.index(dup)] = i
    return out


def _ordem_item(i):
    m = re.match(r"\d+", str(i["item"]).strip())
    return int(m.group()) if m else 999


def carregar_itens(c, mes):
    """(itens do mês deduplicados, mais recentes primeiro; linhas de votação em bloco). Cada item: dict com data, numero, video_id, rid."""
    nv = dict(c.execute("select item_id, count(*) from votos group by item_id").fetchall())
    rs = [dict(r) for r in c.execute("select i.*, r.data, r.numero, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where r.data like ? order by r.data, i.id", (mes + "%",))]
    rs = dedup(rs, nv)
    blocos = [i for i in rs if d.eh_bloco(i)]
    its = [i for i in rs if not d.eh_bloco(i)]
    its.sort(key=lambda i: (i["data"], -_ordem_item(i), -i["id"]), reverse=True)  # mais recente primeiro; dentro da sessão, ordem da pauta
    its.sort(key=lambda i: (i["data"][:10], 0), reverse=True)
    grp = collections.OrderedDict()
    for i in its: grp.setdefault((i["data"][:10], i["reuniao_id"]), []).append(i)
    its = [x for k in sorted(grp, reverse=True) for x in sorted(grp[k], key=lambda i: (_ordem_item(i), i["id"]))]
    return its, blocos


# ------------------------------------------------------------------ recorte do cliente
class Recorte:
    """Papel do item no recorte da entidade (empresa.json). chave: parte | par | setor | nomeada | citada | tema | fora. no_recorte: parte/par/setor/nomeada."""
    def __init__(self, emp):
        self.emp = emp or {}
        ent = self.emp.get("regex_entidade") or "|".join(re.escape(a) for a in self.emp.get("aliases", [])) or r"$^"
        self.rxe = re.compile(r"\b(?:" + ent + r")\b", re.I)
        self.rxt = RG.tema_rx(self.emp["regex_tema"]) if self.emp.get("regex_tema") else None
        self.exc = re.compile(self.emp["regex_excluir"], re.I) if self.emp.get("regex_excluir") else None
        self.setor = bool(self.emp.get("pares")) or self.emp.get("modo") == "setor"
        self.rxp = re.compile(self.emp["pares"], re.I) if self.emp.get("pares") else None
        self.nome = (self.emp.get("nome") or "").split("(")[0].strip()
        self.rotulo = self.emp.get("recorte_rotulo") or ""
        self.curto = re.split(r"[:(]", self.rotulo)[0].strip() or "recorte do cliente"
        self.ativo = bool(emp) and bool(self.emp.get("nome"))

    def par(self, i):
        if not (self.setor and self.rxp): return None
        t = f"{i['interessado'] or ''} {i['assunto'] or ''}"
        m = self.rxp.search(t) or self.rxp.search(t.replace("z", "s").replace("Z", "S"))
        return m.group(0).replace("Ultragaz", "Ultragás") if m else None

    def papel(self, i):
        if not self.ativo: return "fora"
        it, a, r = i["interessado"] or "", i["assunto"] or "", (i["resumo"] if "resumo" in i.keys() else "") or ""
        if d.eh_bloco(i) or RE_.BLOCO.search(f"{it} {a}"): return "fora"
        if self.exc and self.exc.search(f"{a} {it}"): return "fora"
        if self.setor:
            if self.rxt and self.rxt.search(f"{it} {a}"):  # modo setor: o recorte é o tema (no interessado ou no assunto); a entidade e os pares são marcados
                if self.rxe.search(RE_.nucleo(it) if it else a): return "parte"
                if self.rxe.search(it): return "nomeada"
                return ("par" if self.par(i) else "setor")
            return "citada" if self.rxe.search(f"{it} {a}") else "fora"
        if RE_.da_entidade(self.emp, it, a, r) and (not self.rxt or self.rxt.search(RE_.RAP_PERT.sub("", f"{a} {r}"))): return "parte"
        if self.rxe.search(f"{it} {a}"): return "citada"
        if self.rxt and self.rxt.search(RE_.RAP_PERT.sub("", f"{a} {r}")): return "tema"
        return "fora"

    def no_recorte(self, i): return self.papel(i) in ("parte", "par", "setor", "nomeada")

    def marca(self, i):
        """(símbolo, texto curto) para a tabela: ● no recorte; ○ citada ou mesmo tema com outra parte; vazio fora."""
        p = self.papel(i)
        if p in ("parte", "nomeada"): return "●", f"{self.nome} é parte" if p == "parte" else f"{self.nome} nomeada no interessado"
        if p == "par": return "●", f"par: {self.par(i)}"
        if p == "setor": return "●", f"item do setor ({self.curto})"
        if p == "citada": return "○", f"{self.nome} citada (não é a parte)"
        if p == "tema": return "○", f"mesmo tema ({self.curto}), outra parte"
        return "", ""

    def ultimos(self, c, antes_de, n=3):
        """Últimos n itens do recorte antes de uma data (para mostrar onde o cliente apareceu pela última vez quando o mês não tem item dele)."""
        if not self.ativo: return []
        nv = dict(c.execute("select item_id, count(*) from votos group by item_id").fetchall())
        rs = [dict(r) for r in c.execute("select i.*, r.data, r.numero, r.video_id from itens i join reunioes r on r.id=i.reuniao_id where r.data<? order by r.data, i.id", (antes_de,))]
        rs = [i for i in rs if self.no_recorte(i)]
        return list(reversed(dedup(rs, nv)))[:n]


# ------------------------------------------------------------------ pessoas
def carregar_mandatos(D):
    p = f"{D}/mandatos.json"
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []


def _fim(x): return str(x.get("fim_real") or x.get("saida") or x.get("fim_legal") or x.get("fim") or "9999")[:10]


class Pessoas:
    """Cargo, ordem (Diretor-Geral, titulares por início, substitutos, ex-diretores) e anos de ex-diretor, a partir de mandatos.json."""
    def __init__(self, MAND, c, mes):
        self.M = MAND; self.mes = mes
        self.ini = f"{mes}-01"; self.fim = (dt(self.ini) + datetime.timedelta(days=32)).replace(day=1).isoformat()
        self.PV = {r[0]: (r[1], r[2]) for r in c.execute("select v.diretor, min(substr(r.data,1,10)), max(substr(r.data,1,10)) from votos v join itens i on i.id=v.item_id join reunioes r on r.id=i.reuniao_id group by v.diretor")}
        self.faltam = set()

    def _vigente(self, n):
        return next((x for x in self.M if x["diretor"] == n and _fim(x) >= HOJE.isoformat()), None)

    def _no_mes(self, n):
        ms = [x for x in self.M if x["diretor"] == n]
        ms_mes = [x for x in ms if str(x.get("inicio") or "0000")[:10] < self.fim and _fim(x) >= self.ini]
        return (sorted(ms_mes, key=lambda x: str(x.get("inicio") or ""))[-1] if ms_mes else (sorted(ms, key=lambda x: str(x.get("inicio") or ""))[-1] if ms else None))

    def eh_sub(self, n):
        x = self._vigente(n) or self._no_mes(n) or {}
        return "substitut" in (str(x.get("situacao", "")) + str(x.get("cargo", ""))).lower()

    def ex(self, n):
        return n in {x["diretor"] for x in self.M} and not self._vigente(n)

    def grupo(self, n):
        if not any(x["diretor"] == n for x in self.M):
            self.faltam.add(n); return 1
        if self.ex(n): return 3
        x = self._vigente(n); cargo = str(x.get("cargo", "")).lower()
        if self.eh_sub(n): return 2
        return 0 if re.search(r"geral|presidente", cargo) else 1

    def ordem(self, nomes):
        def k(n):
            x = self._vigente(n) or self._no_mes(n) or {}
            return (self.grupo(n), str(x.get("inicio") or "9999"), n)
        return sorted(nomes, key=k)

    def cargo(self, n):
        x = self._no_mes(n)
        if not x: return "cargo a confirmar"
        return re.sub(r"\s*\([^)]*\)|;.*", "", str(x.get("cargo") or "")).strip() or "cargo a confirmar"

    def iniciais(self, n): return "".join(w[0] for w in re.findall(r"[A-Za-zÀ-ú]+", n) if w[0].isupper())[:2] or n[:2].upper()

    def ex_anos(self):
        """{nome: 'AAAA–AAAA'} dos ex-diretores desta agência (pdf_leve.EX_ANOS: «(ex-diretor, AAAA–AAAA)» em todo texto, cada página é lida sozinha)."""
        out = {}
        for n in {x["diretor"] for x in self.M if " " in x["diretor"]}:
            if not self.ex(n): continue
            ms = [x for x in self.M if x["diretor"] == n]
            a = min([str(x.get("inicio") or "9999")[:4] for x in ms] + ([self.PV[n][0][:4]] if n in self.PV else []))
            b = max(_fim(x)[:4] for x in ms)
            if b == "9999" and n in self.PV: b = self.PV[n][1][:4]
            out[n] = f"{a}–{b}"
        return out


# ------------------------------------------------------------------ votos e posições
def _conferida(v):
    """Autoria de vista só vale se a ata/resultado nomeia o diretor (docs/erros_documentos.md 66)."""
    return any(re.search(w, v["resultado"] or "", re.I) for w in v["diretor"].split() if len(w) > 3)


def classificar(c, its, mes, canon):
    """Votos do mês (classificados por pacote_votos), com a relatoria lida do ITEM: o relator da ata é «relatou» mesmo quando a análise grava o voto dele como «vencido»."""
    ids = {i["id"] for i in its}
    votos = PV.carregar(c, f"{mes}-01", f"{mes}-31", ids)
    PV.classificar(votos)
    por = collections.defaultdict(list)
    for v in votos: por[v["item_id"]].append(v)
    REL = {}
    for i in its:
        r = next((v["diretor"] for v in por[i["id"]] if v["eh_relator"] or v["categoria"] == "relator"), None) or canon(i["relator"])
        REL[i["id"]] = r
        cls = DF.classe(i["resultado"])
        for v in por[i["id"]]:
            if r and v["diretor"] == r and not (cls == "retirado"):
                venc = v["categoria"] == "vencido" or "vencid" in (v["voto"] or "").lower() or DF.relator_vencido(i["resultado"])
                v["b"] = "relatou"; v["rel_vencida"] = bool(v.get("rel_vencida") or venc)
    return votos, por, REL


def rot_voto(v):
    """Posição do diretor no item, em palavras factuais."""
    b, cat, t = v["b"], v["categoria"], (v["voto"] or "").lower()
    if b == "relatou": return "relatoria vencida" if v["rel_vencida"] else "relator(a)"
    if b == "vista":
        if cat == "vista": return "pediu vista" if _conferida(v) else "vista (autoria não confirmada pela ata)"
        return "voto-vista"
    if b == "divergiu": return "voto vencido" if (cat == "vencido" or "vencid" in t) else "divergiu"
    if b == "acompanhou": return "acompanhou"
    if b == "retirada": return "relator(a) do item retirado"
    if cat == "vista": return "vista registrada (autoria não confirmada pela ata)"
    return "sem voto registrado"


def canon_fabrica(c):
    nomes = {r[0] for r in c.execute("select distinct diretor from votos")}
    def canon(t):
        t = (t or "").strip(" .;,()")
        if not t: return None
        for n in sorted(nomes, key=len, reverse=True):
            if n.lower() == t.lower() or (len(n.split()[-1]) > 3 and n.split()[-1].lower() in [w.lower() for w in re.findall(r"[\wÀ-ú]+", t)]): return n
        return None
    return canon


# ------------------------------------------------------------------ falas literais
_SEG = re.compile(r"\s*>>\s*")
_ADV = re.compile(r"\b(?:Dr|Dra|doutora?)\.?\s+[A-ZÁÉÍÓÚÂÊÔ]|advogad|sustenta[cç][aã]o oral", re.I)
_CONF = re.compile(r"conflito de interesse", re.I)
CUE = {"relatou": re.compile(r"\bmeu voto\b|\bpasso (?:direto )?(?:ao|à)\b|dispensa d[ae] leitura|\bn[ãa]o ler\b|\bvou ler\b|\bvou relatar\b|\bvou propor\b|\bvou (?:indeferir|deferir|negar|dar|conhecer|votar|aprovar)\b|diante do exposto|\bvoto por\b|\bproponho\b|pe[çc]o (?:licen[çc]a|permiss[ãa]o)|\bpe[çc]o (?:a )?dispensa\b|solicit\w+ (?:a )?dispensa", re.I),
       "pediu vista": re.compile(r"\b(?:eu )?(?:vou|irei) (?:pedir|solicitar)\b[^.?!]{0,25}\bvistas?\b|\bpe[çc]o\b[^.?!]{0,25}\bvistas?\b|\bsolicito\b[^.?!]{0,25}\bvistas?\b", re.I),
       "voto-vista": re.compile(r"\bvoto[- ]vista\b|\bmeu voto\b|\bmantenho\b|\bvoto por\b|pedido de vistas?", re.I),
       "divergiu": re.compile(r"\bdivirjo\b|\bdiverg\w+|\bn[ãa]o acompanho\b|\bacompanho a diverg[êe]ncia\b|\beu voto (?:por|pelo|no|contr)|\bvoto por\b|\bnego provimento\b|\bacompanho o voto divergente\b", re.I)}


def _tokens(s): return re.findall(r"[a-z]+", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode())


def cita_a_si(texto, nome):
    """O trecho nomeia o próprio votante (em 3ª pessoa: «a proposta da diretora Ludmila…»)? Compara com a grafia ruidosa da legenda (Ludmila × Ludimila)."""
    alvos = [w for w in _tokens(nome) if len(w) > 3]
    return any(difflib.SequenceMatcher(None, a, w).ratio() >= 0.8 for w in _tokens(texto) if len(w) > 3 for a in alvos)


def fala_propria(v, cue_key, maxlen=210):
    """Trecho literal do próprio diretor no minuto do voto (só `fala_no_minuto`): o primeiro segmento (entre «>>», troca de falante) que traz a marca da posição
    em 1ª pessoa; a citação começa na frase dessa marca. Devolve None se o trecho chama o votante pelo nome, trata advogado por «Dr.»/«Dra.», cita conflito de
    interesse ou traz anotação da legenda ([música], [risadas]) nos primeiros 60 caracteres."""
    t = v.get("trecho") or ""
    if v.get("trecho_tipo") != "fala_no_minuto" or not t.strip() or _CONF.search(t): return None
    cue = CUE[cue_key]
    for seg in _SEG.split(t):
        seg = seg.strip()
        if len(seg) < 30: continue
        sents = re.split(r"(?<=[.!?])\s+", seg)
        for k, s in enumerate(sents):
            if not cue.search(s) or s.rstrip().endswith("?"): continue
            frag = " ".join(sents[k:])
            m = re.search(r"\[[^\]]{1,25}\]", frag)
            if m and m.start() < 60: continue
            if m: frag = frag[:m.start()].rstrip(" ,;")
            m = re.search(r"(?<![\d.])\d{5,}", frag)  # nº de processo falado (inteiro, com ou sem pontos): a citação para antes dele
            if m:
                frag = frag[:m.start()].rstrip(" ,;:")
                frag = re.sub(r"[,;:]?\s*(?:d?[oa]s? )?(?:processo|process)s?(?:\s+(?:n[ºo°.]|número))?\s*$", "", frag, flags=re.I).rstrip(" ,;:")
            if _ADV.search(frag) or cita_a_si(frag, v["diretor"]) or len(frag) < 40: continue
            q = PV.corte_limpo(frag, maxlen).strip()
            return q.rstrip(".,;:- ") + ("…" if q.endswith("…") and not q.rstrip(".,;:- ").endswith("…") else "") if q else None
    return None


def cue_do_voto(v):
    b = v["b"]
    if b == "relatou": return "relatou"
    if b == "vista": return "pediu vista" if v["categoria"] == "vista" else "voto-vista"
    if b == "divergiu": return "divergiu"
    return None


# ------------------------------------------------------------------ cobertura do mês
def _data_titulo(x):
    m = re.search(r"(\d{1,2})\s+de\s+(\w+)\s+de\s+(20\d\d)", x.get("titulo", ""), re.I)
    if m and m.group(2).lower() in MESES: return f"{m.group(3)}-{MESES.index(m.group(2).lower()) + 1:02d}-{int(m.group(1)):02d}"
    m = re.search(r"(\d{1,2})/(\d{1,2})/(20\d\d)", x.get("titulo", ""))
    return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}" if m else None


def cobertura_mes(c, ag, D, mes, its_por_data):
    """Sessões do mês (datas distintas): lidas e analisadas · no canal sem texto · só no calendário oficial (sem registro na base). Devolve dict."""
    ld = lambda p, x: json.load(open(p, encoding="utf-8")) if os.path.exists(p) else x
    V = [json.loads(l) for l in open(f"{D}/videos.jsonl", encoding="utf-8") if l.strip()] if os.path.exists(f"{D}/videos.jsonl") else []
    rs = [dict(r) for r in c.execute("select id, video_id, numero, data, formato from reunioes where data like ? order by data, id", (mes + "%",))]
    # sessões lidas: mesma data (≤ 2 dias) e mesmo nº = a mesma sessão em 2 ou mais vídeos
    sess = []
    for r in rs:
        k = (re.match(r"\d+", str(r["numero"] or "")) or [None])[0]
        s = next((s for s in sess if k and s["k"] == k and abs((dt(s["data"]) - dt(r["data"])).days) <= 2), None)
        if s: s["videos"].append(r["video_id"])
        else: sess.append({"k": k, "data": r["data"][:10], "numero": r["numero"], "videos": [r["video_id"]], "rotulo": rotulo_sessao(ag, r["numero"], r["data"])})
    datas_lidas = [dt(s["data"]) for s in sess]
    tx = lambda v: os.path.exists(f"{D}/transcricoes/{v['id']}.json")
    an = lambda v: os.path.exists(f"{D}/analise/{v['id']}.analise.json")
    doc_mes = lambda v: ((v.get("data") or _data_titulo(v) or "")[:7] == mes)
    vids = [v for v in V if v.get("tipo") == "diretoria" and not v.get("duplicata_de") and doc_mes(v)]
    sem_texto, repetidos = [], 0
    for v in vids:
        if an(v): continue
        vd = v.get("data") or _data_titulo(v)
        if vd and any(abs((dt(vd) - s).days) <= 1 for s in datas_lidas): repetidos += 1; continue  # outro vídeo de uma sessão já lida
        sem_texto.append({"data": (vd or "")[:10], "titulo": v.get("titulo", ""), "id": v["id"], "texto": tx(v)})
    cal_p = f"{D}/calendario.json"; cal = ld(cal_p, None)
    sem_reg = []
    if cal:
        conhecidas = datas_lidas + [dt(x["data"]) for x in sem_texto if x["data"]]
        for x in sorted(cal, key=lambda x: x.get("data", "")):
            if not re.match(r"\d{4}-\d\d-\d\d$", x.get("data") or "") or not x["data"].startswith(mes) or "circuito" in (x.get("formato") or "").lower(): continue
            if x["data"] > HOJE.isoformat(): continue
            if not any(abs((dt(x["data"]) - k).days) <= 1 for k in conhecidas): sem_reg.append({"data": x["data"], "reuniao": str(x.get("reuniao") or ""), "tipo": x.get("tipo") or "", "fonte": x.get("fonte") or ""})
    for s in sess:
        its = its_por_data.get(s["data"], [])
        s["itens"] = len(its); s["decididos"] = sum(1 for i in its if DF.eh_decisao(i["resultado"])); s["sem_decisao"] = s["itens"] - s["decididos"]
    return {"sessoes": sess, "sem_texto": sem_texto, "sem_registro": sem_reg, "videos": len(vids), "repetidos": repetidos, "calendario": bool(cal),
            "total": len(sess) + len(sem_texto) + len(sem_reg)}


def qualidade(ag):
    """Taxa da conferência cega lida de agencias/<ag>/qualidade (qualidade_lib), sem marcação markdown."""
    q = QL.resumo(ag)
    return re.sub(r"\*\*", "", q) if q else None


# ------------------------------------------------------------------ temas e contexto de 12 meses
def temas_do_item(c, item_id):
    return [t for (t,) in c.execute("select tema from item_temas where item_id=? and tema!='outros' order by tema", (item_id,))]


def divergente(i, por):
    """Item decidido com voto divergente ou vencido (inclui relator vencido). Vista, retirada e adiamento ficam fora (não são decisão)."""
    return DF.eh_decisao(i["resultado"]) and any(v["b"] == "divergiu" or (v["b"] == "relatou" and v["rel_vencida"]) for v in por.get(i["id"], []))


def meses_com_item(c, ate_mes, n):
    """Até n meses (mais recente primeiro) com item na base, do mês pedido para trás."""
    return [r[0] for r in c.execute("select distinct substr(r.data,1,7) m from itens i join reunioes r on r.id=i.reuniao_id where substr(r.data,1,7)<=? order by m desc limit ?", (ate_mes, n))]


def contexto(c, canon, ate_mes, n=12):
    """Contagem mensal (itens, decididos, com divergência, vista) dos n meses até ate_mes, com a MESMA regra do mês do documento."""
    out = []
    for m in meses_com_item(c, ate_mes, n):
        its, _ = carregar_itens(c, m)
        _, por, _ = classificar(c, its, m, canon)
        out.append({"mes": m, "itens": len(its), "dec": sum(1 for i in its if DF.eh_decisao(i["resultado"])),
                    "div": sum(1 for i in its if divergente(i, por)), "vista": sum(1 for i in its if DF.classe(i["resultado"]) == "vista")})
    return out
