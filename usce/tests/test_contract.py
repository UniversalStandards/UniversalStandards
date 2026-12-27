import copy, json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from validate import manifest_errors,registry_errors,decision,strict_json
MANIFEST=dict(capability_id='usce.inventory.read',version='0.1.0',owner='Universal Standards',input_schema={'type':'object'},output_schema={'type':'object'},supported_protocols=['local'],required_permissions=['inventory:read'],risk_class='R0',side_effects=[],idempotency='read-only',max_cost_cents=0,timeout_seconds=15,max_retries=1,data_classification='internal',verification_requirements=['schema-validation'],dependencies=[],compatible_versions=[],lifecycle_status='experimental')
CONTEXT=dict(authenticated=True,permissions=['inventory:read'],allowed_capabilities=['usce.inventory.read'],clearance='internal',authorized_budget_cents=0)
class Contract(unittest.TestCase):
 def test_registry(self): self.assertEqual(registry_errors(json.loads((ROOT/'registry/requirements.json').read_text())),[])
 def test_registry_duplicate(self):
  x=json.loads((ROOT/'registry/requirements.json').read_text()); x['requirements'][-1]=x['requirements'][0]; self.assertTrue(registry_errors(x))
 def test_manifest(self): self.assertEqual(manifest_errors(MANIFEST),[])
 def test_bad_types(self):
  for k,v in [('max_cost_cents',True),('risk_class',[]),('dependencies',[{}]),('owner',' '),('required_permissions','all')]:
   with self.subTest(k=k): self.assertTrue(manifest_errors(dict(MANIFEST,**{k:v})))
 def test_rw_contradiction(self): self.assertTrue(manifest_errors(dict(MANIFEST,side_effects=['write'])))
 def test_retry(self): self.assertTrue(manifest_errors(dict(MANIFEST,risk_class='R2',idempotency='non-idempotent',side_effects=['write'])))
 def test_self_dependency(self): self.assertTrue(manifest_errors(dict(MANIFEST,dependencies=[MANIFEST['capability_id']])))
 def test_allow(self): self.assertEqual(decision(MANIFEST,CONTEXT),'allow')
 def test_identity(self): self.assertEqual(decision(MANIFEST,{}),'deny:identity')
 def test_scope(self): self.assertEqual(decision(MANIFEST,dict(CONTEXT,permissions=[])),'deny:scope')
 def test_allowlist(self): self.assertEqual(decision(MANIFEST,dict(CONTEXT,allowed_capabilities=[])),'deny:scope')
 def test_budget(self): self.assertEqual(decision(dict(MANIFEST,max_cost_cents=1),CONTEXT),'deny:budget')
 def test_classification(self): self.assertEqual(decision(dict(MANIFEST,data_classification='restricted'),CONTEXT),'deny:classification')
 def test_untrusted_mutation(self):
  m=dict(MANIFEST,risk_class='R3',idempotency='idempotency-key',side_effects=['write'])
  self.assertEqual(decision(m,CONTEXT),'deny:untrusted-intent')
  self.assertEqual(decision(m,dict(CONTEXT,trusted_intent=True)),'escalate:enforcement-required')
 def test_effect_declaration(self): self.assertTrue(manifest_errors(dict(MANIFEST,risk_class='R1',idempotency='non-idempotent',max_retries=0)))
 def test_schema(self): self.assertTrue(manifest_errors(dict(MANIFEST,input_schema={'type':'inexistent'})))
 def test_nan(self): self.assertTrue(manifest_errors(dict(MANIFEST,input_schema={'const':float('nan')})))
 def test_whitespace(self): self.assertTrue(manifest_errors(dict(MANIFEST,required_permissions=['inventory:read','inventory:read '])))
 def test_duplicate_json(self):
  with self.assertRaises(ValueError): strict_json('{"a":1,"a":2}')
 def test_nonfinite_json(self):
  with self.assertRaises(ValueError): strict_json('{"a":NaN}')
 def test_approval_never_grants_mutation(self):
  m=dict(MANIFEST,risk_class='R3',idempotency='reconcile',side_effects=['write'])
  self.assertEqual(decision(m,dict(CONTEXT,trusted_intent=True,action_bound_approval=True)),'escalate:enforcement-required')
 def test_retired(self): self.assertEqual(decision(dict(MANIFEST,lifecycle_status='retired'),CONTEXT),'deny:lifecycle')
if __name__=='__main__': unittest.main()
