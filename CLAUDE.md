# LUME — instruções para o Claude Code

Mini-projeto FullStack do Trilha UFPE (entrega 09/12). Plataforma para organizar a vida universitária: frentes, atividades num quadro kanban, oportunidades e a agenda do Google Calendar (só leitura, via link iCal).

## Stack
- backend/: Python, FastAPI, SQLAlchemy 2 (estilo Mapped), Pydantic v2, SQLite (lume.db), pytest
- frontend/: React + Vite em JavaScript (sem TypeScript), CSS puro com tokens, fetch (sem axios)

## Gabarito
A versão completa e testada está em ../lume-referencia. Use como base, mas construa só o que a etapa atual pede.

## Regras
- Nunca faça git commit nem git push. A Gabi faz os commits.
- Código conciso e com cara de humano: nomes em português, poucos comentários, nada de comentário óbvio.
- Depois de cada etapa, explique em português simples o que cada arquivo novo faz e quais conceitos ele usa.
- Não adicione bibliotecas além das do gabarito sem perguntar.
- Status HTTP: 201 ao criar, 404 para id inexistente, 422 para dados inválidos.
- Nunca leia, mostre ou copie o conteúdo de backend/.env.