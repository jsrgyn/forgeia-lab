// Etapa 69: tema do portal aplicado por Produto e gravado no servidor. A folha vem validada (só cores e fontes do catálogo).
export function setPortalTheme(css,name){
  let el=document.getElementById('tema-portal')
  if(!css){el?.remove();delete document.documentElement.dataset.tema;return}
  if(!el){el=document.createElement('style');el.id='tema-portal';document.head.append(el)}
  el.textContent=css
  document.documentElement.dataset.tema=name||''
}
export function loadPortalTheme(post,session){
  if(!session){setPortalTheme(null);return Promise.resolve()}
  return post('admin/'+session.project,{area:'Kit de Design',op:'theme',args:{},expected:0},session.csrf)
    .then(r=>setPortalTheme(r.css,r.name)).catch(()=>setPortalTheme(null))
}
