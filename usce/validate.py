"""Offline registry validation; manifest meta-validation requires jsonschema."""
from __future__ import annotations
import argparse
import json
import re

try:
    from jsonschema import Draft202012Validator
except ImportError:
    Draft202012Validator = None
from pathlib import Path

ID = re.compile(r'^[a-z][a-z0-9]*(?:[.-][a-z0-9]+)+$')
VERSION = re.compile(r'^(0|[1-9][0-9]*)[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)$')
FIELDS = set("capability_id version owner input_schema output_schema supported_protocols required_permissions risk_class side_effects idempotency max_cost_cents timeout_seconds max_retries data_classification verification_requirements dependencies compatible_versions lifecycle_status".split())
RISK = {"R0","R1","R2","R3","R4"}
CLASS = {"public":0,"internal":1,"confidential":2,"restricted":3}

def string(x):
    return isinstance(x,str) and bool(x.strip()) and x == x.strip()

def strings(x):
    return isinstance(x,list) and all(string(i) for i in x) and len(x)==len(set(x))

def integer(x,lo,hi=None):
    return type(x) is int and x>=lo and (hi is None or x<=hi)

def manifest_errors(m):
    if not isinstance(m,dict): return ["manifest must be an object"]
    if set(m)!=FIELDS: return ["missing/unexpected keys: "+str(sorted(FIELDS-set(m)))+" / "+str(sorted(set(m)-FIELDS))]
    errors=[]
    try:
        json.dumps(m,allow_nan=False)
    except (TypeError,ValueError):
        return ["manifest must contain finite JSON values"]
    def require(ok,msg):
        if not ok: errors.append(msg)
    def matches(value,pattern):
        return string(value) and pattern.fullmatch(value) is not None
    require(matches(m['capability_id'],ID),'invalid capability_id')
    require(matches(m['version'],VERSION),'invalid version')
    require(string(m['owner']),'owner required')
    for k in ('input_schema','output_schema'):
        require(isinstance(m[k],dict),k+' must be an object')
        if isinstance(m[k],dict):
            if Draft202012Validator is None: errors.append("jsonschema required to verify "+k)
            else:
                try: Draft202012Validator.check_schema(m[k])
                except Exception: errors.append("invalid Draft 2020-12 "+k)
    for k in ('supported_protocols','required_permissions','side_effects','verification_requirements','dependencies','compatible_versions'):
        require(strings(m[k]),k+' must be a unique string array')
    require(strings(m['supported_protocols']) and bool(m['supported_protocols']) and set(m['supported_protocols']) <= {'mcp','a2a','http','cli','sdk','event','local'},'unsupported or empty protocols')
    require(strings(m['verification_requirements']) and bool(m['verification_requirements']),'verification requirements mandatory')
    require(string(m['risk_class']) and m['risk_class'] in RISK,'invalid risk')
    require(m['idempotency'] in ('read-only','idempotency-key','reconcile','non-idempotent'),'invalid idempotency')
    for k,lo,hi in [('max_cost_cents',0,None),('timeout_seconds',1,None),('max_retries',0,5)]:
        require(integer(m[k],lo,hi),'invalid '+k)
    require(string(m['data_classification']) and m['data_classification'] in CLASS,'invalid classification')
    require(m['lifecycle_status'] in ('experimental','active','deprecated','retired'),'invalid lifecycle')
    require(strings(m['dependencies']) and all(matches(x,ID) and x!=m['capability_id'] for x in m['dependencies']),'invalid/self dependency')
    require(strings(m['compatible_versions']) and all(matches(x,VERSION) for x in m['compatible_versions']),'invalid compatible version')
    if m['idempotency']=='read-only': require(m['side_effects']==[],'read-only capability cannot declare side effects')
    else: require(strings(m['side_effects']) and bool(m['side_effects']),'non-read-only capability must declare side effects')
    if m['risk_class']=='R0': require(m['side_effects']==[] and m['idempotency']=='read-only','R0 must be read-only')
    if m['side_effects']: require(strings(m['required_permissions']) and bool(m['required_permissions']),'mutation requires permissions')
    if m['idempotency']=='non-idempotent': require(m['max_retries']==0,'non-idempotent capability cannot auto-retry')
    return errors

def registry_errors(r):
    if not isinstance(r,dict) or set(r)!={'schema_version','record_type','requirements'} or r.get('schema_version')!='0.1.0' or r.get('record_type')!='authorized_requirement_catalog' or not isinstance(r.get('requirements'),list): return ['invalid registry envelope']
    seen=[]; errors=[]
    for row in r['requirements']:
        if not isinstance(row,dict) or set(row)!={'requirement_id','title','domain','priority'}:
            errors.append('invalid row shape'); continue
        if not all(string(row[k]) for k in row): errors.append('non-string or empty row field'); continue
        seen.append(row['requirement_id'])
        if row['domain'] not in 'ABCDEFGHI' or len(row['domain'])!=1 or row['priority'] not in ('P0','P1'): errors.append('invalid domain or priority: '+row['requirement_id'])
    if len(seen)!=55 or set(seen)!={f'USCE-{i:03}' for i in range(1,56)}: errors.append('exactly one of each USCE-001..055 required')
    return errors

def decision(manifest, trusted):
    """Pure reference decision; trusted context MUST come from an authenticated enforcement boundary."""
    if manifest_errors(manifest): return 'deny:invalid-manifest'
    if not isinstance(trusted,dict) or trusted.get('authenticated') is not True: return 'deny:identity'
    if manifest['lifecycle_status'] not in ('active','experimental'): return 'deny:lifecycle'
    scopes=trusted.get('permissions'); capabilities=trusted.get('allowed_capabilities')
    if not strings(scopes) or not strings(capabilities) or manifest['capability_id'] not in capabilities or not set(manifest['required_permissions'])<=set(scopes): return 'deny:scope'
    clearance=trusted.get('clearance')
    if not string(clearance) or clearance not in CLASS or CLASS[clearance]<CLASS[manifest['data_classification']]: return 'deny:classification'
    if not integer(trusted.get('authorized_budget_cents'),0) or manifest['max_cost_cents']>trusted['authorized_budget_cents']: return 'deny:budget'
    if manifest['side_effects'] and trusted.get('trusted_intent') is not True: return 'deny:untrusted-intent'
    if manifest['side_effects'] or manifest['risk_class'] in ('R3','R4'): return 'escalate:enforcement-required'
    return 'allow'

def strict_json(text):
    def pairs(items):
        obj={}
        for k,v in items:
            if k in obj: raise ValueError("duplicate JSON key: "+k)
            obj[k]=v
        return obj
    def illegal(value): raise ValueError("non-finite JSON value: "+value)
    return json.loads(text,object_pairs_hook=pairs,parse_constant=illegal)

def main():
    p=argparse.ArgumentParser(); p.add_argument('kind',choices=['registry','manifest']); p.add_argument('path',type=Path); a=p.parse_args()
    try:
        v=strict_json(a.path.read_text(encoding='utf-8'))
        errors=(registry_errors if a.kind=='registry' else manifest_errors)(v)
    except (OSError,ValueError,TypeError) as exc: errors=[str(exc)]
    print(json.dumps({'valid':not errors,'errors':errors},indent=2))
    return int(bool(errors))

if __name__=='__main__': raise SystemExit(main())
