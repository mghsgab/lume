import { useState } from "react";
import Modal from "./Modal.jsx";

function LinhaCategoria({ categoria, onEditar, onApagar }) {
  const [nome, setNome] = useState(categoria.nome);
  const mudou = nome.trim() && nome.trim() !== categoria.nome;

  return (
    <li>
      <input value={nome} onChange={(e) => setNome(e.target.value)} aria-label={`Nome de ${categoria.nome}`}
        onKeyDown={(e) => e.key === "Enter" && mudou && onEditar(categoria.id, { nome: nome.trim() })} />
      {mudou && (
        <button className="link" onClick={() => onEditar(categoria.id, { nome: nome.trim() })}>Salvar</button>
      )}
      <button
        className="link perigo"
        onClick={() => {
          if (confirm(`Apagar "${categoria.nome}"? O que estiver nela fica como "Sem categoria".`)) onApagar(categoria.id);
        }}
      >
        Apagar
      </button>
    </li>
  );
}

export default function CategoriasModal({ titulo, area, categorias, api, onFechar }) {
  const [nova, setNova] = useState("");

  async function adicionar(evento) {
    evento.preventDefault();
    if (await api.onCriar({ area, nome: nova.trim() })) setNova("");
  }

  return (
    <Modal titulo={titulo} descricao="Renomear muda o nome em tudo que já usa a categoria." onFechar={onFechar}>
      <ul className="lista-categorias">
        {categorias.map((c) => (
          <LinhaCategoria key={`${c.id}-${c.nome}`} categoria={c} onEditar={api.onEditar} onApagar={api.onApagar} />
        ))}
      </ul>
      <form className="nova-categoria" onSubmit={adicionar}>
        <input placeholder="Nova categoria" value={nova} onChange={(e) => setNova(e.target.value)} required maxLength={40} />
        <button type="submit" className="btn btn-primario">Adicionar</button>
      </form>
    </Modal>
  );
}
