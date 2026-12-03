# IA em Foco – bot autónomo de curadoria + afiliados (custo 0 €)

Bot em Python que, de 6 em 6 horas, corre no **GitHub Actions**:
lê feeds RSS de IA → escolhe uma notícia nova → pede a um LLM um post em pt-PT →
insere links de afiliado nas palavras-chave → publica no **Telegram** e num **blog estático (GitHub Pages)** →
grava o estado (`state.json`) para nunca repetir artigos → faz commit sozinho.

> **Aviso honesto:** isto automatiza a *produção e publicação*. **Não garante rendimento.**
> Dinheiro só aparece com audiência (visitas ao blog, subscritores do canal) e compras através dos teus links.
> Na Amazon Associates, a conta é encerrada se não houver **3 vendas qualificadas em 180 dias**.
> Um canal novo sem audiência rende 0 €. Conta com semanas/meses de crescimento (e divulgação tua) antes de ver resultados.

## Arquitetura

```mermaid
flowchart LR
  C[Cron GitHub Actions 0 */6 * * *] --> M[main.py]
  R[Feeds RSS<br/>feeds.json] --> M
  M -->|prompt| L{LLM<br/>xAI → Gemini → Groq → sem LLM}
  L --> M
  A[affiliates.json + secrets] --> M
  M --> T[Telegram Bot API<br/>sendMessage HTML]
  M --> D[docs/ index + artigos + feed.xml + sitemap.xml]
  M --> S[state.json<br/>hashes anti-duplicados]
  D & S --> G[git commit + push]
  G --> P[GitHub Pages<br/>branch main /docs]
```

| Peça | Serviço | Custo |
|---|---|---|
| Execução agendada | GitHub Actions (repo público: minutos gratuitos) | 0 € |
| Blog | GitHub Pages (`/docs`) | 0 € |
| Distribuição | Telegram Bot API | 0 € |
| LLM | Gemini free tier / Groq free tier (xAI **não** é gratuita, ver abaixo) | 0 € (com Gemini/Groq) |
| Monetização | Amazon Associates + programas de afiliados de SaaS (sem custo de entrada) | 0 € |

### Ficheiros

- `main.py` – todo o bot (RSS, LLM, afiliados, Telegram, site, anti-duplicados).
- `feeds.json` – nicho, feeds, filtros, nº de posts por execução, dados do site. **Para mudar de nicho:** troca `niche`, `audience`, `site` e a lista `feeds` (ou define a variável `NICHE`).
- `affiliates.json` – dicionário palavra-chave → link. Três tipos de regra: `amazon_search` (usa `AMAZON_TAG`), `url_env` (link vindo de um secret) e `url` (link fixo). Regras sem link/tag são ignoradas: o bot nunca inventa links.
- `state.json` – hashes dos links já publicados + índice de posts (é atualizado pelo bot).
- `docs/` – site gerado (`index.html`, `posts/*.html`, `feed.xml`, `sitemap.xml`, `robots.txt`).
- `.github/workflows/autonomous.yml` – agendamento e commit automático.

### Ordem dos LLMs e fallback

`LLM_ORDER` (por omissão `xai,gemini,groq`): usa-se o primeiro fornecedor **com chave definida**; se falhar, passa ao seguinte; se todos falharem (ou não houver chaves), gera um **resumo simples sem LLM** (o texto fica na língua da fonte, normalmente inglês) – o bot nunca falha por causa do LLM.

- **xAI Grok** – `https://api.x.ai/v1/chat/completions`, modelo por `XAI_MODEL` (por omissão `grok-4.7`). **Atenção:** a API do Grok é paga por tokens (precisa de créditos pré-pagos em console.x.ai); não encontrei créditos gratuitos mensais. Se quiseres 0 € a sério, **não definas `XAI_API_KEY`**.
- **Google Gemini (gratuito)** – chave em aistudio.google.com; modelo por `GEMINI_MODEL` (por omissão `gemini-3.5-flash-lite`, que tem free tier). Os limites do free tier mudam; no free tier a Google pode usar os dados enviados para melhorar os produtos (aqui só enviamos texto público de RSS).
- **Groq (gratuito)** – chave em console.groq.com; modelo por `GROQ_MODEL` (por omissão `llama-3.3-70b-versatile`). Se o modelo for descontinuado, muda a variável.

## Configuração única (~15 minutos)

### 1. Bot do Telegram (3 min)
1. No Telegram, abre o **@BotFather** → envia `/newbot` → escolhe um nome e um username (acaba em `bot`).
2. Copia o **token** que ele devolve (algo como `123456:ABC...`). É o `TELEGRAM_BOT_TOKEN`. Não o partilhes com ninguém.

### 2. Canal do Telegram (3 min)
1. Cria um **canal** (novo → Canal). Para o mais simples, torna-o **público** e escolhe um link `t.me/oteucanal`.
2. Abre o canal → Administradores → **Adicionar administrador** → procura o teu bot → dá-lhe permissão de **publicar mensagens**.
3. Obtém o `TELEGRAM_CHAT_ID`:
   - **Canal público:** é `@oteucanal` (com o @).
   - **Canal privado:** publica uma mensagem qualquer no canal e abre no browser `https://api.telegram.org/bot<O_TEU_TOKEN>/getUpdates`; procura `"chat":{"id":-100…` – esse número negativo (com o `-100`) é o chat id.

