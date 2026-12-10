# FeedBerry · front-end

Só HTML, CSS e JavaScript (módulos ES), sem framework (ADR-001). O back-end Flask entrega estas telas e a API no mesmo endereço (ADR-005).

## Como testar

Módulos ES não funcionam abrindo o HTML direto do disco (`file://`). Dentro de `src/frontend/`:

```bash
python -m http.server
```

| Tela | Endereço |
| --- | --- |
| Login (publicador e receptor) | http://localhost:8000/ — abre direto no receptor com `/#receptor` |
| Home do publicador | http://localhost:8000/publicador/home.html |
| Home do receptor | http://localhost:8000/receptor/home.html |

O login chama a API e, se der certo, leva para a home do perfil (integração na #16; back-end na #9). Para testar o fluxo completo, suba o back-end com `python app.py` em `src/backend/` e abra http://127.0.0.1:5000/.

## Estrutura

```
src/frontend/
├── index.html            login (issue #6)
├── login/                login.css, login.js
├── estilos/              tokens.css (cores, fontes, temas) e base.css
├── componentes/          partes compartilhadas (veja componentes/README.md)
├── utils/                escapar-html, datas, plural, tema
├── publicador/           home.html, home.css, home.js, dados-mock.js
└── receptor/             home.html, home.css, home.js, dados-mock.js
```

## Para quem vai fazer o back-end

- O formato dos dados esperado está documentado em `publicador/dados-mock.js` e `receptor/dados-mock.js`. Se a API devolver o mesmo formato, as telas não mudam.
- Pontos de integração estão marcados com `TODO(...)` no código (`login/login.js`, `layout-home.js`, `receptor/home.js`, `publicador/home.js`).
- Feedback anônimo: a API **não deve enviar o autor**; o front só mostra "Anônimo".
