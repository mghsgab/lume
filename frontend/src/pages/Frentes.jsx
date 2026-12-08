import { useState } from "react";
import { CATEGORIAS_FRENTE, CORES } from "../labels.js";

const VAZIA = { nome: "", categoria: "graduacao", cor: "lilac" };

export default function Frentes({ frentes, atividades, onCriar, onApagar }) {
  const [form, setForm] = useState(VAZIA);

  async function enviar(evento) {
    evento.preventDefault();
    if (await onCriar(form)) setForm(VAZIA);
  }

  return (
    <div className="pagina">
      <section className="painel">
        <h2>Nova frente</h2>
        <form className="form" onSubmit={enviar}>
          <label className="campo largo">
            <span>Nome</span>
            <input
              placeholder="Ex.: Cálculo 1, CITi, Pesquisa em IA"
              value={form.nome}
              onChange={(e) => setForm({ ...form, nome: e.target.value })}
              required
              minLength={2}
            />
          </label>
          <label className="campo">
            <span>Tipo</span>
            <select value={form.categoria} onChange={(e) => setForm({ ...form, categoria: e.target.value })}>
              {Object.entries(CATEGORIAS_FRENTE).map(([valor, nome]) => (
                <option key={valor} value={valor}>{nome}</option>
              ))}
            </select>
          </label>
          <fieldset className="campo">
            <span>Cor</span>
            <div className="cores">
              {CORES.map((cor) => (
                <label key={cor} className={`cor tom-${cor} ${form.cor === cor ? "escolhida" : ""}`}>
                  <input
                    type="radio"
                    name="cor"
                    value={cor}
                    checked={form.cor === cor}
                    onChange={() => setForm({ ...form, cor })}
                  />
                  <span className="sr">{cor}</span>
                </label>
              ))}
            </div>
          </fieldset>
          <div className="acoes">
            <button type="submit" className="btn btn-primario">Adicionar frente</button>
          </div>
        </form>
      </section>

      <div className="grade-cards">
        {frentes.map((f) => {
          const doFrente = atividades.filter((a) => a.frente_id === f.id);
          const abertas = doFrente.filter((a) => a.status !== "feito").length;
          return (
            <article key={f.id} className={`card frente tom-${f.cor}`}>
              <span className="tag">{CATEGORIAS_FRENTE[f.categoria]}</span>
              <h3>{f.nome}</h3>
              <p className="numero">{abertas}</p>
              <p>{abertas === 1 ? "atividade aberta" : "atividades abertas"} de {doFrente.length}</p>
              <div className="card-acoes">
                <span className="espaco" />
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
    </div>
  );
}
