import { useEffect, useState } from "react";
import { api } from "../api.js";
import ConectarAgenda from "../components/ConectarAgenda.jsx";
import Icone from "../components/Icone.jsx";
import Sparkle from "../components/Sparkle.jsx";
import {
  STATUS_OPORTUNIDADE, capitalizar, diaDaSemana, diaDoEvento, diaMes, diasAte, hora, isoDia, nomeDoDia,
  ordenarPorUrgencia, somarDias, textoPrazo,
} from "../labels.js";

export default function Inicio({ nome, frentes, atividades, oportunidades, irPara }) {
  const [agenda, setAgenda] = useState(null);

  useEffect(() => {
    const hoje = new Date();
    api.agenda(isoDia(hoje), isoDia(somarDias(hoje, 6)))
      .then(setAgenda)
      .catch(() => setAgenda({ conectado: true, erro: true, eventos: [] }));
  }, []);

  if (frentes.length === 0) {
    return (
      <div className="vazio-grande">
        <Sparkle size={48} className="brilho" />
        <h2>Comece pelas suas frentes</h2>
        <p>Cadastre o que ocupa seu tempo: graduação, empresa júnior, pesquisa, liga...</p>
        <button className="btn btn-primario" onClick={() => irPara("frentes")}>Cadastrar frentes</button>
      </div>
    );
  }

  const abertas = atividades.filter((a) => a.status !== "feito");
  const paraEntregar = ordenarPorUrgencia(abertas.filter((a) => a.prazo)).slice(0, 6);
  const naSemana = abertas.filter((a) => a.prazo && diasAte(a.prazo) <= 7).length;
  const fazendo = atividades.filter((a) => a.status === "fazendo");
  const eventosHoje = agenda?.eventos.filter((e) => diasAte(diaDoEvento(e)) === 0) ?? [];
  const oportunidadesAbertas = oportunidades.filter((o) => !["descartada", "participando"].includes(o.status));
  const inscricoes = oportunidadesAbertas.filter((o) => {
    const dias = diasAte(o.prazo_inscricao);
    return ["avaliar", "vou_me_inscrever"].includes(o.status) && dias !== null && dias >= 0 && dias <= 14;
  });

  // Mostra só o dia mais próximo que tem compromisso (hoje, se houver), no máximo 4
  const eventos = agenda?.eventos ?? [];
  const diaMostrado = eventos.length ? diaDoEvento(eventos[0]) : null;
  const doDia = eventos.filter((e) => diaDoEvento(e) === diaMostrado);
  const visiveis = doDia.slice(0, 4);
  const restantes = eventos.length - visiveis.length;

  const resumo = [
    { valor: naSemana, rotulo: "para entregar em 7 dias", tom: "lilac", icone: "quadro" },
    { valor: fazendo.length, rotulo: "em andamento", tom: "butter", icone: "frentes" },
    { valor: agenda?.conectado ? eventosHoje.length : "–", rotulo: "compromissos hoje", tom: "mint", icone: "agenda" },
    { valor: oportunidadesAbertas.length, rotulo: "oportunidades abertas", tom: "rose", icone: "oportunidades" },
  ];

  return (
    <div className="pagina">
      <header className="saudacao">
        <h1>Olá, {nome} <Sparkle size={26} className="brilho" /></h1>
        <p>{capitalizar(new Date().toLocaleDateString("pt-BR", { weekday: "long", day: "numeric", month: "long" }))}</p>
      </header>

      <div className="resumo">
        {resumo.map((r) => (
          <div key={r.rotulo} className="resumo-item painel">
            <span className={`resumo-icone tom-${r.tom}`}><Icone nome={r.icone} /></span>
            <div>
              <strong>{r.valor}</strong>
              <span>{r.rotulo}</span>
            </div>
          </div>
        ))}
      </div>

      <div className="grade-inicio">
        <section className="painel">
          <div className="painel-topo">
            <h2>Para entregar</h2>
            <button className="link" onClick={() => irPara("quadro")}>Ver quadro →</button>
          </div>
          {paraEntregar.length === 0 ? (
            <p className="vazio">Nenhum prazo pela frente.</p>
          ) : (
            <>
              <p className="vazio dica">Comece pela primeira: é a de prazo mais perto e maior prioridade.</p>
              <ul className="lista-datas">
                {paraEntregar.map((a, i) => {
                  const dias = diasAte(a.prazo);
                  return (
                    <li key={a.id} className={i === 0 ? "primeira" : ""}>
                      <div className={`data tom-${a.frente.cor}`}>
                        <small>{diaDaSemana(a.prazo)}</small>
                        <strong>{diaMes(a.prazo)}</strong>
                      </div>
                      <div className="texto">
                        <strong>{a.titulo}</strong>
                        <span>
                          {a.frente.nome}
                          {a.status === "fazendo" && " · fazendo"}
                          {a.prioridade === "alta" && " · prioridade alta"}
                        </span>
                      </div>
                      <span className={dias <= 2 ? "prazo urgente" : "prazo"}>{textoPrazo(a.prazo)}</span>
                    </li>
                  );
                })}
              </ul>
            </>
          )}
        </section>

        <section className="painel">
          <div className="painel-topo">
            <h2>Agenda</h2>
            <button className="link" onClick={() => irPara("agenda")}>Ver calendário →</button>
          </div>
          {agenda === null && <p className="vazio">Carregando agenda...</p>}
          {agenda && !agenda.conectado && <ConectarAgenda />}
          {agenda?.erro && <p className="vazio">Não consegui ler o Google Calendar agora.</p>}
          {agenda?.conectado && !agenda.erro && agenda.eventos.length === 0 && (
            <p className="vazio">Nenhum compromisso nos próximos 7 dias.</p>
          )}
          {visiveis.length > 0 && (
            <div className="agenda-dia">
              <h3>{nomeDoDia(diaMostrado)}</h3>
              <ul className="lista-eventos">
                {visiveis.map((e, i) => (
                  <li key={i}>
                    <span className={`bolinha ${e.frente ? `tom-${e.frente.cor}` : "evento"}`} />
                    <span className="hora">{e.dia_inteiro ? "Dia todo" : hora(e.inicio)}</span>
                    <span className="titulo-evento">{e.titulo}</span>
                  </li>
                ))}
              </ul>
              {restantes > 0 && (
                <button className="link mais" onClick={() => irPara("agenda")}>
                  + {restantes} {restantes === 1 ? "compromisso" : "compromissos"} nos próximos 7 dias
                </button>
              )}
            </div>
          )}
        </section>
      </div>

      <div className="duas-colunas">
        <section className="painel">
          <h2>Em andamento</h2>
          {fazendo.length === 0 ? (
            <p className="vazio">Nada na coluna "Fazendo".</p>
          ) : (
            <ul className="lista-simples">
              {fazendo.map((a) => (
                <li key={a.id}>
                  <span className={`bolinha tom-${a.frente.cor}`} />
                  {a.titulo}
                  <small>{a.frente.nome}</small>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="painel">
          <h2>Carga por frente</h2>
          <ul className="lista-simples">
            {frentes.map((f) => {
              const qtd = abertas.filter((a) => a.frente_id === f.id).length;
              return (
                <li key={f.id}>
                  <span className={`bolinha tom-${f.cor}`} />
                  {f.nome}
                  <span className="barra-carga" aria-hidden="true">
                    <span className={`tom-${f.cor}`} style={{ width: `${Math.min(qtd, 8) * 12.5}%` }} />
                  </span>
                  <small>{qtd === 0 ? "em dia" : `${qtd} ${qtd === 1 ? "aberta" : "abertas"}`}</small>
                </li>
              );
            })}
          </ul>
        </section>
      </div>

      <section className="painel">
        <div className="painel-topo">
          <h2>Inscrições fechando em 14 dias</h2>
          <button className="link" onClick={() => irPara("oportunidades")}>Ver oportunidades →</button>
        </div>
        {inscricoes.length === 0 ? (
          <p className="vazio">Nenhuma inscrição perto do prazo.</p>
        ) : (
          <ul className="lista-simples">
            {inscricoes.map((o) => (
              <li key={o.id}>
                <Sparkle size={14} className="brilho" />
                {o.titulo}
                <small>{textoPrazo(o.prazo_inscricao)} · {STATUS_OPORTUNIDADE[o.status]}</small>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
