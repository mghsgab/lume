export default function ConectarAgenda() {
  return (
    <div className="conectar">
      <p><strong>Conecte seu Google Calendar</strong></p>
      <ol>
        <li>No Google Calendar, abra as configurações da sua agenda.</li>
        <li>Em <em>Integrar agenda</em>, copie o <em>Endereço secreto no formato iCal</em>.</li>
        <li>Cole em <code>backend/.env</code> como <code>LUME_ICAL_URL=...</code> e reinicie a API.</li>
      </ol>
    </div>
  );
}
