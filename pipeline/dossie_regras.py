"""Regras puras (sem argv, sem banco) do dossie_entidade.py — testáveis à parte.
Nasceram da conferência de 03/12/2026 (docs/erros_documentos.md, tipos 39–60):
- ids_materia(): números de REH / CP / AP / AI / Despacho / PA / REN citados no assunto, com intervalos («2.847 a 2.853/2021»);
- mesma_materia(): vista/retirada só se liga à decisão da MESMA matéria (mesmo processo com dígito verificador ou mesmo nº de
  REH/CP/AI/PA), nunca a outro assunto só porque as palavras se parecem;
- tema_rx(): siglas do regex de tema (SE = subestação) são sensíveis a maiúsculas, senão o «se» reflexivo casa."""
import re

_N = r"\d{1,3}(?:\.\d{3})+|\d+"
_RUN = rf"(?:{_N})(?:\s*(?:,|e|a|ou)\s*(?:{_N}))*"
# tipo -> (regex do rótulo, sensível a maiúsculas?)
_TIPOS = [("reh", r"REHs?", True), ("reh", r"Resolu[cç][aã]o Homologat[oó]ria", False), ("cp", r"CPs?", True), ("cp", r"Consultas? P[uú]blicas?", False),
          ("ap", r"APs?", True), ("ap", r"Audi[eê]ncias? P[uú]blicas?", False), ("ai", r"AIs?", True), ("ai", r"Autos? de Infra[cç][aã]o", False),
          ("desp", r"Despachos?(?: [A-Z]{2,4})?", False), ("pa", r"PAs?", True), ("pa", r"Propostas? de A[cç][aã]o", False),
          ("ren", r"RENs?", True), ("ren", r"Resolu[cç][aã]o Normativa", False)]  # «RD» não entra: na ANP é o nº da reunião, não da matéria
_PADROES = [(t, re.compile(rf"(?<![\w])(?:{rot})\s*(?:n[ºo°.]+\s*)?(?P<run>{_RUN})(?:\s*/\s*(?P<y>\d{{4}}))?", 0 if cs else re.I)) for t, rot, cs in _TIPOS]


def _num(x): return int(x.replace(".", ""))


def ids_materia(texto):
    """{(tipo, número, ano)}; ano '' quando o texto não traz. Expande «2.847 a 2.853» (até 40 números)."""
    out = set()
    for tipo, rx in _PADROES:
        for m in rx.finditer(texto or ""):
            y = m.group("y") or ""
            if tipo in ("reh", "ren") and not y and not re.search(r"\d{1,3}\.\d{3}", m.group("run")): continue  # «REH 12» sem ano nem milhar: ambíguo
            partes = re.split(r"\s*(,|e|a|ou)\s*", m.group("run"))
            nums = [p for p in partes if re.fullmatch(_N, p)]; seps = [p for p in partes if p in (",", "e", "a", "ou")]
            for k, n in enumerate(nums):
                out.add((tipo, _num(n), y))
                if k > 0 and seps[k - 1] == "a" and 0 < _num(n) - _num(nums[k - 1]) <= 40:
                    for z in range(_num(nums[k - 1]) + 1, _num(n)): out.add((tipo, z, y))
    return out


def proc_full(p):
    """Processo com dígito verificador: 48500.007520/2019-33 (None se a legenda não trouxe o DV)."""
    m = re.search(r"(\d{5})[.\s]?(\d{3})[.\s]?(\d{3})[/\s]?(\d{4})\s*-\s*(\d{2})", p or "")
    return f"{m.group(1)}.{m.group(2)}{m.group(3)}/{m.group(4)}-{m.group(5)}" if m else None


def proc_partes(p):
    """(base, DV ou None): 48610.212101/2022 e 48610.212101/2022-93 têm a mesma base; a legenda nem sempre traz o DV (nem os pontos)."""
    m = re.search(r"(\d{5})[.\s]?(\d{3})[.\s]?(\d{3})\s*/\s*(\d{4})(?:\s*-\s*(\d{2}))?", p or "")
    return (f"{m.group(1)}.{m.group(2)}{m.group(3)}/{m.group(4)}", m.group(5)) if m else None


