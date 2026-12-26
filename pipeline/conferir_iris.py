#!/usr/bin/env python3
"""Compara o que está no outro sistema (CSV exportado do resultado de conferencia.sql) com o último pacote gerado por exportar_iris.py.
Uso: python3 pipeline/conferir_iris.py <exportado.csv> [pacote.zip]   Saída: lista de agência/mês com diferença (reuniões, deliberações, votos)."""
import sys, csv, io, glob, zipfile
if len(sys.argv) < 2: raise SystemExit(__doc__)
z = sys.argv[2] if len(sys.argv) > 2 else sorted(glob.glob("exportacoes_iris/iris_gostinho_*.zip"))[-1]
esp = {(r["agencia"], r["mes"]): r for r in csv.DictReader(io.StringIO(zipfile.ZipFile(z).read("conferencia_esperada.csv").decode()))}
la = {(r["agencia"], r["mes"]): r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig"))}
dif = 0
for k in sorted(set(esp) | set(la)):
    e, l = esp.get(k), la.get(k)
    if not l: print(f"FALTA no sistema: {k[0]} {k[1]} (esperado {e['deliberacoes']} deliberações, {e['votos']} votos)"); dif += 1; continue
    if not e: print(f"SOBRA no sistema: {k[0]} {k[1]} ({l['deliberacoes']} deliberações)"); dif += 1; continue
    d = [f"{c}: sistema {l[c]} × pacote {e[c]}" for c in ("reunioes", "deliberacoes", "votos") if str(l.get(c)) != str(e[c])]
    if d: print(f"DIFERENTE: {k[0]} {k[1]} | " + "; ".join(d)); dif += 1
print(f"pacote: {z} | {len(esp)} agência/mês esperados | {dif} com diferença" + ("" if dif else " | tudo bate"))
