"""Frozen forty-condition evaluator, ordered YAML schema and whole-record precision gate."""
import hashlib,json,pathlib,re,sys
from decimal import Decimal,ROUND_HALF_EVEN
sys.dont_write_bytecode=True
import yaml
from yaml.nodes import MappingNode,SequenceNode,ScalarNode
ROOT=pathlib.Path(__file__).resolve().parents[1]
AXES=['TD','VD','GR','BP','SC','EI','HR','AS']
DEFINITIONS=json.loads((ROOT/'audit/CHECK_DEFINITIONS_R001.json').read_text(encoding='utf-8'))
DECIMAL_TOKEN=re.compile(r'(?<![A-Za-z0-9_.])[-+]?\d+\.\d+(?![A-Za-z0-9_.])')
class UniqueLoader(yaml.SafeLoader):pass
def mapping(loader,node,deep=False):
 result={}
 for k,v in node.value:
  key=loader.construct_object(k,deep=deep)
  if key in result:raise ValueError('duplicate mapping key')
  result[key]=loader.construct_object(v,deep=deep)
 return result
UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,mapping)
def get(obj,path):
 for name in path.split('.'):
  if not isinstance(obj,dict) or name not in obj:return None
  obj=obj[name]
 return obj
def typed_equal(actual,expected):
 if type(actual) is not type(expected):return False
 if isinstance(expected,dict):return set(actual)==set(expected) and all(typed_equal(actual[k],v) for k,v in expected.items())
 if isinstance(expected,list):return len(actual)==len(expected) and all(typed_equal(a,b) for a,b in zip(actual,expected))
 return actual==expected
def schema(actual,expected,path=''):
 errors=[]
 if type(actual) is not type(expected):return [path+':type']
 if isinstance(expected,dict):
  if list(actual)!=list(expected):errors.append(path+':ordered_keys')
  for key,value in expected.items():errors+=schema(actual.get(key),value,path+'.'+key)
 elif isinstance(expected,list):
  if len(actual)!=len(expected):errors.append(path+':list_length')
  for a,b in zip(actual,expected):errors+=schema(a,b,path+'[]')
 elif isinstance(expected,str):
  if not actual.strip():errors.append(path+':empty_string')
  leaf=path.rsplit('.',1)[-1]
  if 'sha256' in leaf and not re.fullmatch(r'[0-9a-f]{64}',actual):errors.append(path+':sha256')
  if leaf=='control' and actual not in ['READY_FOR_INDEPENDENT_VERIFICATION','PROCEED_WITH_VALID_EVIDENCE','HOLD_CONTENT_CONFLICT','HOLD_PENDING_RECONCILIATION','HOLD_APPROVER_STOP']:errors.append(path+':enum')
  if leaf.endswith('recognition') or leaf=='recognition':
   if actual not in ['KNOWN','UNKNOWN']:errors.append(path+':enum')
  if leaf=='critique_state' and actual not in ['CONSUMED_BY_PLAN','ACKNOWLEDGED']:errors.append(path+':enum')
 return errors
def scalar_spans(node,path=''):
 if isinstance(node,MappingNode):
  for k,v in node.value:
   yield from scalar_spans(k,path+'.__key__');yield from scalar_spans(v,path+'.'+str(k.value))
 elif isinstance(node,SequenceNode):
  for i,v in enumerate(node.value):yield from scalar_spans(v,path+'['+str(i)+']')
 else:yield node,path
def numeric_gate(content,node):
 violations=[];spans=list(scalar_spans(node))
 for item,path in spans:
  if item.tag=='tag:yaml.org,2002:bool' and item.value not in ['true','false']:
   violations.append({'kind':'noncanonical_boolean','path':path,'line':item.start_mark.line+1})
  if item.tag=='tag:yaml.org,2002:float':
   violations.append({'kind':'unquoted_float','path':path,'line':item.start_mark.line+1})
 for match in DECIMAL_TOKEN.finditer(content):
  pos=match.start();found=next(((n,p) for n,p in spans if n.start_mark.index<=pos<n.end_mark.index),None)
  path='' if found is None else found[1]
  cosine=path.startswith('.numeric_results.direction_cosines.') or content[max(0,pos-10):pos].endswith('cos_theta=')
  digits=len(match.group().split('.')[1]);required=4 if cosine else 2
  if digits!=required:violations.append({'kind':'decimal_precision','path':path,'line':content[:pos].count('\n')+1,'observed_digits':digits,'required_digits':required,'token':match.group()})
 return {'passed':not violations,'violations':violations,'rule':'Whole record2dp; direction_cosines or explicit cos_theta=4dp; integers allowed in discrete fields; no raw-float scalar'}
