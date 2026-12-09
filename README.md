# LUME ✦

**Ilumina o próximo passo da sua vida universitária.**

Mini-projeto FullStack do Trilha UFPE (Full Stack 3).

## O problema

Quem está na universidade raramente faz só as aulas. No meu caso, no próximo semestre vão ser a graduação, a empresa júnior, uma pesquisa, um projeto de extensão, uma liga acadêmica, monitoria e, provavelmente, estágio.

Eu já uso o Google Calendar para os horários, mas os horários não são o problema. O problema é **conciliar**:

- os prazos de cada frente ficam espalhados entre WhatsApp, e-mail, Classroom e a minha cabeça;
- quando sobra um sábado livre, eu sento para estudar e **não sei por onde começar**;
- planos de estudo que eu monto com IA morrem no segundo dia, porque não ficam em lugar nenhum que eu veja de novo;
- oportunidades (bolsas, estágios, eventos) passam do prazo porque eu salvo o link e esqueço.

**O que é fato e o que é hipótese:** tudo isso é a minha experiência. Que outros estudantes com muitas atividades extracurriculares passam pelo mesmo é uma **hipótese**, que eu ainda não validei com entrevistas.

## A solução

O LUME junta em um só lugar as **frentes** (cada atividade contínua da vida universitária), as **atividades** de cada frente, organizadas num quadro kanban, as **oportunidades** que eu quero acompanhar e a **agenda do Google Calendar** que eu já uso.

| Tela | O que resolve |
|---|---|
| **Início** | Resumo em números, a lista **Para entregar** (destacando por onde começar), os compromissos do **Google Calendar** dos próximos 7 dias, o que está em andamento, a carga de cada frente e as inscrições fechando em 14 dias. |
| **Agenda** | Calendário do mês que junta, em cada dia, os eventos do Google Calendar, as entregas (na cor da frente) e os fins de inscrição. Clicar num dia mostra tudo o que acontece nele. |
| **Quadro** | Kanban com *A fazer*, *Fazendo* e *Feito*. Dá para arrastar os cartões, mover com as setas, filtrar por frente, criar, editar e apagar. Cada cartão tem a cor da frente. |
| **Frentes** | Cadastro das frentes (graduação, empresa júnior, pesquisa...), com 12 cores e a carga de atividades de cada uma. Cada frente pode ser ligada à agenda dela no Google Calendar: os eventos aparecem no LUME na cor da frente, e se o nome ficar em branco o LUME usa o nome da agenda. |
| **Desenvolvimento** | Objetivos de aprendizado ("aprender análise de dados"), cada um com seus materiais e uma barra de progresso. Marcar um material como concluído atualiza o progresso. |
| **Biblioteca** | Todos os materiais (cursos, livros, vídeos, artigos, tutoriais) com filtro por tipo, status e link. Um material pode ou não estar ligado a um objetivo. |
| **Oportunidades** | Cartões com busca e filtro por tipo. Cadastro e edição em janela, com prazo de inscrição, link do edital e status da candidatura. |

| **Assistente IA** | Um chat no estilo do ChatGPT, feito com o Gemini, que explica devagar, passo a passo, com exercícios, e corrige as respostas. As conversas ficam salvas e separadas por **matéria**. Ao criar uma matéria, um **diagnóstico** de 8 perguntas (objetivo, data da prova, horas por semana, nível, conteúdos, dificuldades, jeito de aprender) gera um plano de estudos. Como no NotebookLM, cada matéria aceita **fontes** (fotos do caderno, PDFs, textos) que o assistente lê para explicar e fazer perguntas. Ele também conhece as frentes e os prazos do LUME. |

### Recurso principal: Atividade

