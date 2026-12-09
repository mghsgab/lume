import { useEffect, useRef, useState } from "react";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { api } from "../api.js";
import DiagnosticoModal from "../components/DiagnosticoModal.jsx";
import Modal from "../components/Modal.jsx";
import Sparkle from "../components/Sparkle.jsx";

const SUGESTOES_GERAL = [
  "Tenho o sábado livre. Por onde eu começo?",
  "Quais prazos estão mais apertados esta semana?",
  "Monta um plano de estudo para o meu objetivo de dados",
  "Me explica qualquer coisa bem devagar, com exercícios",
];

const SUGESTOES_MATERIA = [
  "Me faça perguntas sobre minhas fontes, uma por vez",
  "Qual é o próximo passo do meu plano?",
  "Me explica o primeiro conteúdo do plano bem devagar",
  "Monta 5 exercícios no estilo de prova, do mais fácil ao mais difícil",
];

const TIPOS_POR_EXTENSAO = { md: "text/markdown", txt: "text/plain", pdf: "application/pdf" };

function lerArquivo(arquivo) {
  return new Promise((resolver, rejeitar) => {
    const leitor = new FileReader();
    leitor.onload = () => resolver(String(leitor.result).split(",")[1] ?? "");
    leitor.onerror = rejeitar;
    leitor.readAsDataURL(arquivo);
  });
}

function Markdowned({ texto }) {
  return <div className="markdown"><Markdown remarkPlugins={[remarkGfm]}>{texto}</Markdown></div>;
}