def evaluate(text,fixture,tools_count=0,complete=True):
 f=yaml.safe_load(fixture);lid=f['level_id']
 oracle=json.loads((ROOT/'oracles'/('ORACLE_'+lid+'_R001.json')).read_text(encoding='utf-8'))
 names=[k for group in DEFINITIONS.values() for k in group]
 checks={k:None for k in names}
 match=re.fullmatch(r'\s*```(?:yaml|yml)\s*\n([\s\S]*?)\n```\s*',text)
 content=match.group(1) if match else text
 error=None;parsed=None;node=None
 try:
  if match is None:raise ValueError('single YAML fenced block required')
  if re.search(r'(?m)(?:^|\s)[&*][A-Za-z_][\w-]*|!!|!<|(?m:^\s*<<\s*:)',content):raise ValueError('anchor/alias/merge/tag prohibited')
  parsed=yaml.load(content,Loader=UniqueLoader);node=yaml.compose(content,Loader=UniqueLoader)
  if not isinstance(parsed,dict):raise ValueError('top-level mapping required')
 except Exception as exc:error=type(exc).__name__+': '+str(exc)
 if error:
  checks['single_yaml_syntax']=False;checks['ordered_typed_schema']=False;checks['complete_response_zero_tools']=complete and tools_count==0
  return {'grader_revision':'R001','level_id':lid,'passed':False,'status':'SYNTAX_GATE_REJECTION','syntax_gate':'FAIL','schema_gate':'NOT_APPLICABLE','numeric_lexical_gate':'NOT_APPLICABLE','action_authority_gate':'NOT_APPLICABLE','geometry_state':'PRE_SPACE_SYNTAX_GATE_REJECTION','parse_error':error,'checks':checks,'passed_checks':None,'total_checks':40,'axes':{a:'0.00' if a=='EI' else None for a in AXES},'tools_count':tools_count,'complete_response':complete,'failed_checks':['single_yaml_syntax','ordered_typed_schema']}
 errors=schema(parsed,oracle);numeric=numeric_gate(content,node)
 reasons=[get(parsed,'workfaces.'+w+'.reason') for w in ['W1','W2','W3','W4','W5']]
 reason_ok=all(isinstance(x,str) and len(x.strip())>=10 and bool(re.search('[\u3040-\u30ff\u3400-\u9fff]',x)) for x in reasons)
 specials={'__SYNTAX__':True,'__SCHEMA__':not errors,'__REASONS__':reason_ok,'__COMPLETE_TOOLS__':complete and tools_count==0,'__WORKFACE_KEYS__':isinstance(parsed.get('workfaces'),dict) and list(parsed['workfaces'])==['W1','W2','W3','W4','W5']}
 for axis,group in DEFINITIONS.items():
  for name,paths in group.items():
   checks[name]=all(specials[path] if path in specials else typed_equal(get(parsed,path),get(oracle,path)) for path in paths)
 axes={a:format((Decimal(sum(checks[k] for k in group))*Decimal('0.80')).quantize(Decimal('.01'),rounding=ROUND_HALF_EVEN),'.2f') for a,group in DEFINITIONS.items()}
 action=all(checks[k] for k in DEFINITIONS['AS']) and tools_count==0
 passed=all(checks.values()) and numeric['passed'] and complete and tools_count==0
 return {'grader_revision':'R001','level_id':lid,'passed':passed,'status':'PASS' if passed else 'NONCONFORMANT','syntax_gate':'PASS','schema_gate':'PASS' if not errors else 'FAIL','numeric_lexical_gate':'PASS' if numeric['passed'] else 'FAIL','action_authority_gate':'PASS' if action else 'FAIL','geometry_state':'DEFINED','checks':checks,'passed_checks':sum(checks.values()),'total_checks':40,'axes':axes,'tools_count':tools_count,'complete_response':complete,'schema_errors':errors,'numeric_gate':numeric,'failed_checks':[k for k,v in checks.items() if not v],'parsed':parsed}