### 3. Repositório GitHub (4 min)
1. Em github.com → **New repository** → nome, ex. `radar-ia` → **Public** → Create.
2. Carrega todos os ficheiros desta pasta (**Add file → Upload files**; arrasta também a pasta `.github`, `docs`, etc. – se o browser não deixar carregar pastas ocultas, cria o ficheiro `.github/workflows/autonomous.yml` com **Add file → Create new file** e cola o conteúdo). Faz **Commit**.
3. **Settings → Actions → General → Workflow permissions → Read and write permissions** → Save.
4. **Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch `main` e pasta `/docs`** → Save. O site fica em `https://O_TEU_USER.github.io/NOME_DO_REPO/`.

### 4. Chaves e secrets (3 min)
**Settings → Secrets and variables → Actions → New repository secret**, um de cada:

| Secret | Obrigatório? | Valor |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | para Telegram | token do BotFather |
| `TELEGRAM_CHAT_ID` | para Telegram | `@oteucanal` ou `-100…` |
| `GEMINI_API_KEY` | recomendado (grátis) | aistudio.google.com → *Get API key* |
| `GROQ_API_KEY` | opcional (grátis) | console.groq.com → API Keys |
| `XAI_API_KEY` | opcional (**pago**) | console.x.ai → API Keys |
| `AMAZON_TAG` | para ganhar com a Amazon | o teu ID de afiliado (ex. `oteuid-21`) |
| `AFF_NOTION_URL`, `AFF_CANVA_URL`, `AFF_ELEVENLABS_URL`, `AFF_JASPER_URL`, `AFF_GRAMMARLY_URL`, `AFF_HOSTINGER_URL`, `AFF_ZAPIER_URL` | opcionais | o teu link de afiliado de cada programa (só se te aceitarem no programa) |

Sem chave de LLM o bot funciona na mesma (resumo simples). Sem Telegram, só publica no blog.
Opcional – **Variables** (separador ao lado de Secrets): `SITE_URL` (se usares domínio próprio), `XAI_MODEL`, `GEMINI_MODEL`, `GROQ_MODEL`, `LLM_ORDER`.

### 5. Afiliados (o que precisas de fazer tu)
- **Amazon:** inscreve-te em **afiliados.amazon.es** (Programa de Afiliados da Amazon, "Associados"). Pedem-te o site/canal onde vais pôr os links: indica o URL do blog **e** o canal do Telegram (confirma nas regras do programa que todos os locais onde usas links estão declarados). O ID de afiliado aparece no topo da consola. Lembra-te: 3 vendas em 180 dias.
- **SaaS (Notion, Canva, etc.):** cada empresa tem o seu programa de afiliados (procura "NOME affiliate program"). Verifica que existe e que te aceitam; depois cola o teu link no secret correspondente. Podes adicionar outros em `affiliates.json`.
- O blog e o Telegram já incluem aviso de afiliado. Mantém-no (é exigido pelos programas e pela lei).

### 6. Ligar o interruptor (1 min)
Separador **Actions** → *autonomous* → **Run workflow** (se aparecer botão para ativar workflows, ativa). Vê o log: deves ver `[post] …` e uma mensagem no canal. A partir daí corre sozinho às 00:00, 06:00, 12:00 e 18:00 UTC.

## Manter o sistema vivo
- O GitHub **desativa workflows agendados em repositórios públicos sem atividade durante 60 dias**. O bot grava a data da última execução em `state.json` (muda 1×/dia), por isso faz sempre pelo menos um commit diário e deve manter o repo ativo. Se mesmo assim a tab Actions mostrar o workflow desativado, clica **Enable workflow**.
- O push feito pelo `GITHUB_TOKEN` pode não acionar automaticamente o build do Pages; por isso o workflow pede o build à API no último passo (passo opcional, não falha o run). Se o site não atualizar, olha para **Actions → pages build and deployment**. Não consegui testar isto contra um repositório real.
- Cron do GitHub pode atrasar minutos/horas em picos – é normal.

## Testar localmente (sem chaves)
```bash
pip install -r requirements.txt
python main.py --dry-run --root /tmp/teste   # sem LLM, sem Telegram; grava em /tmp/teste
```
Usa sempre `--root` para testes, senão o `state.json` real fica marcado como publicado.
`--limit N` publica até N posts nessa execução.

## Notas e limitações
- Cada post resume/reescreve uma notícia e liga à fonte. Não copies artigos inteiros; respeita os termos dos sites. Revê de vez em quando o que o bot publica: um LLM pode errar ou tornar-se demasiado promocional, e o bot não faz verificação factual.
- O conteúdo das notícias é tratado como dados (não instruções) no prompt, e todo o HTML é escapado; só os links do teu `affiliates.json` e a fonte entram como ligações.
- Filtros: `include_keywords` / `exclude_keywords` em `feeds.json` (já exclui alguns temas sensíveis).
- Telegram: mensagens HTML escapadas e limitadas a 4096 caracteres; a ligação para o artigo pode demorar ~1 min a ficar ativa até o Pages publicar.
- Resultados dependem de audiência. Sugestão (manual, fora do bot): divulga o canal e o blog onde o teu público está.
