const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function request(caminho, opcoes = {}) {
  const resposta = await fetch(API_URL + caminho, {
    headers: { "Content-Type": "application/json" },
    ...opcoes,
  });

  if (resposta.status === 204) return null;

  const dados = await resposta.json();
  if (!resposta.ok) {
    const detalhe = Array.isArray(dados.detail)
      ? dados.detail.map((erro) => `${erro.loc.at(-1)}: ${erro.msg}`).join("; ")
      : dados.detail;
    throw new Error(detalhe ?? "Algo deu errado");
  }
  return dados;
}

// Cria as 4 funções do CRUD para um recurso da API
function recurso(caminho) {
  return {
    listar: () => request(caminho),
    criar: (dados) => request(caminho, { method: "POST", body: JSON.stringify(dados) }),
    editar: (id, dados, metodo = "PATCH") =>
      request(`${caminho}/${id}`, { method: metodo, body: JSON.stringify(dados) }),
    apagar: (id) => request(`${caminho}/${id}`, { method: "DELETE" }),
  };
}

export const api = {
  frentes: recurso("/frentes"),
  atividades: recurso("/atividades"),
  oportunidades: recurso("/oportunidades"),
  objetivos: recurso("/objetivos"),
  materiais: recurso("/materiais"),
  categorias: {
    listar: (area) => request(`/categorias?area=${area}`),
    criar: (dados) => request("/categorias", { method: "POST", body: JSON.stringify(dados) }),
    editar: (id, dados) => request(`/categorias/${id}`, { method: "PATCH", body: JSON.stringify(dados) }),
    apagar: (id) => request(`/categorias/${id}`, { method: "DELETE" }),
  },
  assistente: {
    status: () => request("/assistente/status"),
    materias: () => request("/materias"),
    criarMateria: (diagnostico) => request("/materias", { method: "POST", body: JSON.stringify(diagnostico) }),
    refazerPlano: (id) => request(`/materias/${id}/plano`, { method: "POST" }),
    apagarMateria: (id) => request(`/materias/${id}`, { method: "DELETE" }),
    adicionarFonte: (materiaId, fonte) =>
      request(`/materias/${materiaId}/fontes`, { method: "POST", body: JSON.stringify(fonte) }),
    apagarFonte: (id) => request(`/fontes/${id}`, { method: "DELETE" }),
    conversas: () => request("/conversas"),
    conversa: (id) => request(`/conversas/${id}`),
    criarConversa: (materiaId) =>
      request("/conversas", { method: "POST", body: JSON.stringify({ materia_id: materiaId }) }),
    apagarConversa: (id) => request(`/conversas/${id}`, { method: "DELETE" }),
    enviar: (conversaId, texto) =>
      request(`/conversas/${conversaId}/mensagens`, { method: "POST", body: JSON.stringify({ texto }) }),
  },
  agenda: (inicio, fim) => request(`/agenda?inicio=${inicio}&fim=${fim}`),
};
