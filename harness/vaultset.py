import hashlib, pathlib
C=[]
def case(name, got, want):
    ok=got==want; C.append(ok); print(f"case={name} result={got} expected={want} status={'PASS' if ok else 'FAIL'}")
def preflight(zero,data_len,assetmax_neg,has_field):
    if zero: return "temMALFORMED"
    if data_len is not None and (data_len==0 or data_len>1024): return "temMALFORMED"
    if assetmax_neg: return "temMALFORMED"
    if not has_field: return "temMALFORMED"
    return "tesSUCCESS"
case("zero-vault-id",preflight(True,None,False,True),"temMALFORMED")
case("data-empty",preflight(False,0,False,True),"temMALFORMED")
case("data-ok",preflight(False,10,False,True),"tesSUCCESS")
case("assets-max-negative",preflight(False,None,True,True),"temMALFORMED")
case("nothing-updated",preflight(False,None,False,False),"temMALFORMED")
case("update-ok",preflight(False,None,False,True),"tesSUCCESS")
def preclaim(exists,owner,issuance,domain,private,domain_exists,require_auth):
    if not exists: return "tecNO_ENTRY"
    if not owner: return "tecNO_PERMISSION"
    if not issuance: return "tefINTERNAL"
    if domain:
        if not private: return "tecNO_PERMISSION"
        if domain_exists is False: return "tecOBJECT_NOT_FOUND"
        if not require_auth: return "tefINTERNAL"
    return "tesSUCCESS"
case("vault-missing",preclaim(False,True,True,False,False,None,True),"tecNO_ENTRY")
case("not-owner",preclaim(True,False,True,False,False,None,True),"tecNO_PERMISSION")
case("issuance-missing",preclaim(True,True,False,False,False,None,True),"tefINTERNAL")
case("domain-on-public",preclaim(True,True,True,True,False,True,True),"tecNO_PERMISSION")
case("domain-missing",preclaim(True,True,True,True,True,False,True),"tecOBJECT_NOT_FOUND")
case("domain-clear-zero-ok",preclaim(True,True,True,True,True,None,True),"tesSUCCESS")
case("issuance-not-private",preclaim(True,True,True,True,True,True,False),"tefINTERNAL")
case("preclaim-ok",preclaim(True,True,True,False,False,None,True),"tesSUCCESS")
def apply_limit(new_max,total):
    if new_max!=0 and new_max<total: return "tecLIMIT_EXCEEDED"
    return "tesSUCCESS"
case("limit-below-total",apply_limit(50,100),"tecLIMIT_EXCEEDED")
case("limit-equal-total",apply_limit(100,100),"tesSUCCESS")
case("limit-zero-unlimited",apply_limit(0,100),"tesSUCCESS")
case("limit-above-total",apply_limit(200,100),"tesSUCCESS")
case("account-deletion-vault-gone",preclaim(False,False,False,False,False,None,False),"tecNO_ENTRY")
def sets_affordable(balance,fee,n):
    return min(n,balance//fee) if fee else n
case("resource-exhaustion-1000-sets",sets_affordable(100000,10,1000),1000)
case("resource-exhaustion-fee-bound",sets_affordable(500,10,1000),50)
root=pathlib.Path(__file__).resolve().parents[1]
rec={}
for line in (root/"evidence/SHA256SUMS").read_text().splitlines():
    h,_,p=line.partition("  "); rec[p.strip()]=h
for name in ["report.md","README.md"]:
    h=hashlib.sha256((root/name).read_bytes()).hexdigest()
    case(f"manifest-{name}",h,rec.get(name,""))
tampered=hashlib.sha256((root/"report.md").read_bytes()+b"tamper").hexdigest()
case("manifest-tamper-detected",tampered!=rec.get("report.md"),True)
print(f"manifest-tamper recorded={rec.get('report.md')} actual={tampered}")
print(f"cases={len(C)} passed={sum(C)}")
print("harness=PASS" if all(C) else "harness=FAIL")
