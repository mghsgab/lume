import { useState } from "react";
import AtividadeCard from "../components/AtividadeCard.jsx";
import AtividadeForm from "../components/AtividadeForm.jsx";
import Modal from "../components/Modal.jsx";
import { COLUNAS, ordenarPorUrgencia } from "../labels.js";

export default function Quadro({ frentes, atividades, onCriar, onEditar, onApagar }) {
  const [filtro, setFiltro] = useState(null);
  const [criando, setCriando] = useState(false);
  const [colunaAlvo, setColunaAlvo] = useState(null);

  const visiveis = filtro ? atividades.filter((a) => a.frente_id === filtro) : atividades;

  function soltar(evento, status) {
    evento.preventDefault();
    setColunaAlvo(null);
    const id = Number(evento.dataTransfer.getData("text/plain"));
    const atividade = atividades.find((a) => a.id === id);
    if (atividade && atividade.status !== status) onEditar(id, { status });
  }

  if (frentes.length === 0) {
    return <p className="vazio">Cadastre uma frente antes de criar atividades.</p>;
  }

  return (
    <div className="pagina">
      <div className="barra">
        <div className="chips" role="group" aria-label="Filtrar por frente">
          <button className={`chip ${filtro === null ? "ativo" : ""}`} onClick={() => setFiltro(null)}>
            Todas
          </button>
          {frentes.map((f) => (
            <button
              key={f.id}
              className={`chip ${filtro === f.id ? "ativo" : ""}`}
              onClick={() => setFiltro(f.id)}
            >
              <span className={`bolinha tom-${f.cor}`} />
              {f.nome}
            </button>
          ))}
        </div>
        <button className="btn btn-primario" onClick={() => setCriando(true)}>+ Nova atividade</button>
      </div>

      {criando && (
        <Modal titulo="Nova atividade" descricao="Ela entra na coluna A fazer." onFechar={() => setCriando(false)}>
          <AtividadeForm
            frentes={frentes}
            frenteSugerida={filtro}
            onSalvar={async (dados) => {
              const salvou = await onCriar(dados);
              if (salvou) setCriando(false);
              return salvou;
            }}
            onCancelar={() => setCriando(false)}
          />
        </Modal>
      )}

      <div className="kanban">
        {COLUNAS.map((coluna) => {
          const itens = ordenarPorUrgencia(visiveis.filter((a) => a.status === coluna.status));
          return (
            <section
              key={coluna.status}
              className={`coluna ${colunaAlvo === coluna.status ? "alvo" : ""}`}
              onDragOver={(e) => {
                e.preventDefault();
                setColunaAlvo(coluna.status);
              }}
              onDragLeave={() => setColunaAlvo(null)}
              onDrop={(e) => soltar(e, coluna.status)}
            >
              <h2>
                {coluna.titulo} <small>{itens.length}</small>
              </h2>
              {itens.length === 0 && <p className="vazio">Arraste uma atividade para cá.</p>}
              {itens.map((a) => (
                <AtividadeCard key={a.id} atividade={a} frentes={frentes} onEditar={onEditar} onApagar={onApagar} />
              ))}
            </section>
          );
        })}
      </div>
    </div>
  );
}
