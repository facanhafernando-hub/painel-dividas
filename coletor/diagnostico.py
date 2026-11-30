"""Diagnóstico: o que o informe mensal de CRA da CVM traz sobre os CRA da Gonçalves & Tortola (GTF), CNPJ
85.070.068/0001-08: classe, taxa, saldo, amortizações, garantias, devedores, eventos. Só as últimas competências."""
import csv, io, json, urllib.request, zipfile
csv.field_size_limit(10**9)
CODS = ["CRA02200001", "CRA0250053D", "CRA0250053F", "CRA0250053G", "CRA0250053H"]
UA = {"User-Agent": "Mozilla/5.0"}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=240).read()
z = zipfile.ZipFile(io.BytesIO(get("https://dados.cvm.gov.br/dados/SECURIT/DOC/INF_MENSAL_CRA/DADOS/inf_mensal_cra_2026.zip")))
print("arquivos:", z.namelist())
tabs = {n: list(csv.DictReader(io.StringIO(z.read(n).decode("latin-1")), delimiter=";")) for n in z.namelist()}
cert = {}
for n, rows in tabs.items():
    if "_classe_" in n:
        for r in rows:
            if (r.get("Codigo_CETIP") or "").strip().upper() in CODS:
                cert[r["Codigo_Identificacao_Certificado"]] = r["Codigo_CETIP"].strip().upper()
print("certificados:", cert)
# também as linhas que citam o CNPJ do devedor (outras emissões da GTF que não negociam)
for n, rows in tabs.items():
    for r in rows:
        if "85070068000108" in "".join(ch for ch in " ".join(v for v in r.values() if isinstance(v, str)) if ch.isdigit()):
            cert.setdefault(r.get("Codigo_Identificacao_Certificado"), "?")
print("certificados (com CNPJ):", cert)
for n, rows in tabs.items():
    sel = [r for r in rows if r.get("Codigo_Identificacao_Certificado") in cert]
    if not sel:
        continue
    datas = sorted({r.get("Data_Referencia") or r.get("Data_Competencia") or "" for r in sel})
    ult = set(datas[-2:])
    print(f"\n===== {n}: {len(sel)} linhas; competências {datas[0]}..{datas[-1]}")
    for r in sel:
        if (r.get("Data_Referencia") or r.get("Data_Competencia") or "") in ult or "_classe_" not in n and len(sel) < 60:
            r2 = {k: v for k, v in r.items() if k and v not in ("", None)}
            r2["_cod"] = cert.get(r.get("Codigo_Identificacao_Certificado"))
            print(json.dumps(r2, ensure_ascii=False)[:1500])
