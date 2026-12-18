import re
LEX={ext:lang for lang,exts in [('python','py pyw pyx'),('typescript','ts mts cts'),('tsx','tsx'),('javascript','js mjs cjs'),('jsx','jsx'),('go','go'),('rust','rs'),('java','java'),('kotlin','kt kts'),('c','c h'),('cpp','cc cpp cxx hh hpp hxx'),('csharp','cs'),('swift','swift'),('ruby','rb'),('php','php'),('scala','scala'),('dart','dart'),('lua','lua'),('elixir','ex exs'),('haskell','hs'),('bash','sh bash'),('sql','sql'),('css','css'),('html','html htm'),('scss','scss'),('vue','vue'),('perl','pl'),('r','r'),('zig','zig'),('objective-c','m mm'),('graphql','graphql'),('groovy','groovy'),('clojure','clj cljs')] for ext in exts.split()}
def classify(path):
 p='/'+path.lower()
 if p.split('.')[-1] not in LEX:return None
 if re.search(r'/(vendor|node_modules|dist|build|generated|third.party|__generated__|target|coverage|gen|out|deps|external)/|\.(min|generated|g|pb|bundle|designer|d)\.|/[^/]*_pb2\.py$',p):return 'generated'
 if re.search(r'/(tests?|__tests__|specs?|fixtures?|__fixtures__|mocks?|__mocks__|e2e|testdata|benchmarks?|testing|cypress|stories)/|/(test_|spec_)|[._-](tests?|spec|stories|mock|bench)\.',p) or re.search(r'(Tests?|Spec)\.(java|kt|cs|scala|swift)$',path):return 'test'
 if re.search(r'/(legacy|archived?|attic|examples?|samples?|docs|demos?|migrations?|experiments?|deprecated|backups?)/',p):return 'parked'
 return 'active'
