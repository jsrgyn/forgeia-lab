import type {Muda} from '../tipos'

export function Lista({mudas}: {mudas: Muda[]}) {
  return (
    <section aria-labelledby="titulo-lista">
      <h2 id="titulo-lista">Mudas cadastradas</h2>
      <a className="botao" href="#/nova">
        Cadastrar muda
      </a>
      {mudas.length === 0 ? (
        <p className="vazio">Ainda não há mudas. Cadastre a primeira.</p>
      ) : (
        <ul className="lista">
          {mudas.map((m) => (
            <li key={m.id}>
              <a href={`#/muda/${m.id}`}>{m.nome}</a>
              <span>
                {m.quantidade} · {m.situacao}
              </span>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
