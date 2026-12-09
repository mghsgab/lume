export const CATEGORIAS_FRENTE = {
  graduacao: "Graduação",
  empresa_junior: "Empresa júnior",
  pesquisa: "Pesquisa",
  extensao: "Extensão",
  liga: "Liga acadêmica",
  monitoria: "Monitoria",
  estagio: "Estágio",
  pessoal: "Pessoal",
};

export const CORES = [
  "lilac", "butter", "rose", "mint", "peach", "sky",
  "coral", "sage", "aqua", "sand", "lime", "orchid",
];

export const COLUNAS = [
  { status: "a_fazer", titulo: "A fazer" },
  { status: "fazendo", titulo: "Fazendo" },
  { status: "feito", titulo: "Feito" },
];

export const PRIORIDADES = { alta: "Alta", media: "Média", baixa: "Baixa" };

export const STATUS_OPORTUNIDADE = {
  avaliar: "Quero avaliar",
  vou_me_inscrever: "Vou me inscrever",
  inscrita: "Inscrição feita",
  participando: "Participando",
  descartada: "Não vou",
};

const PESO_PRIORIDADE = { alta: 0, media: 1, baixa: 2 };

export function diasAte(data) {
  if (!data) return null;
  const hoje = new Date();
  hoje.setHours(0, 0, 0, 0);
  return Math.round((new Date(data + "T00:00:00") - hoje) / 86400000);
}

export function textoPrazo(data, concluida = false) {
  const dias = diasAte(data);
  if (dias === null) return "Sem prazo";
  if (concluida) return new Date(data + "T00:00:00").toLocaleDateString("pt-BR", { day: "2-digit", month: "short" });
  if (dias < 0) return `Atrasada ${-dias} ${dias === -1 ? "dia" : "dias"}`;
  if (dias === 0) return "Hoje";
  if (dias === 1) return "Amanhã";
  if (dias <= 7) return `Em ${dias} dias`;
  return new Date(data + "T00:00:00").toLocaleDateString("pt-BR", { day: "2-digit", month: "short" });
}

// Ordem de "por onde começar": prazo mais perto primeiro, depois prioridade
export function ordenarPorUrgencia(atividades) {
  return [...atividades].sort((a, b) => {
    const da = diasAte(a.prazo) ?? Infinity;
    const db = diasAte(b.prazo) ?? Infinity;
    if (da !== db) return da - db;
    return PESO_PRIORIDADE[a.prioridade] - PESO_PRIORIDADE[b.prioridade];
  });
}

const DIAS_SEMANA = ["DOM", "SEG", "TER", "QUA", "QUI", "SEX", "SÁB"];

// "2026-12-10" -> Date local, sem o fuso jogar o dia para trás
export function paraData(texto) {
  return new Date(texto.length === 10 ? texto + "T00:00:00" : texto);
}

// Date -> "2026-12-10"
export function isoDia(data) {
  const d = new Date(data.getTime() - data.getTimezoneOffset() * 60000);
  return d.toISOString().slice(0, 10);
}

export function somarDias(data, dias) {
  const nova = new Date(data);
  nova.setDate(nova.getDate() + dias);
  return nova;
}

export function diaDaSemana(texto) {
  return DIAS_SEMANA[paraData(texto).getDay()];
}

export function diaMes(texto) {
  return paraData(texto).toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" });
}

export function hora(texto) {
  return paraData(texto).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
}

export function capitalizar(texto) {
  return texto.charAt(0).toUpperCase() + texto.slice(1);
}

export function nomeDoDia(texto) {
  const dias = diasAte(texto.slice(0, 10));
  if (dias === 0) return "Hoje";
  if (dias === 1) return "Amanhã";
  return capitalizar(paraData(texto.slice(0, 10)).toLocaleDateString("pt-BR", { weekday: "long", day: "numeric", month: "short" }));
}

// Dia local de um evento do Calendar (os de dia inteiro já vêm como "AAAA-MM-DD")
export function diaDoEvento(evento) {
  return evento.dia_inteiro ? evento.inicio : isoDia(paraData(evento.inicio));
}

export const STATUS_MATERIAL = { quero: "Quero ver", fazendo: "Em andamento", concluido: "Concluído" };

export const STATUS_OBJETIVO = { ativo: "Ativo", pausado: "Pausado", concluido: "Concluído" };
