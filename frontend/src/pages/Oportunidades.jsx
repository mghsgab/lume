import { useState } from "react";
import CategoriasModal from "../components/CategoriasModal.jsx";
import Modal from "../components/Modal.jsx";
import Sparkle from "../components/Sparkle.jsx";
import { STATUS_OPORTUNIDADE, diasAte, textoPrazo } from "../labels.js";

const VAZIA = { titulo: "", organizacao: "", categoria: "", prazo_inscricao: "", link: "", status: "avaliar" };
const TOM_STATUS = { avaliar: "lilac", vou_me_inscrever: "butter", inscrita: "mint", participando: "sky", descartada: "" };

function OportunidadeForm({ categorias, inicial, onSalvar, onCancelar }) {
  const [form, setForm] = useState(
    inicial
      ? {
          ...inicial,
          organizacao: inicial.organizacao ?? "",
          prazo_inscricao: inicial.prazo_inscricao ?? "",
          link: inicial.link ?? "",
        }
      : { ...VAZIA, categoria: categorias[0]?.nome ?? "" }
  );

  function mudar(campo, valor) {
    setForm({ ...form, [campo]: valor });
  }

  function enviar(evento) {
    evento.preventDefault();
    onSalvar({
      titulo: form.titulo,
      organizacao: form.organizacao || null,
      categoria: form.categoria,
      prazo_inscricao: form.prazo_inscricao || null,
      link: form.link || null,
      status: form.status,
    });
  }

  return (
    <form className="form" onSubmit={enviar}>
      <label className="campo largo">
        <span>Nome da oportunidade</span>
        <input placeholder="Ex.: Programa de Iniciação Científica" value={form.titulo}
          onChange={(e) => mudar("titulo", e.target.value)} required minLength={3} />
      </label>
      <label className="campo">
        <span>Organização</span>
        <input placeholder="Ex.: CIn-UFPE" value={form.organizacao} onChange={(e) => mudar("organizacao", e.target.value)} />
      </label>
      <label className="campo">
        <span>Tipo</span>
        <select value={form.categoria} onChange={(e) => mudar("categoria", e.target.value)} required>
          {!categorias.some((c) => c.nome === form.categoria) && form.categoria && (
            <option value={form.categoria}>{form.categoria}</option>
          )}
          {categorias.map((c) => (
            <option key={c.id} value={c.nome}>{c.nome}</option>
          ))}
        </select>
      </label>
      <label className="campo">
        <span>Inscrições até</span>
        <input type="date" value={form.prazo_inscricao} onChange={(e) => mudar("prazo_inscricao", e.target.value)} />
      </label>
      <label className="campo largo">
        <span>Link do edital</span>
        <input type="url" placeholder="https://" value={form.link} onChange={(e) => mudar("link", e.target.value)} />
      </label>
      <fieldset className="campo largo">
        <span>Meu acompanhamento</span>
        <div className="pilulas">
          {Object.entries(STATUS_OPORTUNIDADE).map(([valor, nome]) => (
            <label key={valor} className={`pilula ${form.status === valor ? "ativa" : ""}`}>
              <input type="radio" name="status" value={valor} checked={form.status === valor}
                onChange={() => mudar("status", valor)} />
              {nome}
            </label>
          ))}
        </div>
      </fieldset>
      <div className="acoes">
        <button type="button" className="btn btn-quieto" onClick={onCancelar}>Cancelar</button>
        <button type="submit" className="btn btn-primario">Salvar oportunidade</button>
      </div>
    </form>
  );
}

