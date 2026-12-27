// Comparação de dois textos, linha a linha e lado a lado.
import React,{useMemo} from 'react'
export function comparar(a,b){
 const A=a.split('\n'),B=b.split('\n');let i=0,f=0
 while(i<A.length&&i<B.length&&A[i]===B[i])i++
 while(f<A.length-i&&f<B.length-i&&A[A.length-1-f]===B[B.length-1-f])f++
 const X=A.slice(i,A.length-f),Y=B.slice(i,B.length-f),de=A.slice(0,i).map(t=>[0,t]),para=B.slice(0,i).map(t=>[0,t])
 // Trecho muito grande: mostra o meio inteiro como trocado em vez de travar a tela.
 if(X.length*Y.length>4e6){X.forEach(t=>de.push([1,t]));Y.forEach(t=>para.push([1,t]))}
 else{
  const L=Array.from({length:X.length+1},()=>new Uint16Array(Y.length+1))
  for(let x=X.length-1;x>=0;x--)for(let y=Y.length-1;y>=0;y--)L[x][y]=X[x]===Y[y]?L[x+1][y+1]+1:Math.max(L[x+1][y],L[x][y+1])
  let x=0,y=0;while(x<X.length||y<Y.length){if(x<X.length&&y<Y.length&&X[x]===Y[y]){de.push([0,X[x++]]);para.push([0,Y[y++]])}else if(y>=Y.length||x<X.length&&L[x+1][y]>=L[x][y+1])de.push([1,X[x++]]);else para.push([1,Y[y++]])}
 }
 for(let k=f;k>0;k--){de.push([0,A[A.length-k]]);para.push([0,B[B.length-k]])}
 return {de,para}
}
export default function Diferenca({de,para,nomes}){
 const r=useMemo(()=>comparar(de,para),[de,para]),lado=(l,E,nome,o)=><section aria-label={nome}><h4>{nome}</h4><pre tabIndex={0}>{l.map(([m,t],i)=>m?<E key={i}><span className="so-leitor">{o}</span>{t||' '}</E>:t+'\n')}</pre></section>
 return <div className="diferenca">{lado(r.de,'del',nomes[0],'Só aqui: ')}{lado(r.para,'ins',nomes[1],'Só aqui: ')}</div>
}
