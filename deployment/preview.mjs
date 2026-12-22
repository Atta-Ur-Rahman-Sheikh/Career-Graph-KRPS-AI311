import {createServer} from 'node:http';
import worker from './dist/worker.mjs';
const origin='http://127.0.0.1:5066';
createServer(async (req,res)=>{
  try {
    let body='';
    for await(const chunk of req)body+=chunk;
    const out=await worker.fetch(new Request(origin+req.url,{method:req.method,headers:req.headers,body:body||undefined}));
    res.writeHead(out.status,Object.fromEntries(out.headers));
    res.end(Buffer.from(await out.arrayBuffer()));
  }catch(e){res.writeHead(500);res.end(String(e))}
}).listen(5066,'127.0.0.1',()=>console.log(origin));