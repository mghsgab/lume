import { useState } from "react";
import { COLUNAS, PRIORIDADES, diasAte, textoPrazo } from "../labels.js";
import AtividadeForm from "./AtividadeForm.jsx";

export default function AtividadeCard({ atividade, frentes, onEditar, onApagar, compacto = false }) {
  const [editando, setEditando] = useState(false);
  const indice = COLUNAS.findIndex((c) => c.status === atividade.status);
  const dias = diasAte(atividade.prazo);
  const urgente = atividade.status !== "feito" && dias !== null && dias <= 2;

  function mover(passo) {
    onEditar(atividade.id, { status: COLUNAS[indice + passo].status });
  }

  if (editando) {
    return (
      <div className={`card tom-${atividade.frente.cor}`}>
        <AtividadeForm
          frentes={frentes}
          inicial={atividade}
          onSalvar={async (dados) => {
            const salvou = await onEditar(atividade.id, dados);
            if (salvou) setEditando(false);
            return salvou;
          }}
          onCancelar={() => setEditando(false)}
        />
      </div>
    );
  }

  return (
    <article
      className={`card tom-${atividade.frente.cor} ${atividade.status === "feito" ? "feito" : ""}`}
      draggable={!compacto}
      onDragStart={(e) => e.dataTransfer.setData("text/plain", String(atividade.id))}
    >
      <div className="card-topo">
        <span className="tag">{atividade.frente.nome}</span>
        {atividade.prioridade === "alta" && <span className="tag tag-alta">{PRIORIDADES.alta}</span>}
      </div>
      <h3>{atividade.titulo}</h3>
      {atividade.descricao && !compacto && <p className="descricao">{atividade.descricao}</p>}
      <p className={urgente ? "prazo urgente" : "prazo"}>{textoPrazo(atividade.prazo, atividade.status === "feito")}</p>

      {!compacto && (
        <div className="card-acoes">
          <button className="icone" disabled={indice === 0} onClick={() => mover(-1)} aria-label="Mover para a coluna anterior">←</button>
          <button className="icone" disabled={indice === COLUNAS.length - 1} onClick={() => mover(1)} aria-label="Mover para a próxima coluna">→</button>
          <span className="espaco" />
          <button className="link" onClick={() => setEditando(true)}>Editar</button>
          <button className="link perigo" onClick={() => onApagar(atividade.id)}>Apagar</button>
        </div>
      )}
    </article>
  );
}
