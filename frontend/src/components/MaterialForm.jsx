import { useState } from "react";
import { STATUS_MATERIAL } from "../labels.js";

const VAZIO = { titulo: "", tipo: "", link: "", status: "quero", objetivo_id: "" };

export default function MaterialForm({ objetivos, tipos, inicial, objetivoFixo, onSalvar, onCancelar }) {
  const [form, setForm] = useState(
    inicial
      ? { ...inicial, link: inicial.link ?? "", objetivo_id: inicial.objetivo_id ?? "" }
      : { ...VAZIO, tipo: tipos[0]?.nome ?? "", objetivo_id: objetivoFixo ?? "" }
  );

  function mudar(campo, valor) {
    setForm({ ...form, [campo]: valor });
  }

  function enviar(evento) {
    evento.preventDefault();
    onSalvar({
      titulo: form.titulo,
      tipo: form.tipo,
      link: form.link || null,
      status: form.status,
      objetivo_id: form.objetivo_id ? Number(form.objetivo_id) : null,
    });
  }

  return (
    <form className="form" onSubmit={enviar}>
      <label className="campo largo">
        <span>Nome</span>
        <input placeholder="Ex.: Curso de Excel, Clean Code" value={form.titulo}
          onChange={(e) => mudar("titulo", e.target.value)} required minLength={2} />
      </label>
      <label className="campo">
        <span>Tipo</span>
        <select value={form.tipo} onChange={(e) => mudar("tipo", e.target.value)} required>
          {!tipos.some((t) => t.nome === form.tipo) && form.tipo && <option value={form.tipo}>{form.tipo}</option>}
          {tipos.map((t) => (
            <option key={t.id} value={t.nome}>{t.nome}</option>
          ))}
        </select>
      </label>
      <label className="campo">
        <span>Objetivo</span>
        <select value={form.objetivo_id} onChange={(e) => mudar("objetivo_id", e.target.value)}>
          <option value="">Nenhum</option>
          {objetivos.map((o) => (
            <option key={o.id} value={o.id}>{o.titulo}</option>
          ))}
        </select>
      </label>
      <label className="campo">
        <span>Link</span>
        <input type="url" placeholder="https://" value={form.link} onChange={(e) => mudar("link", e.target.value)} />
      </label>
      <fieldset className="campo largo">
        <span>Status</span>
        <div className="pilulas">
          {Object.entries(STATUS_MATERIAL).map(([valor, nome]) => (
            <label key={valor} className={`pilula ${form.status === valor ? "ativa" : ""}`}>
              <input type="radio" name="status-material" value={valor} checked={form.status === valor}
                onChange={() => mudar("status", valor)} />
              {nome}
            </label>
          ))}
        </div>
      </fieldset>
      <div className="acoes">
        <button type="button" className="btn btn-quieto" onClick={onCancelar}>Cancelar</button>
        <button type="submit" className="btn btn-primario">Salvar material</button>
      </div>
    </form>
  );
}
