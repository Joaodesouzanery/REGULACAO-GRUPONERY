"""Confere se cada link «trecho literal ▶ minuto» cai NA FALA: minuto do link a até 15 s do ponto onde o trecho aparece na transcrição.
Uso: python3 pipeline/confere_links.py <documento.html> [--ag aneel] [--tol 15]  → código 1 se algum trecho não for achado ou ficar fora da tolerância.
É o auditar_falas.py com tolerância curta (o padrão dele é 2 min). Votos de quem só «acompanha o relator» têm minuto aproximado: avisar no documento."""
import sys, subprocess, os
a = sys.argv[1:]
if "--tol" not in a: a += ["--tol", "15"]
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "auditar_falas.py")] + a)
sys.exit(1 if r.returncode else 0)