| Campo | Tipo | Regra |
|---|---|---|
| `titulo` | texto | de 3 a 150 caracteres |
| `descricao` | texto, opcional | até 500 caracteres |
| `status` | texto | `a_fazer`, `fazendo` ou `feito` (as colunas do kanban) |
| `prioridade` | texto | `baixa`, `media` ou `alta` |
| `prazo` | data, opcional | `AAAA-MM-DD` |
| `frente_id` | inteiro | chave estrangeira para `frentes`; a frente precisa existir |

Recursos secundários:
- **Frente** (`nome`, `categoria`, `cor`, `ical_url`): uma frente tem várias atividades. Apagar uma frente apaga as atividades dela. O link da agenda fica só no banco local e nunca volta para a tela: a API responde apenas `agenda_conectada`.
- **Categoria** (`area`, `nome`): as categorias de oportunidade e os tipos de material são editáveis pela tela.
- **Oportunidade** (`titulo`, `organizacao`, `categoria`, `prazo_inscricao`, `link`, `status`): o link é validado como URL pelo Pydantic.
- **Objetivo** (`titulo`, `descricao`, `status`) e **Material** (`titulo`, `tipo`, `link`, `status`, `objetivo_id`): um objetivo tem vários materiais. A chave estrangeira é opcional, e apagar um objetivo mantém os materiais na Biblioteca, só sem o vínculo.

## API

FastAPI + SQLAlchemy + SQLite. A documentação interativa fica em `http://localhost:8000/docs`.

| Método | Rota | O que faz | Status |
|---|---|---|---|
| GET | `/atividades` | lista atividades. Aceita `?frente_id=` e `?status=` | 200 |
| GET | `/atividades/{id}` | busca uma atividade | 200 / 404 |
| POST | `/atividades` | cria uma atividade | 201 / 404 / 422 |
| PATCH | `/atividades/{id}` | edita só os campos enviados (é assim que o kanban move cartões) | 200 / 404 / 422 |
| DELETE | `/atividades/{id}` | apaga | 204 / 404 |
| GET, POST | `/frentes` | lista e cria frentes | 200 / 201 / 422 |
| GET, PATCH, DELETE | `/frentes/{id}` | busca, edita (inclusive conectar ou desconectar a agenda do Google) e apaga uma frente | 200 / 204 / 404 / 422 |
| GET, POST | `/categorias?area=` | lista e cria categorias de oportunidades e tipos de material | 200 / 201 / 409 / 422 |
| PATCH, DELETE | `/categorias/{id}` | renomeia (atualizando tudo que usa a categoria) e apaga (o que usava fica "Sem categoria") | 200 / 204 / 404 / 409 |
| GET, POST | `/oportunidades` | lista e cria oportunidades | 200 / 201 / 422 |
| GET, PATCH, DELETE | `/oportunidades/{id}` | busca, edita e apaga uma oportunidade | 200 / 204 / 404 / 422 |
| GET, POST | `/objetivos` | lista (com os materiais de cada um) e cria objetivos | 200 / 201 / 422 |
| GET, PATCH, DELETE | `/objetivos/{id}` | busca, edita e apaga um objetivo | 200 / 204 / 404 / 422 |
| GET, POST | `/materiais` | lista (aceita `?tipo=` e `?objetivo_id=`) e cria materiais | 200 / 201 / 404 / 422 |
| GET, PATCH, DELETE | `/materiais/{id}` | busca, edita e apaga um material | 200 / 204 / 404 / 422 |
| GET | `/assistente/status` | diz se a chave do Gemini está configurada | 200 |
| GET, POST | `/materias` | lista e cria matérias (o POST recebe o diagnóstico e gera o plano) | 200 / 201 / 422 |
| GET, DELETE | `/materias/{id}` | busca e apaga uma matéria, com conversas e fontes | 200 / 204 / 404 |
| POST | `/materias/{id}/plano` | gera o plano de estudos de novo | 200 / 404 / 502 |
| POST | `/materias/{id}/fontes` | anexa uma imagem, PDF ou texto (em base64, até 10 MB) | 201 / 404 / 422 |
| DELETE | `/fontes/{id}` | remove uma fonte | 204 / 404 |
| GET, POST | `/conversas` | histórico de conversas e nova conversa (geral ou de uma matéria) | 200 / 201 / 404 |
| GET, PATCH, DELETE | `/conversas/{id}` | abre, renomeia e apaga uma conversa | 200 / 204 / 404 / 422 |
| POST | `/conversas/{id}/mensagens` | manda uma mensagem e recebe a resposta do Gemini | 201 / 404 / 422 / 502 |
| GET | `/agenda?inicio=&fim=` | eventos do Google Calendar no período, com as repetições já expandidas | 200 / 422 / 502 |

