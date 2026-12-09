import { useEffect, useState } from "react";
import { api } from "./api.js";
import Icone from "./components/Icone.jsx";
import Sparkle from "./components/Sparkle.jsx";
import Agenda from "./pages/Agenda.jsx";
import Assistente from "./pages/Assistente.jsx";
import Biblioteca from "./pages/Biblioteca.jsx";
import Desenvolvimento from "./pages/Desenvolvimento.jsx";
import Frentes from "./pages/Frentes.jsx";
import Inicio from "./pages/Inicio.jsx";
import Oportunidades from "./pages/Oportunidades.jsx";
import Quadro from "./pages/Quadro.jsx";

const NOME = "Gabi";

const PAGINAS = [
  { id: "inicio", nome: "Início" },
  { id: "quadro", nome: "Quadro" },
  { id: "agenda", nome: "Agenda" },
  { id: "frentes", nome: "Frentes" },
  { id: "oportunidades", nome: "Oportunidades" },
  { id: "desenvolvimento", nome: "Desenvolvimento" },
  { id: "biblioteca", nome: "Biblioteca" },
  { id: "ia", nome: "Assistente IA" },
];

export default function App() {
  const [pagina, setPagina] = useState("inicio");
  const [frentes, setFrentes] = useState([]);
  const [atividades, setAtividades] = useState([]);
  const [oportunidades, setOportunidades] = useState([]);
  const [objetivos, setObjetivos] = useState([]);
  const [materiais, setMateriais] = useState([]);
  const [categorias, setCategorias] = useState({ oportunidade: [], material: [] });
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState("");

  async function recarregar() {
    const [f, a, o, ob, m, co, cm] = await Promise.all([
      api.frentes.listar(),
      api.atividades.listar(),
      api.oportunidades.listar(),
      api.objetivos.listar(),
      api.materiais.listar(),
      api.categorias.listar("oportunidade"),
      api.categorias.listar("material"),
    ]);
    setCategorias({ oportunidade: co, material: cm });
    setFrentes(f);
    setAtividades(a);
    setOportunidades(o);
    setObjetivos(ob);
    setMateriais(m);
  }

  useEffect(() => {
    recarregar()
      .catch(() => setErro("Não consegui falar com a API. Ela está rodando em localhost:8000?"))
      .finally(() => setCarregando(false));
  }, []);

  // Roda uma chamada à API, recarrega os dados e devolve true se deu certo
  async function executar(acao) {
    try {
      await acao();
      await recarregar();
      setErro("");
      return true;
    } catch (e) {
      setErro(e.message);
      return false;
    }
  }

  const dados = { frentes, atividades, oportunidades, objetivos, materiais, categorias };
  const categoriasApi = {
    onCriar: (d) => executar(() => api.categorias.criar(d)),
    onEditar: (id, d) => executar(() => api.categorias.editar(id, d)),
    onApagar: (id) => executar(() => api.categorias.apagar(id)),
  };
  const crud = (recurso) => ({
    onCriar: (d) => executar(() => api[recurso].criar(d)),
    onEditar: (id, d) => executar(() => api[recurso].editar(id, d)),
    onApagar: (id) => executar(() => api[recurso].apagar(id)),
  });

  return (
    <div className="app">
      <aside className="lateral">
        <div className="logo">
          lume<Sparkle size={18} className="brilho" />
        </div>

        <nav aria-label="Seções">
          {PAGINAS.map((p) => (
            <button
              key={p.id}
              className={`item-nav ${pagina === p.id ? "ativo" : ""}`}
              aria-current={pagina === p.id ? "page" : undefined}
              onClick={() => setPagina(p.id)}
            >
              <Icone nome={p.id} />
              <span>{p.nome}</span>
            </button>
          ))}
        </nav>

      </aside>

      <main className={pagina === "ia" ? "main-chat" : ""}>
        {pagina !== "inicio" && <h1>{PAGINAS.find((p) => p.id === pagina).nome}</h1>}

        {erro && (
          <div className="erro" role="alert">
            <span>{erro}</span>
            <button className="link" onClick={() => setErro("")}>Fechar</button>
          </div>
        )}

        {carregando ? (
          <p className="vazio">Carregando...</p>
        ) : (
          <>
            {pagina === "inicio" && <Inicio nome={NOME} {...dados} irPara={setPagina} />}
            {pagina === "quadro" && <Quadro {...dados} {...crud("atividades")} />}
            {pagina === "agenda" && <Agenda {...dados} />}
            {pagina === "frentes" && <Frentes {...dados} {...crud("frentes")} />}
            {pagina === "oportunidades" && <Oportunidades {...dados} {...crud("oportunidades")} categoriasApi={categoriasApi} />}
            {pagina === "desenvolvimento" && (
              <Desenvolvimento {...dados} objetivosApi={crud("objetivos")} materiaisApi={crud("materiais")} />
            )}
            {pagina === "biblioteca" && <Biblioteca {...dados} {...crud("materiais")} categoriasApi={categoriasApi} />}
            {pagina === "ia" && <Assistente />}
          </>
        )}
      </main>
    </div>
  );
}
