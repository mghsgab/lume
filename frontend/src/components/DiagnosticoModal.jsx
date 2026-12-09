import { useState } from "react";
import Modal from "./Modal.jsx";
import Sparkle from "./Sparkle.jsx";

const OBJETIVOS = { prova: "Passar na prova", trabalho: "Fazer um trabalho", aprender: "Aprender por conta própria", revisar: "Revisar" };
const NIVEIS = {
  nunca_vi: "Nunca vi o conteúdo",
  basico: "Sei o básico",
  travo: "Entendo a teoria, mas travo nos exercícios",
  domino: "Domino e quero aprofundar",
};
const ESTILOS = { exemplos: "Exemplos práticos", teoria: "Teoria primeiro", exercicios: "Muitos exercícios", resumos: "Resumos e esquemas", videos: "Indicação de vídeos" };

const INICIAL = {
  nome: "", objetivo: "prova", data_prova: "", horas_semana: 4, nivel: "basico",
  conteudos: "", dificuldades: "", estilo: ["exemplos", "exercicios"],
};

function Pilulas({ opcoes, valor, multiplo, onMudar, nome }) {
  const marcado = (chave) => (multiplo ? valor.includes(chave) : valor === chave);
  function escolher(chave) {
    if (!multiplo) return onMudar(chave);
    onMudar(marcado(chave) ? valor.filter((v) => v !== chave) : [...valor, chave]);
  }
  return (
    <div className="pilulas">
      {Object.entries(opcoes).map(([chave, texto]) => (
        <label key={chave} className={`pilula ${marcado(chave) ? "ativa" : ""}`}>
          <input type={multiplo ? "checkbox" : "radio"} name={nome} checked={marcado(chave)} onChange={() => escolher(chave)} />
          {texto}
        </label>
      ))}
    </div>
  );
}

export default function DiagnosticoModal({ onCriar, onFechar }) {
  const [form, setForm] = useState(INICIAL);
  const [enviando, setEnviando] = useState(false);

  function mudar(campo, valor) {
    setForm({ ...form, [campo]: valor });
  }

  async function enviar(evento) {
    evento.preventDefault();
    setEnviando(true);
    const ok = await onCriar({
      ...form,
      data_prova: form.data_prova || null,
      horas_semana: Number(form.horas_semana),
      conteudos: form.conteudos || null,
      dificuldades: form.dificuldades || null,
    });
    if (!ok) setEnviando(false);
  }

  if (enviando) {
    return (
      <Modal titulo="Montando seu plano" onFechar={() => {}}>
        <div className="vazio-grande">
          <Sparkle size={44} className="brilho pulsando" />
          <p>Lendo seu diagnóstico e montando o plano de estudos. Leva uns segundos.</p>
        </div>
      </Modal>
    );
  }

  return (
    <Modal titulo="Nova matéria" descricao="Responda rápido: com isso o assistente monta seu diagnóstico e um plano de estudos." onFechar={onFechar}>
      <form className="form diagnostico" onSubmit={enviar}>
        <label className="campo largo">
          <span>1. Qual matéria?</span>
          <input placeholder="Ex.: Cálculo 1" value={form.nome} onChange={(e) => mudar("nome", e.target.value)} required minLength={2} />
        </label>
        <fieldset className="campo largo">
          <span>2. Para que você está estudando?</span>
          <Pilulas nome="objetivo" opcoes={OBJETIVOS} valor={form.objetivo} onMudar={(v) => mudar("objetivo", v)} />
        </fieldset>
        <label className="campo">
          <span>3. Quando é a prova ou entrega?</span>
          <input type="date" value={form.data_prova} onChange={(e) => mudar("data_prova", e.target.value)} />
        </label>
        <label className="campo">
          <span>4. Quantas horas por semana você tem para ela?</span>
          <input type="number" min={1} max={60} value={form.horas_semana} onChange={(e) => mudar("horas_semana", e.target.value)} required />
        </label>
        <fieldset className="campo largo">
          <span>5. Como você está nessa matéria?</span>
          <Pilulas nome="nivel" opcoes={NIVEIS} valor={form.nivel} onMudar={(v) => mudar("nivel", v)} />
        </fieldset>
        <label className="campo largo">
          <span>6. Quais conteúdos caem? (cole a ementa ou a lista da prova)</span>
          <textarea rows={2} value={form.conteudos} onChange={(e) => mudar("conteudos", e.target.value)} />
        </label>
        <label className="campo largo">
          <span>7. O que você já sabe e onde trava?</span>
          <textarea rows={2} placeholder="Ex.: entendo limites, mas me perco na regra da cadeia" value={form.dificuldades}
            onChange={(e) => mudar("dificuldades", e.target.value)} />
        </label>
        <fieldset className="campo largo">
          <span>8. Como você aprende melhor?</span>
          <Pilulas nome="estilo" multiplo opcoes={ESTILOS} valor={form.estilo} onMudar={(v) => mudar("estilo", v)} />
        </fieldset>
        <div className="acoes">
          <button type="button" className="btn btn-quieto" onClick={onFechar}>Cancelar</button>
          <button type="submit" className="btn btn-primario">Criar matéria e plano</button>
        </div>
      </form>
    </Modal>
  );
}