def _liga(a, b):
    """dois conjuntos de ids casam: mesmo tipo e número, e anos iguais (ou um deles sem ano)."""
    return any(ta == tb and na == nb and (ya == yb or not ya or not yb) for ta, na, ya in a for tb, nb, yb in b)


_GEN = {"energia", "eletrica", "elétrica", "transmissao", "transmissão", "companhia", "centrais", "brasileira", "sociedade", "empresa", "agência", "agencia"}
def _tok(s): return {w for w in re.findall(r"[a-zà-ú0-9]{5,}", (s or "").lower()) if w not in _GEN}


def _regs(t):
    """{(número, ano)} das «Resolução ANP n/aaaa» citadas no assunto."""
    return {(m.group(1), m.group(2)) for m in re.finditer(r"Resolu[cç][aã]o (?:ANP )?(?:n[ºo.]* )?(\d{1,4})/(\d{4})", t or "")}


def _proc_distante(i, j):
    """Processos do mesmo ano com ≥ 4 dígitos diferentes (de 6): outro processo. A legenda troca 1–3 dígitos (000249 × 002429); 001719 × 003353 é outro caso que só cita a mesma consulta."""
    a, b = proc_partes(i["processo"]), proc_partes(j["processo"])
    if not a or not b or a[0][-4:] != b[0][-4:]: return False
    x, y = a[0][6:12].replace(".", ""), b[0][6:12].replace(".", "")
    return len(x) == len(y) == 6 and sum(1 for p, q in zip(x, y) if p != q) >= 4


def mesma_materia(i, j):
    """i = item de origem (vista/retirada); j = candidato posterior. Verdadeiro só se for a mesma matéria."""
    ii, jj = ids_materia(f"{i['assunto']} {i['processo']}"), ids_materia(f"{j['assunto']} {j['processo']}")  # na ANP a «Proposta de Ação nnn/aaaa» vem no campo processo
    if ii and jj and _liga(ii, jj): return not _proc_distante(i, j)
    if _regs(i["assunto"]) & _regs(j["assunto"]):  # revisão/consulta da mesma «Resolução ANP n/aaaa» (sem processo na legenda): exige também texto parecido
        A, B = _tok(i["assunto"]), _tok(j["assunto"])
        if A | B and len(A & B) / len(A | B) >= 0.25: return True
    pi, pj = proc_partes(i["processo"]), proc_partes(j["processo"])
    if pi and pj and pi[0] == pj[0] and (not pi[1] or not pj[1] or pi[1] == pj[1]):  # mesma base; DV iguais ou algum ausente (DV diferente = outro processo)
        if ii and jj and not _liga(ii, jj): return False       # mesmo processo, documentos diferentes (REH × CP): outra matéria
        if re.match(r"\s*abertura de (consulta|audi)", j["assunto"] or "", re.I) and not re.search(r"consulta|audi[eê]ncia", i["assunto"] or "", re.I): return False
        A, B = _tok(i["assunto"]), _tok(j["assunto"])
        ti, tj = _tok(i["interessado"] if "interessado" in i.keys() else ""), _tok(j["interessado"] if "interessado" in j.keys() else "")
        return (bool(A | B) and len(A & B) / len(A | B) >= 0.2) or bool(ti & tj)
    return False


# --- tema: siglas sensíveis a maiúsculas ---------------------------------------------------------------------------
def tema_rx(s):
    """Compila o regex de tema (re.I) mas com «SE <Letra>» (subestação) sensível a maiúsculas: «se o», «se t»… não são subestação."""
    s = re.sub(r"(?<!\(\?-i:)\\bSE \[A-Z\]", r"(?-i:\\bSE [A-Z])", s)
    return re.compile(s, re.I)
