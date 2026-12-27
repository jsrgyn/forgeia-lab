// A regra da tela contra a do servidor, com os mesmos fatos; depois tempo mínimo, rajada, repetição, trajetos e queda. Não precisa de navegador.
// Uso: node tests/cena140.mjs <arquivo gravado por cena140.py>
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {Cena,situacao,salas,POR_SALA} from '../apps/web/cena.mjs'
const D=JSON.parse(readFileSync(process.argv[2],'utf8')),mesas=D.mesas.map(m=>({...m,setor:'s',sala:'Sala',escritorio:'E',chefia:false})),nova=(hora=()=>0)=>{const c=new Cena({hora,manual:true});c.monta({regras:D.regras,mesas,cursor:0});return c}
let t=0;const c=nova(()=>t),pares=new Map(D.pares);let conferidos=0
for(const x of D.fatos){t=Date.parse(x.utc);c.recebe([{...x}]);const p=pares.get(x.n);if(!p)continue;for(const m of c.mesas.keys()){const s=situacao(c.mesas.get(m),D.regras,t);assert.deepEqual([s?s.fase:'Ocioso',s?s.n:null],p[m],`fato ${x.n}, agente ${m}`);conferidos++}}
assert.ok(conferidos>=80,conferidos);console.log(`· Situação igual à do servidor em ${conferidos} conferências, com o mesmo fato de origem`)
// Repetir ou voltar no tempo não desenha de novo.
const n=c.passes.length;assert.equal(c.recebe(D.fatos),0);assert.equal(c.passes.length,n);console.log('· Fato já visto não entra de novo')
// Cada fase aparece por um tempo mínimo e na ordem do registro.
const d=nova(()=>1e12),a=mesas[0].id,vistas=[];let relogio=0;d.assina('mesa:'+a,()=>vistas.push([relogio,d.le('mesa:'+a).fase,d.le('mesa:'+a).n]))
const f=(n,fato,fase,mais={})=>({n,agente:a,atividade:'x',fato,fase,marca:'fato',nivel:'Informação',texto:'',utc:null,de:null,para:null,...mais})
d.recebe([f(1,'atribuída','Recebendo'),f(2,'iniciada','Lendo'),f(3,'motor','Pensando'),f(4,'produção','Trabalhando')]);for(relogio=0;relogio<=5000;relogio+=50)d.passo(relogio)
assert.deepEqual(vistas.map(v=>v[1]),['Recebendo','Lendo','Pensando','Trabalhando']);assert.ok(vistas.slice(1).every((v,i)=>v[0]-vistas[i][0]>=900),JSON.stringify(vistas));console.log('· Fase curta fica à vista por 0,9 s; a ordem é a do registro')
// Rajada acelera, sem inventar nem perder o estado final. O mesmo documento não anda duas vezes.
d.recebe(Array.from({length:40},(_,i)=>f(5+i,i%2?'motor':'busca',i%2?'Pensando':'Pesquisando')));const antes=vistas.length;for(let i=0;i<18000;i+=50){relogio+=50;d.passo(relogio)}assert.equal(vistas.at(-1)[2],44);assert.ok(vistas.length-antes>=40)
const b=mesas[1].id,ag=id=>({id,nome:'',quem:'agente'}),g=nova();g.recebe([f(1,'transferida','Passando',{de:ag(a),para:ag(b)}),f(2,'atribuída','Recebendo',{agente:b,de:ag(a),para:ag(b)}),f(3,'entregue','Passando',{agente:b,de:ag(b),para:{id:'P',quem:'pessoa'}}),f(4,'devolvida','Ocioso',{agente:b,de:{id:'P',quem:'pessoa'}}),f(5,'atribuída','Recebendo',{de:{id:'',quem:'fora'}})])
assert.deepEqual(g.passes.map(p=>[p.n,p.de,p.para]),[[1,'mesa:'+a,'mesa:'+b],[3,'mesa:'+b,'bandeja:P'],[4,'bandeja:P','mesa:'+b],[5,'entrada','mesa:'+a]]);console.log('· Trajeto certo para passagem, entrega, devolução e chegada de fora')
const r=nova();r.recebe(Array.from({length:60},(_,i)=>f(i+1,'entregue','Passando',{para:{id:'P',quem:'pessoa'}})));let trajetos=0,fatos=0;while(r.passes.length)for(const p of r.proximos(1)){trajetos++;fatos+=p.fatos.length}assert.equal(fatos,60);assert.ok(trajetos<=14,trajetos);console.log(`· Rajada de 60 entregas iguais em ${trajetos} trajetos, com a conta de todas`)
// Queda: parada não anda; ao voltar, segue de onde estava.
const q=new Cena({hora:()=>1e12});q.monta({regras:D.regras,mesas,cursor:0});q.para();q.recebe([f(1,'atribuída','Recebendo')]);await new Promise(o=>setTimeout(o,250));assert.equal(q.le('mesa:'+a).fase,'Ocioso');q.segue();await new Promise(o=>setTimeout(o,250));assert.equal(q.le('mesa:'+a).fase,'Recebendo');q.para();console.log('· Parada não anda; ao voltar, segue')
const s=salas(Array.from({length:100},(_,i)=>({id:'m'+i,nome:'M'+i,setor:'k'+i%4,sala:'K'+i%4,escritorio:'E',chefia:i<4})),[{id:'v',nome:'Vazia',escritorio:'E'}]);assert.equal(s.length,13);assert.ok(s.every(x=>x.mesas.length<=POR_SALA)&&s[0].mesas[0].chefia&&!s.at(-1).mesas.length);console.log('· Salas por setor, chefia primeiro, sala vazia no fim')
