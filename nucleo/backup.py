# -*- coding: utf-8 -*-
"""
Copia de seguranca dos perfis antes de qualquer mudanca.
  python backup.py salvar    PASTA ARQUIVO.zip
  python backup.py restaurar ARQUIVO.zip PASTA      (a PASTA atual fica guardada em PASTA.antes-de-restaurar)
  python backup.py ultimo    PASTA_DE_BACKUPS PREFIXO   (mostra o zip mais recente com esse prefixo)
"""
import glob, os, shutil, sys, zipfile

acao = sys.argv[1]
if acao == "salvar":
    src, zf = sys.argv[2], sys.argv[3]
    if not os.path.isdir(src):
        print("nada para salvar (pasta nao existe): " + src); sys.exit(0)
    os.makedirs(os.path.dirname(os.path.abspath(zf)), exist_ok=True)
    n = 0
    with zipfile.ZipFile(zf, "w", zipfile.ZIP_DEFLATED) as z:
        for raiz, _, arqs in os.walk(src):
            for a in arqs:
                p = os.path.join(raiz, a)
                try:
                    z.write(p, os.path.relpath(p, src)); n += 1
                except OSError as e:
                    print("  pulado (em uso?): " + p)
    print(f"backup: {n} arquivos -> {zf}")
elif acao == "restaurar":
    zf, dst = sys.argv[2], sys.argv[3]
    dst = os.path.abspath(dst); novo = dst + ".restaurando"; antes = dst + ".antes-de-restaurar"
    shutil.rmtree(novo, ignore_errors=True)
    try:
        with zipfile.ZipFile(zf) as z:          # extrai a parte: se o zip estiver ruim, o perfil atual nao e tocado
            z.extractall(novo)
    except Exception as e:
        shutil.rmtree(novo, ignore_errors=True); sys.exit(f"copia de seguranca ilegivel, nada foi alterado: {e}")
    if os.path.isdir(dst):
        shutil.rmtree(antes, ignore_errors=True)
        try:
            os.rename(dst, antes)
        except OSError as e:
            shutil.rmtree(novo, ignore_errors=True); sys.exit(f"o perfil esta em uso (feche o programa), nada foi alterado: {e}")
    os.rename(novo, dst)
    print(f"restaurado {zf} -> {dst}")
elif acao == "ultimo":
    zs = sorted(glob.glob(os.path.join(sys.argv[2], sys.argv[3] + "*.zip")))
    print(zs[-1] if zs else "")
