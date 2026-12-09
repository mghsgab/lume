import { useState } from "react";
import CategoriasModal from "../components/CategoriasModal.jsx";
import MaterialForm from "../components/MaterialForm.jsx";
import Modal from "../components/Modal.jsx";
import Sparkle from "../components/Sparkle.jsx";
import { STATUS_MATERIAL } from "../labels.js";

const TONS = ["lilac", "butter", "rose", "mint", "peach", "aqua", "sage", "coral", "sand", "lime", "orchid"];

export default function Biblioteca({ objetivos, materiais, categorias, categoriasApi, onCriar, onEditar, onApagar }) {
  const [modal, setModal] = useState(null);
  const [tipo, setTipo] = useState(null);
  const [editandoTipos, setEditandoTipos] = useState(false);
  const tipos = categorias.material;

  // Cada tipo ganha um tom fixo, pela posição na lista
  function tomDo(nomeTipo) {
    const i = tipos.findIndex((t) => t.nome === nomeTipo);
    return i === -1 ? "" : TONS[i % TONS.length];
  }

  const visiveis = tipo ? materiais.filter((m) => m.tipo === tipo) : materiais;

  async function salvar(dados) {
    const ok = modal === "novo" ? await onCriar(dados) : await onEditar(modal.id, dados);
    if (ok) setModal(null);
  }

  return (
    <div className="pagina">
      <div className="barra">
        <p className="vazio">Cursos, livros, vídeos e referências que você quer estudar.</p>
        <button className="btn btn-primario" onClick={() => setModal("novo")}>+ Adicionar material</button>
      </div>

      <div className="chips" role="group" aria-label="Filtrar por tipo">
        <button className={`chip ${tipo === null ? "ativo" : ""}`} onClick={() => setTipo(null)}>Todos</button>
        {tipos.map((t) => (
          <button key={t.id} className={`chip ${tipo === t.nome ? "ativo" : ""}`} onClick={() => setTipo(t.nome)}>
            {t.nome}
          </button>
        ))}
        <button className="link" onClick={() => setEditandoTipos(true)}>Editar tipos</button>
      </div>

      {visiveis.length === 0 ? (
        <div className="vazio-grande">
          <Sparkle size={40} className="brilho" />
          <p>{materiais.length === 0 ? "Sua biblioteca está vazia." : "Nada desse tipo."}</p>
        </div>
      ) : (
        <div className="grade-cards">
          {visiveis.map((m) => (
            <article key={m.id} className={`card ${tomDo(m.tipo) ? `tom-${tomDo(m.tipo)}` : "painel"} ${m.status === "concluido" ? "feito" : ""}`}>
              <span className="tag">{m.tipo}</span>
              <h3>{m.titulo}</h3>
              <p className="prazo">{m.objetivo ? m.objetivo.titulo : "Sem objetivo"}</p>
              <select className="status-select" aria-label="Status" value={m.status}
                onChange={(e) => onEditar(m.id, { status: e.target.value })}>
                {Object.entries(STATUS_MATERIAL).map(([valor, nome]) => (
                  <option key={valor} value={valor}>{nome}</option>
                ))}
              </select>
              <div className="card-acoes">
                {m.link && <a href={m.link} target="_blank" rel="noreferrer">Abrir</a>}
                <span className="espaco" />
                <button className="link" onClick={() => setModal(m)}>Editar</button>
                <button className="link perigo" onClick={() => onApagar(m.id)}>Apagar</button>
              </div>
            </article>
          ))}
        </div>
      )}

      {modal && (
        <Modal titulo={modal === "novo" ? "Novo material" : "Editar material"} onFechar={() => setModal(null)}>
          <MaterialForm objetivos={objetivos} tipos={tipos} inicial={modal === "novo" ? null : modal}
            onSalvar={salvar} onCancelar={() => setModal(null)} />
        </Modal>
      )}

      {editandoTipos && (
        <CategoriasModal titulo="Tipos de material" area="material" categorias={tipos}
          api={categoriasApi} onFechar={() => setEditandoTipos(false)} />
      )}
    </div>
  );
}