- **201** quando algo é criado.
- **404** quando o id não existe, inclusive quando uma atividade aponta para uma frente inexistente.
- **422** quando o Pydantic recusa os dados: título curto, status fora das colunas, data ou link inválidos.
- **502** quando a agenda do Google não pode ser lida.

### Como o assistente funciona

As conversas, mensagens, matérias e fontes ficam no `lume.db`. O Gemini não guarda memória entre chamadas, então a cada mensagem a API envia as últimas 30 mensagens da conversa, as instruções do assistente (explicar devagar, com exemplo e exercícios, sem dar a resposta antes de ela tentar), os dados atuais do LUME e, se a conversa for de uma matéria, o diagnóstico, o plano e as fontes. Imagens e PDFs vão como anexo (`inlineData`) junto da última pergunta. O modelo é escolhido sozinho: o Flash mais novo disponível para a chave. A chave fica em `backend/.env` (`LUME_GEMINI_KEY`).

### Como a agenda funciona

O Google Calendar dá a cada agenda um **endereço secreto no formato iCal**, um link para um arquivo `.ics` com todos os eventos. A rota `/agenda` baixa esse arquivo (e guarda uma cópia por 5 minutos), usa a biblioteca `icalendar` para ler os eventos e a `recurring-ical-events` para expandir os que se repetem, como "aula toda terça", e devolve só os do período pedido. É **só leitura**: o LUME não cria nem altera eventos.

Além da agenda principal do `.env`, cada frente pode ter a sua (a agenda "CITi" ligada à frente CITi, por exemplo). A rota junta todas, marca cada evento com a frente e a cor, e remove eventos repetidos.

O link principal fica em `backend/.env`, que está no `.gitignore`. Ele dá acesso de leitura à agenda, então nunca vai para o GitHub. Sem o link configurado, a rota responde `{"conectado": false}` e a tela explica como conectar.

## Como rodar

Precisa de Python 3.10+ e Node 18+.

**1. Back-end**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

O banco `lume.db` é criado sozinho na primeira execução, **vazio**. Se você já tinha um `lume.db` de uma versão anterior, a API atualiza as tabelas sozinha ao subir, sem apagar nada.

Para conectar a agenda: copie `backend/.env.example` para `backend/.env`. Depois, no Google Calendar, vá em **Configurações → (sua agenda) → Integrar agenda**, copie o **Endereço secreto no formato iCal**, cole depois de `LUME_ICAL_URL=` e reinicie a API.

