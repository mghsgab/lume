import { useState } from "react";
import Modal from "../components/Modal.jsx";
import { CATEGORIAS_FRENTE, CORES } from "../labels.js";

const VAZIA = { nome: "", categoria: "graduacao", cor: "lilac", ical_url: "" };

function FrenteForm({ inicial, onSalvar, onCancelar }) {
  const [form, setForm] = useState(inicial ? { ...inicial, ical_url: "" } : VAZIA);

  function mudar(campo, valor) {
    setForm({ ...form, [campo]: valor });
  }

  function enviar(evento) {
    evento.preventDefault();
    const dados = { nome: form.nome.trim() || null, categoria: form.categoria, cor: form.cor };
    if (form.ical_url.trim()) dados.ical_url = form.ical_url.trim();
    onSalvar(dados);
  }

  return (
    <form className="form" onSubmit={enviar}>
      <label className="campo largo">
        <span>Nome {!inicial && <small className="vazio">(opcional se colar o link da agenda)</small>}</span>
        <input placeholder="Ex.: Cálculo 1, CITi, Pesquisa em IA" value={form.nome}
          onChange={(e) => mudar("nome", e.target.value)} required={!inicial && !form.ical_url.trim()} minLength={2} />
      </label>
      <label className="campo">
        <span>Tipo</span>
        <select value={form.categoria} onChange={(e) => mudar("categoria", e.target.value)}>
          {Object.entries(CATEGORIAS_FRENTE).map(([valor, nome]) => (
            <option key={valor} value={valor}>{nome}</option>
          ))}
        </select>
      </label>
      <fieldset className="campo largo">
        <span>Cor</span>
        <div className="cores">
          {CORES.map((cor) => (
            <label key={cor} className={`cor tom-${cor} ${form.cor === cor ? "escolhida" : ""}`}>
              <input type="radio" name="cor" value={cor} checked={form.cor === cor} onChange={() => mudar("cor", cor)} />
              <span className="sr">{cor}</span>
            </label>
          ))}
        </div>
      </fieldset>
      <label className="campo largo">
        <span>{inicial?.agenda_conectada ? "Trocar a agenda do Google" : "Agenda do Google Calendar (opcional)"}</span>
        <input type="url" placeholder="https://calendar.google.com/calendar/ical/.../basic.ics" value={form.ical_url}
          onChange={(e) => mudar("ical_url", e.target.value)} />
        <small className="vazio">
          No Google Calendar: Configurações → clique na agenda → Integrar agenda → Endereço secreto no formato iCal.
          Os eventos dessa agenda aparecem no LUME na cor da frente.
        </small>
      </label>
      <div className="acoes">
        {onCancelar && <button type="button" className="btn btn-quieto" onClick={onCancelar}>Cancelar</button>}
        <button type="submit" className="btn btn-primario">{inicial ? "Salvar" : "Adicionar frente"}</button>
      </div>
    </form>
  );
}

export default function Frentes({ frentes, atividades, onCriar, onEditar, onApagar }) {
  const [criando, setCriando] = useState(false);
  const [editando, setEditando] = useState(null);

  return (
    <div className="pagina">
      <div className="barra">
        <p className="vazio">Cada frente é uma parte da sua vida universitária. Ligue cada uma à agenda dela no Google.</p>
        <button className="btn btn-primario" onClick={() => setCriando(true)}>+ Nova frente</button>
      </div>

      <div className="grade-cards">
        {frentes.map((f) => {
          const doFrente = atividades.filter((a) => a.frente_id === f.id);
          const abertas = doFrente.filter((a) => a.status !== "feito").length;
          return (
            <article key={f.id} className={`card frente tom-${f.cor}`}>
              <div className="card-topo">
                <span className="tag">{CATEGORIAS_FRENTE[f.categoria]}</span>
                {f.agenda_conectada && <span className="tag">Agenda conectada</span>}
              </div>
              <h3>{f.nome}</h3>
              <p className="numero">{abertas}</p>
              <p>{abertas === 1 ? "atividade aberta" : "atividades abertas"} de {doFrente.length}</p>
              <div className="card-acoes">
                <span className="espaco" />
                <button className="link" onClick={() => setEditando(f)}>Editar</button>
                <button
                  className="link perigo"
                  onClick={() => {
                    if (confirm(`Apagar "${f.nome}" também apaga as atividades dela. Continuar?`)) onApagar(f.id);
                  }}
                >
                  Apagar
                </button>
              </div>
            </article>
          );
        })}
      </div>

      {criando && (
        <Modal titulo="Nova frente" onFechar={() => setCriando(false)}>
          <FrenteForm onCancelar={() => setCriando(false)}
            onSalvar={async (dados) => (await onCriar(dados)) && setCriando(false)} />
        </Modal>
      )}

      {editando && (
        <Modal titulo={`Editar ${editando.nome}`} onFechar={() => setEditando(null)}>
          <FrenteForm inicial={editando} onCancelar={() => setEditando(null)}
            onSalvar={async (dados) => (await onEditar(editando.id, dados)) && setEditando(null)} />
          {editando.agenda_conectada && (
            <button className="link perigo desconectar"
              onClick={async () => (await onEditar(editando.id, { ical_url: null })) && setEditando(null)}>
              Desconectar agenda do Google
            </button>
          )}
        </Modal>
      )}
    </div>
  );
}
