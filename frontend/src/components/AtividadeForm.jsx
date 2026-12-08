import { useState } from "react";
import { PRIORIDADES } from "../labels.js";

const VAZIA = { titulo: "", descricao: "", prioridade: "media", prazo: "", frente_id: "" };

export default function AtividadeForm({ frentes, inicial, frenteSugerida, onSalvar, onCancelar }) {
  const [form, setForm] = useState(
    inicial
      ? { ...inicial, descricao: inicial.descricao ?? "", prazo: inicial.prazo ?? "" }
      : { ...VAZIA, frente_id: frenteSugerida ?? "" }
  );

  function mudar(campo, valor) {
    setForm({ ...form, [campo]: valor });
  }

  async function enviar(evento) {
    evento.preventDefault();
    const salvou = await onSalvar({
      titulo: form.titulo,
      descricao: form.descricao || null,
      prioridade: form.prioridade,
      prazo: form.prazo || null,
      frente_id: Number(form.frente_id),
    });
    if (salvou && !inicial) setForm({ ...VAZIA, frente_id: form.frente_id });
  }

  return (
    <form className="form" onSubmit={enviar}>
      <label className="campo largo">
        <span>O que precisa ser feito?</span>
        <input value={form.titulo} onChange={(e) => mudar("titulo", e.target.value)} required minLength={3} />
      </label>
      <label className="campo">
        <span>Frente</span>
        <select value={form.frente_id} onChange={(e) => mudar("frente_id", e.target.value)} required>
          <option value="" disabled>Escolha</option>
          {frentes.map((f) => (
            <option key={f.id} value={f.id}>{f.nome}</option>
          ))}
        </select>
      </label>
      <label className="campo">
        <span>Prioridade</span>
        <select value={form.prioridade} onChange={(e) => mudar("prioridade", e.target.value)}>
          {Object.entries(PRIORIDADES).map(([valor, nome]) => (
            <option key={valor} value={valor}>{nome}</option>
          ))}
        </select>
      </label>
      <label className="campo">
        <span>Prazo</span>
        <input type="date" value={form.prazo} onChange={(e) => mudar("prazo", e.target.value)} />
      </label>
      <label className="campo largo">
        <span>Detalhes (opcional)</span>
        <textarea rows={2} value={form.descricao} onChange={(e) => mudar("descricao", e.target.value)} />
      </label>
      <div className="acoes">
        {onCancelar && (
          <button type="button" className="btn btn-quieto" onClick={onCancelar}>Cancelar</button>
        )}
        <button type="submit" className="btn btn-primario">{inicial ? "Salvar" : "Criar atividade"}</button>
      </div>
    </form>
  );
}