Para o assistente: crie uma chave grátis em [aistudio.google.com/apikey](https://aistudio.google.com/apikey) e cole em `backend/.env` como `LUME_GEMINI_KEY=...`.

Para ver o app com **dados de exemplo** (fictícios, com prazos a partir de hoje): `python seed.py`. **Isso apaga tudo o que estiver no banco**, por isso ele pede para digitar SIM antes.

**2. Front-end** (em outro terminal)

```bash
cd frontend
npm install
npm run dev
```

Abra `http://localhost:5173`. A primeira tela pede para cadastrar as frentes.

**3. Testes**

```bash
cd backend
pytest
```

São 31 testes, cobrindo o CRUD dos recursos, as categorias editáveis, as agendas por frente, o assistente com matérias, diagnóstico, histórico e fontes (com um Gemini falso), os status 201, 404 e 422 e a leitura da agenda (com um calendário de exemplo, sem acessar o Google). Eles usam um SQLite em memória e não mexem no `lume.db`.

## Estrutura

```
backend/app/
  database.py              conexão com o SQLite e sessão por requisição
  models.py                tabelas frentes, atividades e oportunidades
  schemas.py               validação com Pydantic
  main.py                  cria o app, lê o .env e junta as rotas
  routers/                 frentes, atividades, oportunidades, objetivos, materiais, agenda e assistente
backend/seed.py            dados de exemplo para demonstração
backend/tests/test_api.py
frontend/src/
  api.js                   todas as chamadas fetch
  labels.js                nomes em português, prazos e a ordem de urgência
  App.jsx                  abas, estado global e recarregamento
  pages/                   Inicio, Quadro, Agenda, Frentes, Oportunidades, Desenvolvimento, Biblioteca, Assistente
  components/              AtividadeCard, AtividadeForm, MaterialForm, Modal, Icone, ConectarAgenda, Sparkle
  index.css                tokens da identidade visual do LUME
```

## Identidade visual

Base creme com texto café, violeta como cor da marca, cartões em tons pastel (cada frente tem o seu) e o brilho de quatro pontas como símbolo, ligando o nome *lume* (luz) à forma. Tipografia: Bricolage Grotesque nos títulos e DM Sans no texto. Os pares de cor foram conferidos para contraste WCAG AA.

## Roadmap

O MVP é a base. O resto da visão fica para as próximas versões:

| Versão | O que entra |
|---|---|
| **V1 (esta)** | Frentes, kanban de atividades, "por onde começar", oportunidades, leitura do Google Calendar, objetivos de desenvolvimento, biblioteca de materiais e assistente de IA |
| V2 | Planejamento de estudos por disciplina: conteúdos, progresso e dificuldades |
| V3 | Google Calendar com login (OAuth): encontrar horários livres e transformar atividades em blocos de estudo na agenda |
| V4 | Assistente que cria atividades e blocos na agenda sozinho a partir do plano de estudos, e acompanha o progresso de cada matéria |
| V5 | Leitura de e-mails para sugerir oportunidades (editais, eventos) automaticamente |

## Como usei IA

- **Ideia e produto:** comecei descrevendo meu problema real para o ChatGPT, que me ajudou a transformar isso em um produto. Ele sugeriu um MVP centrado em oportunidades; eu escolhi centrar nas frentes e no quadro kanban, porque minha maior dor é conciliar várias atividades e saber por onde começar. Oportunidades, agenda, desenvolvimento e biblioteca entraram como áreas de apoio.
- **Identidade visual:** juntei referências de apps e paletas e usei o Claude para transformar isso no nome LUME, nas cores, na tipografia e no símbolo, conferindo o contraste das cores.
- **Estrutura das telas:** misturei uma proposta de telas do ChatGPT (menu lateral, resumo em números, calendário do mês, desenvolvimento e biblioteca) com a primeira versão feita no Claude (kanban, frentes e identidade).
- **Assistente dentro do LUME:** eu queria estudar dentro da plataforma do jeito que estudo no ChatGPT e no NotebookLM, então o LUME tem um assistente com o Gemini, com conversas por matéria, diagnóstico inicial, plano de estudos e fontes anexadas.
- **Código:** o Claude gerou a API, os testes e as telas. Usei o Claude Code no VS Code para montar o repositório, rodar os testes e conferir o app funcionando. Os commits fiz eu.
- **O que aprendi revisando:** como o PATCH com `exclude_unset` deixa o kanban mover um cartão mandando só o status; como a chave estrangeira liga cada atividade à sua frente e cada material ao seu objetivo; como o Pydantic gera o 422; e como a agenda lê o link iCal do Google Calendar sem precisar de login.
