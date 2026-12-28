// Ensaio pela tela em instância descartável vazia: do convite à entrega, acesso por perfil, duas fábricas e acessibilidade de todas as telas.
// Uso: . ./engine.sh; node tests/tela141.mjs <instância> [acesso|fabricas|telas]. Com a parte, repete só ela na instância já ensaiada.
import assert from 'node:assert/strict'
import {instancia,navegador} from './apoio141.mjs'
import * as R from './roteiros141.mjs'
const I=instancia(process.argv[2]),B=await navegador(I,'tela141-'+I.env),S={},parte=process.argv[3],t=Date.now()
try{if(parte){await R.volta(I,B,S);await R[parte](I,B,S)}else for(const f of ['entrega','acesso','fabricas','telas'])await R[f](I,B,S);assert.deepEqual(B.errors,[]);console.log(`tela141 OK · ${I.env} · ${Math.round((Date.now()-t)/1000)} s`)}
catch(e){await B.falha();throw e}finally{await B.fecha()}
