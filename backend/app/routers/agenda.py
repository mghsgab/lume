import os
import time
from datetime import date, datetime, timedelta

import httpx
import icalendar
import recurring_ical_events
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/agenda", tags=["Agenda (Google Calendar)"])

CACHE_SEGUNDOS = 300
_cache = {"quando": 0.0, "ics": None}


def baixar_ics(url: str) -> bytes:
    # Guarda o arquivo por 5 minutos para não baixar a agenda a cada clique
    if _cache["ics"] and time.time() - _cache["quando"] < CACHE_SEGUNDOS:
        return _cache["ics"]
    resposta = httpx.get(url, timeout=10, follow_redirects=True)
    resposta.raise_for_status()
    _cache.update(quando=time.time(), ics=resposta.content)
    return resposta.content


@router.get("")
def listar_eventos(inicio: date | None = None, fim: date | None = None):
    url = os.getenv("LUME_ICAL_URL")
    if not url:
        return {"conectado": False, "eventos": []}

    inicio = inicio or date.today()
    fim = fim or inicio + timedelta(days=7)
    if fim < inicio:
        raise HTTPException(422, "A data final precisa ser depois da inicial")

    try:
        calendario = icalendar.Calendar.from_ical(baixar_ics(url))
    except (httpx.HTTPError, ValueError):
        raise HTTPException(502, "Não consegui ler a agenda do Google Calendar")

    # Expande eventos que se repetem (ex.: aula toda terça) dentro do período
    ocorrencias = recurring_ical_events.of(calendario).between(inicio, fim + timedelta(days=1))

    eventos = []
    for evento in ocorrencias:
        comeco = evento["DTSTART"].dt
        termino = evento["DTEND"].dt if "DTEND" in evento else comeco
        eventos.append({
            "titulo": str(evento.get("SUMMARY", "Sem título")),
            "inicio": comeco.isoformat(),
            "fim": termino.isoformat(),
            "dia_inteiro": not isinstance(comeco, datetime),
            "local": str(evento["LOCATION"]) if "LOCATION" in evento else None,
        })

    eventos.sort(key=lambda e: e["inicio"])
    return {"conectado": True, "eventos": eventos}
