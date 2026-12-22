"""Build the public Worker from the exact graph and app used locally."""
from pathlib import Path
import json, subprocess, sys
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from server import make_server

deployment = root / "deployment"
build = deployment / "dist"
build.mkdir(exist_ok=True)



def graph(store):
    result=store.query("SELECT ?s ?p ?o WHERE { ?s ?p ?o }")
    terms, index, triples=[], {}, []
    def number(term):
        if term not in index:
            index[term]=len(terms)
            obj=dict(value=term.value,type={'NamedNode':'uri','Literal':'literal','BlankNode':'bnode'}[type(term).__name__])
            if getattr(term,'language',None):obj['xml:lang']=term.language
            elif hasattr(term,'datatype') and not term.datatype.value.endswith('#string'):obj['datatype']=term.datatype.value
            terms.append(obj)
        return index[term]
    for row in result:triples.append([number(t) for t in row])
    return [terms,triples]
def asset(path):
    return (root/path).read_text(encoding="utf-8")
with make_server(0) as server:
    html=asset("app/index.html")
    app=asset('app/app.js')
    server.data['browserFederation']=True
    bundle=dict(catalog=server.data,kg=graph(server.store),ref=graph(server.reference),
                assets={'/':[html,'text/html'],'/fonts.css':[asset('app/fonts.css'),'text/css'],
                        '/mark.svg':[asset('app/mark.svg'),'image/svg+xml'],'/style.css':[asset("app/style.css"),'text/css'],'/app.js':[app,'text/javascript'],'/graph.ttl':[server.turtle.decode('utf-8'),'text/turtle']})
    assert len(bundle['kg'][1])==12256
    (build/'graph.json').write_text(json.dumps(bundle,ensure_ascii=False,separators=(',',':')),encoding='utf8')
subprocess.run(
    ["node", "-e", "require('esbuild').buildSync({entryPoints:['service.js'], bundle:true, "
     "minify:true, format:'esm', platform:'browser', outfile:'dist/worker.mjs'})"],
    cwd=deployment,
    check=True,
)
