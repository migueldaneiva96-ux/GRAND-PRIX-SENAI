# SNE safe — Banco de Dados

Este pacote contém tudo o que você precisa para substituir o armazenamento em `localStorage`
do site **SNE safe** por um banco de dados real.

## O que está incluído

| Arquivo | Descrição |
|---------|-----------|
| `schema.sql` | Schema completo para **PostgreSQL** com todas as 13 tabelas |
| `seed.sql` | Dados iniciais (canteiros, catalogo de EPIs, estoque fisico, usuarios de exemplo) |
| `criar_banco_sqlite.py` | Script Python para criar um banco **SQLite local** (sem servidor) |
| `backend_usuarios.py` | (já existente) Flask para autenticação e perfil de usuários |
| `app_epi_api.py` | (já existente) Flask para detecção local de EPI por visão computacional |

## Entidades modeladas

1. **usuarios** — trabalhadores e almoxarifes (login, perfil, foto, dados de emergência, tamanhos de EPI)
2. **sites** — canteiros de obra com taxa de adesão e alerta
3. **epis** — catalogo de Equipamentos de Proteção Individual (8 itens)
4. **estoque_fisico** — quantidade disponível no almoxarifado por EPI
5. **logs** / **log_epis** — checklists diários de adesão
6. **estoque** — EPIs retirados e em uso por cada trabalhador
7. **mensagens** — chat entre trabalhador e almoxarife
8. **ideias** / **ideia_votos** — sugestões e apoios
9. **incidentes** — relatos de segurança
10. **solicitacoes** — pedidos de retirada de EPI (aprovação/entrega)
11. **verificacoes** — verificações com fotos e análise de IA

## Como usar

### Opção A: SQLite local (mais rápido, sem instalar nada)

```bash
cd banco_dados
python criar_banco_sqlite.py
```

Isso cria o arquivo `sne_safe.db` na mesma pasta com todas as tabelas e dados iniciais.

Para recriar do zero:
```bash
python criar_banco_sqlite.py --reset
```

Usuários de teste (senha: `123456`):
- `joao@obra.com` (trabalhador)
- `maria@obra.com` (trabalhador)
- `carlos@obra.com` (almoxarife)
- `ana@obra.com` (trabalhador)
- `roberto@obra.com` (almoxarife)

### Opção B: PostgreSQL (produção)

```bash
# 1. Criar o banco e as tabelas
psql -U postgres -d sne_safe -f banco_dados/schema.sql

# 2. Inserir dados iniciais
psql -U postgres -d sne_safe -f banco_dados/seed.sql
```

## Conectando ao frontend

O arquivo `sne-safe-cloud.html` atualmente usa `localStorage` (`KEY = 'sne_safe_v6'`) e chama a API remota `https://grand-prix-senai-1.onrender.com` apenas para login/cadastro.

Para usar o banco de dados local, você precisa:

1. **Substituir as funções `apiFetch`/`apiLogin`/`apiRegister`** no HTML para apontar para o seu backend Flask local (ex: `http://localhost:5000`).
2. **Adicionar endpoints** no `backend_usuarios.py` (ou criar um novo `backend_epis.py`) para expor as outras entidades (EPIs, estoque, solicitacoes, verificacoes, ideias, mensagens, etc.).
3. **Substituir as funções `load()`/`save()`** que leem/gravam no `localStorage` para ler/gravar do banco via API.

O arquivo `backend_usuarios.py` já contém rotas para:
- `POST /api/register`
- `POST /api/login`
- `GET /api/user/<id>`
- `PUT /api/user/<id>`
- `GET /api/users`

Você pode seguir o mesmo padrão para adicionar as demais rotas.

## Estrutura de pastas

```
TRABALHO SENAI GRAND PRIX/
├── sne-safe-cloud.html          # Frontend (site)
├── backend_usuarios.py          # Flask: autenticação e usuários
├── app_epi_api.py               # Flask: detecção de EPI por visão computacional
├── banco_dados/
│   ├── schema.sql               # Schema PostgreSQL
│   ├── seed.sql                 # Dados iniciais
│   ├── criar_banco_sqlite.py    # Inicializador SQLite
│   └── README.md                # Este arquivo
└── uploads_epi/                 # Imagens de verificação
```

## Próximos passos sugeridos

1. Rode `criar_banco_sqlite.py` para gerar o banco local.
2. Integre o frontend `sne-safe-cloud.html` com o backend Flask local.
3. Adicione rotas no Flask para cada entidade do banco (EPIs, estoque, solicitações, verificações, ideias, mensagens, incidentes).
4. Se for colocar em produção, migre de SQLite para PostgreSQL usando o `schema.sql`.