export default function Oportunidades({ oportunidades, categorias, categoriasApi, onCriar, onEditar, onApagar }) {
  const [modal, setModal] = useState(null); // null, "nova" ou a oportunidade sendo editada
  const [categoria, setCategoria] = useState(null);
  const [busca, setBusca] = useState("");
  const [mostrarDescartadas, setMostrarDescartadas] = useState(false);
  const [editandoCategorias, setEditandoCategorias] = useState(false);
  const lista = categorias.oportunidade;

  const visiveis = oportunidades
    .filter((o) => mostrarDescartadas || o.status !== "descartada")
    .filter((o) => !categoria || o.categoria === categoria)
    .filter((o) => o.titulo.toLowerCase().includes(busca.trim().toLowerCase()));

  async function salvar(dados) {
    const ok = modal === "nova" ? await onCriar(dados) : await onEditar(modal.id, dados);
    if (ok) setModal(null);
  }

  return (
    <div className="pagina">
      <div className="barra">
        <p className="vazio">Estágio, bolsa, evento, curso: guarde aqui antes que o prazo passe.</p>
        <button className="btn btn-primario" onClick={() => setModal("nova")}>+ Nova oportunidade</button>
      </div>

      <div className="barra">
        <input className="busca" type="search" placeholder="Buscar por nome..." value={busca}
          onChange={(e) => setBusca(e.target.value)} aria-label="Buscar oportunidade" />
        <label className="check">
          <input type="checkbox" checked={mostrarDescartadas} onChange={(e) => setMostrarDescartadas(e.target.checked)} />
          Mostrar descartadas
        </label>
      </div>

      <div className="chips" role="group" aria-label="Filtrar por tipo">
        <button className={`chip ${categoria === null ? "ativo" : ""}`} onClick={() => setCategoria(null)}>Todas</button>
        {lista.map((c) => (
          <button key={c.id} className={`chip ${categoria === c.nome ? "ativo" : ""}`} onClick={() => setCategoria(c.nome)}>
            {c.nome}
          </button>
        ))}
        <button className="link" onClick={() => setEditandoCategorias(true)}>Editar categorias</button>
      </div>

      {visiveis.length === 0 ? (
        <div className="vazio-grande">
          <Sparkle size={40} className="brilho" />
          <p>{oportunidades.length === 0 ? "Nenhuma oportunidade guardada ainda." : "Nada com esse filtro."}</p>
        </div>
      ) : (
        <div className="grade-cards">
          {visiveis.map((o) => {
            const dias = diasAte(o.prazo_inscricao);
            return (
              <article key={o.id} className={`card painel oportunidade ${o.status === "descartada" ? "feito" : ""}`}>
                <span className="tag">{o.categoria}</span>
                <h3>{o.titulo}</h3>
                {o.organizacao && <p className="vazio">{o.organizacao}</p>}
                <p className={dias !== null && dias >= 0 && dias <= 7 ? "prazo urgente" : "prazo"}>
                  {o.prazo_inscricao ? `Inscrições: ${textoPrazo(o.prazo_inscricao)}` : "Sem prazo de inscrição"}
                </p>
                <select className={`status-select tom-${TOM_STATUS[o.status]}`} aria-label="Status"
                  value={o.status} onChange={(e) => onEditar(o.id, { status: e.target.value })}>
                  {Object.entries(STATUS_OPORTUNIDADE).map(([valor, nome]) => (
                    <option key={valor} value={valor}>{nome}</option>
                  ))}
                </select>
                <div className="card-acoes">
                  {o.link && <a href={o.link} target="_blank" rel="noreferrer">Edital</a>}
                  <span className="espaco" />
                  <button className="link" onClick={() => setModal(o)}>Editar</button>
                  <button className="link perigo" onClick={() => onApagar(o.id)}>Apagar</button>
                </div>
              </article>
            );
          })}
        </div>
      )}

      {modal && (
        <Modal
          titulo={modal === "nova" ? "Nova oportunidade" : "Editar oportunidade"}
          descricao="Preencha o que souber. Só o nome e o tipo são obrigatórios."
          onFechar={() => setModal(null)}
        >
          <OportunidadeForm categorias={lista} inicial={modal === "nova" ? null : modal} onSalvar={salvar} onCancelar={() => setModal(null)} />
        </Modal>
      )}

      {editandoCategorias && (
        <CategoriasModal titulo="Categorias de oportunidades" area="oportunidade" categorias={lista}
          api={categoriasApi} onFechar={() => setEditandoCategorias(false)} />
      )}
    </div>
  );
}
