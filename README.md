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
| **Frentes** | Cadastro das frentes (graduação, empresa júnior, pesquisa...), cada uma com a sua cor, e a carga de atividades de cada uma. |
| **Oportunidades** | Cartões com busca e filtro por tipo. Cadastro e edição em janela, com prazo de inscrição, link do edital e status da candidatura. |

No menu lateral, **Desenvolvimento**, **Biblioteca** e **Assistente IA** aparecem como "Em breve": fazem parte da visão do produto, mas não desta versão.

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
- **Frente** (`nome`, `categoria`, `cor`): uma frente tem várias atividades. Apagar uma frente apaga as atividades dela.
- **Oportunidade** (`titulo`, `organizacao`, `categoria`, `prazo_inscricao`, `link`, `status`): o link é validado como URL pelo Pydantic.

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
| GET, PUT, DELETE | `/frentes/{id}` | busca, substitui e apaga uma frente | 200 / 204 / 404 / 422 |
| GET, POST | `/oportunidades` | lista e cria oportunidades | 200 / 201 / 422 |
| GET, PATCH, DELETE | `/oportunidades/{id}` | busca, edita e apaga uma oportunidade | 200 / 204 / 404 / 422 |
| GET | `/agenda?inicio=&fim=` | eventos do Google Calendar no período, com as repetições já expandidas | 200 / 422 / 502 |

- **201** quando algo é criado.
- **404** quando o id não existe, inclusive quando uma atividade aponta para uma frente inexistente.
- **422** quando o Pydantic recusa os dados: título curto, status fora das colunas, data ou link inválidos.
- **502** quando a agenda do Google não pode ser lida.

### Como a agenda funciona

O Google Calendar dá a cada agenda um **endereço secreto no formato iCal**, um link para um arquivo `.ics` com todos os eventos. A rota `/agenda` baixa esse arquivo (e guarda uma cópia por 5 minutos), usa a biblioteca `icalendar` para ler os eventos e a `recurring-ical-events` para expandir os que se repetem, como "aula toda terça", e devolve só os do período pedido. É **só leitura**: o LUME não cria nem altera eventos.

O link fica em `backend/.env`, que está no `.gitignore`. Ele dá acesso de leitura à agenda, então nunca vai para o GitHub. Sem o link configurado, a rota responde `{"conectado": false}` e a tela explica como conectar.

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

O banco `lume.db` é criado sozinho na primeira execução, **vazio**.

Para conectar a agenda: copie `backend/.env.example` para `backend/.env`. Depois, no Google Calendar, vá em **Configurações → (sua agenda) → Integrar agenda**, copie o **Endereço secreto no formato iCal**, cole depois de `LUME_ICAL_URL=` e reinicie a API.

Para ver o app com **dados de exemplo** (fictícios, com prazos a partir de hoje): `python seed.py`. Isso apaga o que estiver no banco.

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

São 14 testes, cobrindo o CRUD dos três recursos, os status 201, 404 e 422 e a leitura da agenda (com um calendário de exemplo, sem acessar o Google). Eles usam um SQLite em memória e não mexem no `lume.db`.

## Estrutura

```
backend/app/
  database.py              conexão com o SQLite e sessão por requisição
  models.py                tabelas frentes, atividades e oportunidades
  schemas.py               validação com Pydantic
  main.py                  cria o app, lê o .env e junta as rotas
  routers/                 frentes, atividades, oportunidades e agenda
backend/seed.py            dados de exemplo para demonstração
backend/tests/test_api.py
frontend/src/
  api.js                   todas as chamadas fetch
  labels.js                nomes em português, prazos e a ordem de urgência
  App.jsx                  abas, estado global e recarregamento
  pages/                   Inicio, Quadro, Agenda, Frentes, Oportunidades
  components/              AtividadeCard, AtividadeForm, Modal, Icone, ConectarAgenda, Sparkle
  index.css                tokens da identidade visual do LUME
```

## Identidade visual

Base creme com texto café, violeta como cor da marca, cartões em tons pastel (cada frente tem o seu) e o brilho de quatro pontas como símbolo, ligando o nome *lume* (luz) à forma. Tipografia: Bricolage Grotesque nos títulos e DM Sans no texto. Os pares de cor foram conferidos para contraste WCAG AA.

## Roadmap

O MVP é a base. O resto da visão fica para as próximas versões:

| Versão | O que entra |
|---|---|
| **V1 (esta)** | Frentes, kanban de atividades, "por onde começar", oportunidades e leitura do Google Calendar |
| V2 | Planejamento de estudos por disciplina (conteúdos, progresso, dificuldades) e trilhas de desenvolvimento pessoal (cursos, livros) |
| V3 | Google Calendar com login (OAuth): encontrar horários livres e transformar atividades em blocos de estudo na agenda |
| V4 | Assistente com IA que conhece as frentes, os prazos e o tempo disponível: "tenho o sábado livre, como organizo?" |
| V5 | Leitura de e-mails para sugerir oportunidades (editais, eventos) automaticamente |

## Como usei IA

<!-- Revise esta seção para que ela descreva exatamente o que você fez. -->

- **Ideia e produto:** conversei com o ChatGPT e com o Claude para transformar o meu problema real em um produto. Defini o público, o posicionamento e o escopo do MVP. A IA sugeriu um MVP centrado em oportunidades; eu escolhi centrar nas frentes e no kanban, porque essa é a minha dor principal.
- **Estrutura das telas:** o ChatGPT gerou uma referência de telas para outro nome (NEXO). Juntei com a primeira versão do LUME: da referência vieram o menu lateral, o resumo em números, o calendário do mês e o cadastro em janela; da nossa versão ficaram o kanban, as frentes e a identidade visual.
- **Identidade visual:** juntei referências no Pinterest e no Dribbble, e o Claude montou a partir delas uma proposta de cores, tipografia e símbolo, conferindo o contraste.
- **Código:** o Claude gerou a primeira versão da API, dos testes e das telas. Rodei tudo, testei os fluxos e revisei cada arquivo.
- **O que eu entendo e consigo explicar:** como o `Depends(get_db)` abre e fecha a sessão do banco a cada requisição; por que o PATCH usa `exclude_unset=True` (mover um cartão manda só `{"status": "fazendo"}` sem apagar os outros campos); como o `onDrop` da coluna do kanban vira uma chamada PATCH; e como o `Promise.all` recarrega os três recursos ao mesmo tempo.
