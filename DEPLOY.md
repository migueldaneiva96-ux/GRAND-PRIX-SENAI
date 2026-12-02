# SNE safe — Guia de Deploy Completo

Este guia te mostra como colocar o backend e o banco de dados no ar para que **PC e celular compartilhem a mesma conta**.

## O que vai ser feito

1. Hospedar o backend Flask no **Render** (gratuito)
2. Criar um banco **PostgreSQL** no Render (gratuito)
3. Conectar o frontend (já no GitHub Pages) a esse backend
4. Assim, login no PC = login no celular (mesmo banco)

---

## Passo 1: Subir o código para o GitHub

Se você ainda não subiu os arquivos do backend para o repositório do GitHub Pages, faça isso agora.

No seu repositório do GitHub, adicione estes arquivos (já criados por mim):

```
backend_completo.py
requirements.txt
render.yaml
.env.example
configurar_frontend.py
DEPLOY.md
```

E mantenha o seu frontend:

```
sne-safe-cloud.html
```

Faça o commit e push:

```bash
git add .
git commit -m "Adiciona backend completo e configuração do Render"
git push origin main
```

---

## Passo 2: Criar conta no Render

1. Acesse [https://render.com](https://render.com)
2. Cadastre-se com a sua conta do GitHub
3. Autorize o Render a acessar seus repositórios

---

## Passo 3: Criar o serviço backend no Render

1. No painel do Render, clique em **"New +" → "Web Service"**
2. Selecione o seu repositório do GitHub (o do SNE safe)
3. Configure da seguinte forma:
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn backend_completo:app`
   - **Instance Type**: Free

4. Clique em **"Advanced"** e adicione a variável:
   - `SECRET_KEY` = qualquer frase secreta (ex: `minha-chave-secreta-sne-2026`)

5. Clique em **"Create Web Service"**

O Render vai começar a fazer o build. Aguarde alguns minutos.

---

## Passo 4: Criar o banco de dados no Render

1. No painel do Render, clique em **"New +" → "Database" → "PostgreSQL"**
2. Nome: `sne-safe-db`
3. Plano: **Free**
4. Região: escolha a mais próxima (ex: Frankfurt ou Ohio)
5. Clique em **"Create Database"**

Aguarde o banco ficar online. O Render vai gerar uma `Internal Database URL` (algo como `postgresql://...`).

---

## Passo 5: Conectar o banco ao backend

1. Volte no seu **Web Service** (o backend Flask)
2. Clique na aba **"Environment"**
3. Adicione a variável:
   - `DATABASE_URL` = cole a Internal Database URL do PostgreSQL

4. Salve. O Render vai reiniciar o serviço automaticamente.

---

## Passo 6: Pegar a URL pública do backend

No seu Web Service do Render, você verá algo como:

```
https://sne-safe-backend.onrender.com
```

Anote essa URL. Você vai precisar dela no próximo passo.

---

## Passo 7: Configurar o frontend para usar o backend

No seu computador, na pasta do projeto, rode:

```bash
python configurar_frontend.py https://seu-backend.onrender.com
```

Substitua `https://seu-backend.onrender.com` pela URL real do seu serviço no Render.

Isso vai alterar a linha:

```javascript
const API_URL = 'https://seu-backend.onrender.com';
```

dentro do `sne-safe-cloud.html`.

---

## Passo 8: Subir a alteração do frontend para o GitHub Pages

```bash
git add sne-safe-cloud.html
git commit -m "Configura API_URL para backend no Render"
git push origin main
```

O GitHub Pages vai atualizar automaticamente em até 1-2 minutos.

---

## Passo 9: Testar no PC e no celular

1. Abra o site no PC: `https://seu-usuario.github.io/seu-repo/`
2. Cadastre uma conta (ex: `joao@obra.com`, senha `123456`)
3. Abra o mesmo site no celular (mesmo endereço)
4. Faça login com a mesma conta

Se tudo estiver certo, seus dados (perfil, EPIs, checklists, verificações) vão aparecer nos dois dispositivos.

---

## Usuários de teste já criados no banco

O backend já vem com estes usuários prontos (senha: `123456`):

| E-mail | Tipo |
|--------|------|
| joao@obra.com | Trabalhador |
| maria@obra.com | Trabalhador |
| carlos@obra.com | Almoxarife |
| ana@obra.com | Trabalhador |
| roberto@obra.com | Almoxarife |

---

## Estrutura final do repositório

```
TRABALHO SENAI GRAND PRIX/
├── sne-safe-cloud.html          # Frontend (GitHub Pages)
├── backend_completo.py          # Backend Flask (Render)
├── requirements.txt             # Dependências Python
├── render.yaml                  # Configuração do Render
├── .env.example                 # Exemplo de variáveis de ambiente
├── configurar_frontend.py       # Script para ajustar API_URL
└── DEPLOY.md                    # Este arquivo
```

---

## Solução de problemas

**Erro de CORS no navegador?**
O backend já inclui `flask-cors` com `supports_credentials=True`, então requisições do GitHub Pages para o Render devem funcionar.

**Banco não conecta?**
Verifique se a variável `DATABASE_URL` está configurada no Render (Passo 5).

**Login não funciona?**
Confirme que a `API_URL` no HTML está correta e aponta para o HTTPS do Render.

**Quer rodar localmente para testar?**
```bash
pip install -r requirements.txt
python backend_completo.py
```
O servidor vai rodar em `http://localhost:5000`. Para usar localmente, configure o HTML para `http://localhost:5000` (apenas funciona no mesmo PC).
