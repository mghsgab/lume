import { useEffect, useState } from "react";
import { api } from "../api.js";
import ConectarAgenda from "../components/ConectarAgenda.jsx";
import Sparkle from "../components/Sparkle.jsx";
import { capitalizar, diaDoEvento, hora, isoDia, nomeDoDia, somarDias } from "../labels.js";

const SEMANA = ["D", "S", "T", "Q", "Q", "S", "S"];

// As 6 semanas que aparecem na grade do mês, começando no domingo
function diasDaGrade(mes) {
  const primeiro = new Date(mes.getFullYear(), mes.getMonth(), 1);
  const inicio = somarDias(primeiro, -primeiro.getDay());
  return Array.from({ length: 42 }, (_, i) => somarDias(inicio, i));
}

export default function Agenda({ atividades, oportunidades }) {
  const [mes, setMes] = useState(() => new Date(new Date().getFullYear(), new Date().getMonth(), 1));
  const [selecionado, setSelecionado] = useState(isoDia(new Date()));
  const [agenda, setAgenda] = useState(null);

  const grade = diasDaGrade(mes);

  useEffect(() => {
    setAgenda(null);
    api.agenda(isoDia(grade[0]), isoDia(grade[41]))
      .then(setAgenda)
      .catch(() => setAgenda({ conectado: true, erro: true, eventos: [] }));
  }, [mes]);

  function doDia(dia) {
    return {
      eventos: agenda?.eventos.filter((e) => diaDoEvento(e) === dia) ?? [],
      entregas: atividades.filter((a) => a.prazo === dia && a.status !== "feito"),
      inscricoes: oportunidades.filter((o) => o.prazo_inscricao === dia && o.status !== "descartada"),
    };
  }

  function mudarMes(passo) {
    setMes(new Date(mes.getFullYear(), mes.getMonth() + passo, 1));
  }

  const hoje = isoDia(new Date());
  const dia = doDia(selecionado);
  const vazio = dia.eventos.length + dia.entregas.length + dia.inscricoes.length === 0;

  return (
    <div className="pagina">
      {agenda && !agenda.conectado && (
        <section className="painel"><ConectarAgenda /></section>
      )}
      {agenda?.erro && <div className="erro">Não consegui ler o Google Calendar agora.</div>}
      {agenda?.falhas?.length > 0 && (
        <div className="erro">Não consegui ler a agenda de: {agenda.falhas.join(", ")}.</div>
      )}

      <div className="agenda">
        <section className="painel calendario">
          <div className="painel-topo">
            <h2>{capitalizar(mes.toLocaleDateString("pt-BR", { month: "long", year: "numeric" }))}</h2>
            <div className="setas">
              <button className="icone" onClick={() => mudarMes(-1)} aria-label="Mês anterior">←</button>
              <button className="icone" onClick={() => mudarMes(1)} aria-label="Próximo mês">→</button>
            </div>
          </div>

          <div className="grade-mes" role="grid">
            {SEMANA.map((d, i) => <span key={i} className="cabecalho">{d}</span>)}
            {grade.map((data) => {
              const iso = isoDia(data);
              const { eventos, entregas, inscricoes } = doDia(iso);
              const classes = [
                "dia",
                data.getMonth() !== mes.getMonth() && "fora",
                iso === hoje && "hoje",
                iso === selecionado && "selecionado",
              ].filter(Boolean).join(" ");
              return (
                <button key={iso} className={classes} onClick={() => setSelecionado(iso)}
                  aria-label={`${data.getDate()}, ${eventos.length} compromissos, ${entregas.length} entregas`}>
                  <span className="numero-dia">{data.getDate()}</span>
                  <span className="marcas">
                    {eventos.slice(0, 3).map((e, i) => (
                      <span key={`e${i}`} className={`marca ${e.frente ? `tom-${e.frente.cor}` : "evento"}`} />
                    ))}
                    {entregas.slice(0, 3).map((a) => <span key={a.id} className={`marca tom-${a.frente.cor}`} />)}
                    {inscricoes.length > 0 && <Sparkle size={9} className="brilho" />}
                  </span>
                </button>
              );
            })}
          </div>

          <div className="legenda">
            <span><span className="marca evento" /> Agenda principal</span>
            <span><span className="marca tom-lilac" /> Evento ou entrega (cor da frente)</span>
            <span><Sparkle size={10} className="brilho" /> Fim de inscrição</span>
          </div>
        </section>

        <section className="painel">
          <h2>{nomeDoDia(selecionado)}</h2>
          {agenda === null && <p className="vazio">Carregando...</p>}
          {agenda && vazio && <p className="vazio">Dia livre.</p>}

          {dia.eventos.length > 0 && (
            <>
              <h3 className="subtitulo">Compromissos</h3>
              <ul className="lista-eventos">
                {dia.eventos.map((e, i) => (
                  <li key={i}>
                    <span className={`bolinha ${e.frente ? `tom-${e.frente.cor}` : "evento"}`} />
                    <span className="hora">{e.dia_inteiro ? "Dia todo" : `${hora(e.inicio)}–${hora(e.fim)}`}</span>
                    <span className="titulo-evento">
                      {e.titulo}
                      {(e.frente || e.local) && <small> · {[e.frente?.nome, e.local].filter(Boolean).join(" · ")}</small>}
                    </span>
                  </li>
                ))}
              </ul>
            </>
          )}

          {dia.entregas.length > 0 && (
            <>
              <h3 className="subtitulo">Para entregar</h3>
              <ul className="lista-simples">
                {dia.entregas.map((a) => (
                  <li key={a.id}>
                    <span className={`bolinha tom-${a.frente.cor}`} />
                    {a.titulo}
                    <small>{a.frente.nome}</small>
                  </li>
                ))}
              </ul>
            </>
          )}

          {dia.inscricoes.length > 0 && (
            <>
              <h3 className="subtitulo">Inscrições terminam</h3>
              <ul className="lista-simples">
                {dia.inscricoes.map((o) => (
                  <li key={o.id}>
                    <Sparkle size={14} className="brilho" />
                    {o.titulo}
                  </li>
                ))}
              </ul>
            </>
          )}
        </section>
      </div>
    </div>
  );
}
