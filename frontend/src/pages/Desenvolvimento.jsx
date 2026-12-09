import { useState } from "react";
import MaterialForm from "../components/MaterialForm.jsx";
import Modal from "../components/Modal.jsx";
import Sparkle from "../components/Sparkle.jsx";
import { STATUS_OBJETIVO } from "../labels.js";

export default function Desenvolvimento({ objetivos, categorias, objetivosApi, materiaisApi }) {
  const [objetivoModal, setObjetivoModal] = useState(null); // null, "novo" ou o objetivo sendo editado
  const [form, setForm] = useState({ titulo: "", descricao: "" });
  const [materialPara, setMaterialPara] = useState(null);

  function abrirObjetivo(objetivo) {
    setForm(objetivo === "novo" ? { titulo: "", descricao: "" } : { titulo: objetivo.titulo, descricao: objetivo.descricao ?? "" });
    setObjetivoModal(objetivo);
  }

  async function salvarObjetivo(evento) {
    evento.preventDefault();
    const dados = { titulo: form.titulo, descricao: form.descricao || null };
    const ok = objetivoModal === "novo"
      ? await objetivosApi.onCriar(dados)
      : await objetivosApi.onEditar(objetivoModal.id, dados);
    if (ok) setObjetivoModal(null);
  }

  async function criarMaterial(dados) {
    if (await materiaisApi.onCriar(dados)) setMaterialPara(null);
  }

  return (
    <div className="pagina">
      <div className="barra">
        <p className="vazio">O que você quer aprender além da faculdade, e o que já estudou para chegar lá.</p>
        <button className="btn btn-primario" onClick={() => abrirObjetivo("novo")}>+ Novo objetivo</button>
      </div>

      {objetivos.length === 0 && (
        <div className="vazio-grande">
          <Sparkle size={40} className="brilho" />
          <p>Nenhum objetivo ainda. Que tal "Aprender análise de dados"?</p>
        </div>
      )}

      <div className="lista-objetivos">
        {objetivos.map((o) => {
          const total = o.materiais.length;
          const feitos = o.materiais.filter((m) => m.status === "concluido").length;
          const progresso = total ? Math.round((feitos / total) * 100) : 0;
          return (
            <section key={o.id} className={`painel objetivo ${o.status === "concluido" ? "feito" : ""}`}>
              <div className="painel-topo">
                <div>
                  <h2>{o.titulo}</h2>
                  {o.descricao && <p className="vazio">{o.descricao}</p>}
                </div>
                <select className="status-select" aria-label="Status do objetivo" value={o.status}
                  onChange={(e) => objetivosApi.onEditar(o.id, { status: e.target.value })}>
                  {Object.entries(STATUS_OBJETIVO).map(([valor, nome]) => (
                    <option key={valor} value={valor}>{nome}</option>
                  ))}
                </select>
              </div>

              <div className="progresso">
                <div className="progresso-barra" role="progressbar" aria-valuenow={progresso} aria-valuemin={0} aria-valuemax={100}>
                  <span style={{ width: `${progresso}%` }} />
                </div>
                <strong>{progresso}%</strong>
                <small>{feitos} de {total} materiais</small>
              </div>

              <ul className="checklist">
                {o.materiais.map((m) => (
                  <li key={m.id}>
                    <label className="check">
                      <input type="checkbox" checked={m.status === "concluido"}
                        onChange={() => materiaisApi.onEditar(m.id, { status: m.status === "concluido" ? "quero" : "concluido" })} />
                      <span className={m.status === "concluido" ? "riscado" : ""}>{m.titulo}</span>
                    </label>
                    <span className="tag">{m.tipo}</span>
                    <button className="icone pequeno" aria-label={`Tirar ${m.titulo} deste objetivo`} title="Tirar do objetivo (continua na Biblioteca)"
                      onClick={() => materiaisApi.onEditar(m.id, { objetivo_id: null })}>✕</button>
                  </li>
                ))}
              </ul>

              <div className="card-acoes">
                <button className="link" onClick={() => setMaterialPara(o.id)}>+ Material</button>
                <span className="espaco" />
                <button className="link" onClick={() => abrirObjetivo(o)}>Editar</button>
                <button
                  className="link perigo"
                  onClick={() => {
                    if (confirm(`Apagar "${o.titulo}"? Os materiais continuam na Biblioteca.`)) objetivosApi.onApagar(o.id);
                  }}
                >
                  Apagar
                </button>
              </div>
            </section>
          );
        })}
      </div>

      {objetivoModal && (
        <Modal titulo={objetivoModal === "novo" ? "Novo objetivo" : "Editar objetivo"}
          descricao="Algo que você quer aprender ou desenvolver." onFechar={() => setObjetivoModal(null)}>
          <form className="form" onSubmit={salvarObjetivo}>
            <label className="campo largo">
              <span>Objetivo</span>
              <input placeholder="Ex.: Aprender análise de dados" value={form.titulo}
                onChange={(e) => setForm({ ...form, titulo: e.target.value })} required minLength={3} />
            </label>
            <label className="campo largo">
              <span>Por quê? (opcional)</span>
              <textarea rows={2} value={form.descricao} onChange={(e) => setForm({ ...form, descricao: e.target.value })} />
            </label>
            <div className="acoes">
              <button type="button" className="btn btn-quieto" onClick={() => setObjetivoModal(null)}>Cancelar</button>
              <button type="submit" className="btn btn-primario">{objetivoModal === "novo" ? "Criar objetivo" : "Salvar"}</button>
            </div>
          </form>
        </Modal>
      )}

      {materialPara && (
        <Modal titulo="Novo material" descricao="Ele também aparece na Biblioteca." onFechar={() => setMaterialPara(null)}>
          <MaterialForm objetivos={objetivos} tipos={categorias.material} objetivoFixo={materialPara} onSalvar={criarMaterial}
            onCancelar={() => setMaterialPara(null)} />
        </Modal>
      )}
    </div>
  );
}