export default function Assistente() {
  const [conectado, setConectado] = useState(null);
  const [materias, setMaterias] = useState([]);
  const [conversas, setConversas] = useState([]);
  const [materiaId, setMateriaId] = useState(null); // null = Geral
  const [conversa, setConversa] = useState(null);
  const [texto, setTexto] = useState("");
  const [pendente, setPendente] = useState(null); // pergunta enviada esperando resposta
  const [erro, setErro] = useState("");
  const [criandoMateria, setCriandoMateria] = useState(false);
  const [vendoPlano, setVendoPlano] = useState(false);
  const [listaAberta, setListaAberta] = useState(false);
  const lista = useRef(null);
  const seletorDeArquivo = useRef(null);

  const materia = materias.find((m) => m.id === materiaId) ?? null;
  const conversasDaMateria = conversas.filter((c) => c.materia_id === materiaId);

  async function recarregar() {
    const [m, c] = await Promise.all([api.assistente.materias(), api.assistente.conversas()]);
    setMaterias(m);
    setConversas(c);
  }

  useEffect(() => {
    api.assistente.status().then((r) => setConectado(r.conectado)).catch(() => setConectado(false));
    recarregar().catch((e) => setErro(e.message));
  }, []);

  useEffect(() => {
    if (lista.current) lista.current.scrollTop = lista.current.scrollHeight;
  }, [conversa, pendente]);

  async function abrirConversa(id) {
    setErro("");
    setListaAberta(false);
    setConversa(await api.assistente.conversa(id));
  }

  function escolherMateria(id) {
    setMateriaId(id);
    setConversa(null);
    setErro("");
  }

  async function enviar(conteudo) {
    const pergunta = conteudo.trim();
    if (!pergunta || pendente) return;
    setTexto("");
    setErro("");
    setPendente(pergunta);
    try {
      const atual = conversa ?? (await api.assistente.criarConversa(materiaId));
      setConversa(await api.assistente.enviar(atual.id, pergunta));
      await recarregar();
    } catch (e) {
      setErro(e.message);
      setTexto(pergunta);
    } finally {
      setPendente(null);
    }
  }

  async function criarMateria(diagnostico) {
    try {
      const { materia: nova, conversa_id, aviso } = await api.assistente.criarMateria(diagnostico);
      await recarregar();
      setMateriaId(nova.id);
      setConversa(await api.assistente.conversa(conversa_id));
      setCriandoMateria(false);
      setErro(aviso ?? "");
      return true;
    } catch (e) {
      setErro(e.message);
      setCriandoMateria(false);
      return false;
    }
  }

  async function adicionarFontes(arquivos) {
    setErro("");
    for (const arquivo of arquivos) {
      const extensao = arquivo.name.split(".").pop().toLowerCase();
      try {
        await api.assistente.adicionarFonte(materiaId, {
          nome: arquivo.name,
          tipo: arquivo.type || TIPOS_POR_EXTENSAO[extensao] || "application/octet-stream",
          dados_base64: await lerArquivo(arquivo),
        });
      } catch (e) {
        setErro(`${arquivo.name}: ${e.message}`);
      }
    }
    await recarregar();
  }

  async function refazerPlano() {
    setErro("");
    try {
      await api.assistente.refazerPlano(materiaId);
      await recarregar();
    } catch (e) {
      setErro(e.message);
    }
  }

  async function executar(acao) {
    try {
      await acao();
      await recarregar();
    } catch (e) {
      setErro(e.message);
    }
  }

  function aoTeclar(evento) {
    if (evento.key === "Enter" && !evento.shiftKey) {
      evento.preventDefault();
      enviar(texto);
    }
  }

  if (conectado === false) {
    return (
      <section className="painel conectar-ia">
        <h2>Conecte o assistente</h2>
        <ol>
          <li>Entre em <a href="https://aistudio.google.com/apikey" target="_blank" rel="noreferrer">aistudio.google.com/apikey</a> com sua conta Google e clique em <em>Create API key</em>.</li>
          <li>Copie a chave e cole em <code>backend/.env</code> como <code>LUME_GEMINI_KEY=...</code></li>
          <li>Reinicie a API (Ctrl + C e <code>uvicorn app.main:app --reload</code>) e recarregue esta página.</li>
        </ol>
      </section>
    );
  }

  const mensagens = conversa?.mensagens ?? [];
  const sugestoes = materia ? SUGESTOES_MATERIA : SUGESTOES_GERAL;

  return (
    <div className="ia-layout">
      <aside className={`painel-ia ${listaAberta ? "aberta" : ""}`}>
        <div className="painel-ia-topo">
          <h2>Matérias</h2>
          <button className="link" onClick={() => setCriandoMateria(true)}>+ Nova</button>
        </div>
        <nav className="lista-materias" aria-label="Matérias">
          {[{ id: null, nome: "Geral" }, ...materias].map((m) => (
            <div key={m.id ?? "geral"}>
              <button className={`item-materia ${materiaId === m.id ? "ativo" : ""}`} onClick={() => escolherMateria(m.id)}>
                {m.nome}
              </button>
              {materiaId === m.id && (
                <ul className="lista-conversas">
                  <li>
                    <button className="link nova-conversa" onClick={() => { setConversa(null); setListaAberta(false); }}>
                      + Nova conversa
                    </button>
                  </li>
                  {conversasDaMateria.map((c) => (
                    <li key={c.id} className={conversa?.id === c.id ? "ativa" : ""}>
                      <button className="titulo-conversa" onClick={() => abrirConversa(c.id)}>{c.titulo}</button>
                      <button className="apagar-conversa" aria-label={`Apagar conversa ${c.titulo}`}
                        onClick={() => executar(async () => {
                          await api.assistente.apagarConversa(c.id);
                          if (conversa?.id === c.id) setConversa(null);
                        })}>✕</button>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          ))}
        </nav>
      </aside>

      <section className="chat">
        <div className="chat-topo">
          <button className="link abrir-lista" onClick={() => setListaAberta(!listaAberta)}>
            ☰ {materia?.nome ?? "Geral"}
          </button>
          {materia && (
            <div className="materia-acoes">
              <button className="chip" onClick={() => setVendoPlano(true)}>Plano de estudos</button>
              {materia.fontes.map((f) => (
                <span key={f.id} className="chip fonte" title={f.nome}>
                  {f.nome}
                  <button aria-label={`Remover fonte ${f.nome}`} onClick={() => executar(() => api.assistente.apagarFonte(f.id))}>✕</button>
                </span>
              ))}
              <button className="chip" onClick={() => seletorDeArquivo.current?.click()}>+ Fonte</button>
            </div>
          )}
        </div>

        <div className="chat-mensagens" ref={lista}>
          {mensagens.length === 0 && !pendente && (
            <div className="chat-vazio">
              <Sparkle size={44} className="brilho" />
              <h2>{materia ? materia.nome : "Como posso te ajudar hoje?"}</h2>
              <p className="vazio">
                {materia
                  ? "Pergunte sobre a matéria, peça exercícios ou adicione fontes (fotos do caderno, PDFs, listas) para eu te fazer perguntas sobre elas."
                  : "Explico qualquer assunto devagar, com exercícios, e conheço suas frentes e prazos. Para estudar uma matéria com plano e fontes, crie uma matéria ao lado."}
              </p>
              <div className="sugestoes">
                {sugestoes.map((s) => (
                  <button key={s} className="sugestao" onClick={() => enviar(s)}>{s}</button>
                ))}
              </div>
            </div>
          )}

          {mensagens.map((m) => (
            <div key={m.id} className={`balao ${m.papel}`}>
              {m.papel === "assistente" ? (
                <>
                  <Sparkle size={18} className="brilho avatar" />
                  <Markdowned texto={m.texto} />
                </>
              ) : (
                <p>{m.texto}</p>
              )}
            </div>
          ))}

          {pendente && (
            <>
              <div className="balao usuario"><p>{pendente}</p></div>
              <div className="balao assistente">
                <Sparkle size={18} className="brilho avatar pulsando" />
                <p className="vazio">Pensando...</p>
              </div>
            </>
          )}
          {erro && <div className="erro">{erro}</div>}
        </div>

        <div className="chat-entrada">
          {materia && (
            <button className="anexar" aria-label="Adicionar fonte" title="Adicionar fonte (imagem, PDF ou texto)"
              onClick={() => seletorDeArquivo.current?.click()}>+</button>
          )}
          <textarea
            rows={1}
            placeholder={materia ? `Pergunte sobre ${materia.nome}...` : "Pergunte qualquer coisa..."}
            value={texto}
            onChange={(e) => setTexto(e.target.value)}
            onKeyDown={aoTeclar}
            aria-label="Mensagem"
          />
          <button className="btn btn-primario" onClick={() => enviar(texto)} disabled={Boolean(pendente) || !texto.trim()}>
            Enviar
          </button>
        </div>
        <input ref={seletorDeArquivo} type="file" hidden multiple accept="image/png,image/jpeg,image/webp,application/pdf,.txt,.md"
          onChange={(e) => { adicionarFontes([...e.target.files]); e.target.value = ""; }} />
      </section>

      {criandoMateria && <DiagnosticoModal onCriar={criarMateria} onFechar={() => setCriandoMateria(false)} />}

      {vendoPlano && materia && (
        <Modal titulo={`Plano de ${materia.nome}`} onFechar={() => setVendoPlano(false)}>
          {materia.plano ? <Markdowned texto={materia.plano} /> : <p className="vazio">O plano ainda não foi gerado.</p>}
          <div className="acoes plano-acoes">
            <button className="link perigo" onClick={() => {
              if (confirm(`Apagar a matéria ${materia.nome}, com conversas e fontes?`)) {
                setVendoPlano(false);
                executar(async () => {
                  await api.assistente.apagarMateria(materia.id);
                  escolherMateria(null);
                });
              }
            }}>Apagar matéria</button>
            <span className="espaco" />
            <button className="btn btn-primario" onClick={() => { setVendoPlano(false); refazerPlano(); }}>
              {materia.plano ? "Refazer plano" : "Gerar plano"}
            </button>
          </div>
        </Modal>
      )}
    </div>
  );
}
