// Testes de componente e pacote de JavaScript de um projeto React Native. Roda no Node 22, sem rede e sem criar outros programas.
// A configuração é sempre a do executor: babel, jest e metro do projeto não mudam o resultado.
// Uso: movel136.cjs testes | pacote android | pacote ios   (na pasta do projeto). A imagem roda os pacotes uma vez com AQUECER=1.
const fs=require('fs'),path=require('path')
const NM='/opt/movel/node_modules',raiz=process.cwd(),[,,op,plataforma='']=process.argv
// Não há atalhos nas pastas usadas. Resolver sem subir até a raiz do disco dispensa liberar a leitura de /tmp inteiro.
const real=p=>{p=path.resolve(String(p));fs.lstatSync(p);return p},depois=(p,o,fim)=>{fim=fim||o;let r;try{r=real(p)}catch(e){return process.nextTick(fim,e)}process.nextTick(fim,null,r)}
fs.realpathSync=Object.assign(real,{native:real});fs.realpath=Object.assign(depois,{native:depois});fs.promises.realpath=async p=>real(p)
const acha=m=>require.resolve(m,{paths:[NM]}),pede=m=>require(acha(m))
const BABEL={babelrc:false,configFile:false,presets:[[acha('@react-native/babel-preset'),{}]]}
async function testes(){
  const preset=pede('@react-native/jest-preset')
  const config={...preset,rootDir:raiz,roots:[raiz+'/src'],testMatch:['**/*.test.[jt]s?(x)'],cacheDirectory:raiz+'/.cache',
    moduleDirectories:['node_modules',NM],modulePaths:[NM],
    transform:{'^.+\\.(js|ts|tsx|jsx)$':[acha('babel-jest'),BABEL],...Object.fromEntries(Object.entries(preset.transform||{}).filter(([k])=>!/js/.test(k)))}}
  const {runCLI}=pede('@jest/core')
  const {results}=await runCLI({config:JSON.stringify(config),runInBand:true,watchman:false,ci:true,silent:true,reporters:[],coverage:false,testTimeout:30000,_:[],$0:''},[raiz])
  const casos=[]
  for(const f of results.testResults){
    if(f.testExecError||!f.testResults.length)casos.push({name:path.relative(raiz,f.testFilePath),status:'falhou',detail:String(f.testExecError?.message||f.failureMessage||'Nenhum teste neste arquivo')})
    for(const t of f.testResults)casos.push({name:t.fullName,status:{passed:'passou',failed:'falhou'}[t.status]||'pulado',detail:t.failureMessages.join('\n')})
  }
  return {casos}
}
// Os arquivos do React Native já vêm convertidos na imagem. Em uso, esse guardado é só de leitura: nenhum projeto escreve nele.
function guardado(){
  const {FileStore}=pede('metro-cache'),s=new FileStore({root:'/opt/movel/guardado'})
  return {name:'guardado',get:k=>s.get(k),set:async(k,v)=>{if(process.env.AQUECER)await s.set(k,v)},clear(){}}
}
async function pacote(){
  const Metro=pede('metro'),{getDefaultConfig,mergeConfig}=pede('@react-native/metro-config')
  const config=mergeConfig(getDefaultConfig(raiz),{projectRoot:raiz,watchFolders:[raiz,NM],maxWorkers:1,cacheStores:[guardado()],fileMapCacheDirectory:raiz+'/.cache',reporter:{update(){}},
    transformer:{enableBabelRCLookup:false},resolver:{nodeModulesPaths:[NM],useWatchman:false}})
  fs.mkdirSync(raiz+'/saida',{recursive:true});fs.writeFileSync(raiz+'/babel.config.js',`module.exports={presets:['${NM}/@react-native/babel-preset']}`)
  await Metro.runBuild(config,{entry:'index.js',platform:plataforma,dev:false,minify:true,out:raiz+'/saida/'+plataforma})
  return {bytes:fs.statSync(raiz+'/saida/'+plataforma+'.js').size}
}
(op==='testes'?testes():pacote()).then(r=>{fs.writeFileSync(raiz+'/resultado-'+op+plataforma+'.json',JSON.stringify(r));process.exit(0)},e=>{console.error(String(e&&e.stack||e).slice(0,3000));process.exit(1)})
