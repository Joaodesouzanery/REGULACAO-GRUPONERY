"""Valida data/<ag>/mandatos.json e data/<ag>/vacancias.json (a ANTT fica na raiz: data/mandatos.json, data/vacancias.json).
Regras: JSON válido; raiz é lista de objetos; mandatos têm `diretor` ou `nome` e `cargo`; vacâncias têm `cadeira` e `inicio`;
datas de `inicio`, `fim`, `fim_legal`, `saida`, `fim_real` e de `periodos` (de/ate) são AAAA-MM-DD válidas, ou parciais (AAAA, AAAA-MM) SÓ quando declaradas
(`<campo>_tipo` preenchido, ou `tipo` no período); `posse`, `nomeacao_dou` e `senado` começam por data ISO válida (aceitam anotação depois);
início não pode vir depois do fim quando as duas datas são completas.
Uso: python3 pipeline/validar_mandatos.py  (código 1 se houver erro; chamado por checar_integridade.py)"""
import json, re, glob, sys, datetime

ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
PARCIAL = re.compile(r"^(\d{4})(?:-(\d{2}))?$")
COM_ANOTACAO = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:\D.*)?$", re.S)
CAMPOS_DATA = ("inicio", "fim", "fim_legal", "saida", "fim_real")
CAMPOS_ANOTADOS = ("posse", "nomeacao_dou", "senado")


def data_valida(s):
    try: datetime.date.fromisoformat(s); return True
    except ValueError: return False


def checa_data(valor, declarada):
    """None se ok, senão o motivo. declarada = existe justificativa de data parcial (`_tipo`/`tipo`)."""
    if valor in (None, ""): return None
    if not isinstance(valor, str): return f"data não é texto ({valor!r})"
    if ISO.match(valor): return None if data_valida(valor) else f"data inexistente ({valor})"
    m = PARCIAL.match(valor)
    if m:
        if m.group(2) and not 1 <= int(m.group(2)) <= 12: return f"mês inválido ({valor})"
        return None if declarada else f"data parcial sem declaração `_tipo` ({valor})"
    return f"formato inválido ({valor!r}); use AAAA-MM-DD ou parcial declarada"


def checa_arquivo(caminho, vacancia):
    erros = []
    try:
        dados = json.load(open(caminho, encoding="utf-8"))
    except Exception as e:
        return [f"{caminho}: JSON inválido ({e})"]
    if not isinstance(dados, list): return [f"{caminho}: a raiz deve ser uma lista, não {type(dados).__name__}"]
    for n, m in enumerate(dados):
        quem = (m.get("diretor") or m.get("nome") or m.get("cadeira") or "?") if isinstance(m, dict) else "?"
        onde = f"{caminho} [{n}] {quem}"
        if not isinstance(m, dict): erros.append(f"{onde}: item não é objeto"); continue
        if vacancia:
            for k in ("cadeira", "inicio"):
                if not m.get(k): erros.append(f"{onde}: falta `{k}`")
        else:
            if not (m.get("diretor") or m.get("nome")): erros.append(f"{onde}: falta `diretor` (ou `nome`)")
            if not m.get("cargo"): erros.append(f"{onde}: falta `cargo`")
        for k in CAMPOS_DATA:
            r = checa_data(m.get(k), bool(m.get(k + "_tipo")))
            if r: erros.append(f"{onde}: {k}: {r}")
        for k in CAMPOS_ANOTADOS:
            v = m.get(k)
            if v in (None, ""): continue
            mm = COM_ANOTACAO.match(v) if isinstance(v, str) else None
            if not mm or not data_valida(mm.group(1)): erros.append(f"{onde}: {k}: deve começar por data AAAA-MM-DD válida ({v!r})")
        i, f = m.get("inicio"), m.get("fim")
        if isinstance(i, str) and isinstance(f, str) and ISO.match(i) and ISO.match(f) and data_valida(i) and data_valida(f) and i > f:
            erros.append(f"{onde}: inicio ({i}) depois do fim ({f})")
        per = m.get("periodos")
        if per is not None and not isinstance(per, list): erros.append(f"{onde}: `periodos` deve ser lista")
        for p in (per if isinstance(per, list) else []):
            if not isinstance(p, dict): erros.append(f"{onde}: período não é objeto"); continue
            for k in ("de", "ate"):
                r = checa_data(p.get(k), bool(p.get("tipo")))
                if r: erros.append(f"{onde}: periodos.{k}: {r}")
    return erros


def main():
    mand = sorted(glob.glob("data/*/mandatos.json")) + (["data/mandatos.json"] if glob.glob("data/mandatos.json") else [])
    vac = sorted(glob.glob("data/*/vacancias.json")) + (["data/vacancias.json"] if glob.glob("data/vacancias.json") else [])
    erros = []
    for c in mand: erros += checa_arquivo(c, False)
    for c in vac: erros += checa_arquivo(c, True)
    if erros:
        print(f"ERRO: {len(erros)} problema(s) em mandatos/vacâncias:")
        for e in erros: print("  - " + e)
        return 1
    print(f"ok: {len(mand)} mandatos.json e {len(vac)} vacancias.json válidos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
