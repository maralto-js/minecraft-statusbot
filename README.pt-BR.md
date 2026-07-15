# Minecraft StatusBot

[![English](https://img.shields.io/badge/lang-English-6e7681?style=for-the-badge)](README.md)
[![Português](https://img.shields.io/badge/lang-Portugu%C3%AAs-2ea44f?style=for-the-badge)](README.pt-BR.md)

Bot de Discord self-hosted que publica um embed de status do seu servidor de Minecraft, atualizado ao vivo — totalmente configurável por slash commands, sem precisar editar código.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![discord.py](https://img.shields.io/badge/discord.py-2.3+-5865F2?logo=discord&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

---

## Funcionalidades

- Embed auto-atualizável (a cada 30s) com status do servidor, players online, versão e ping
- Lista os jogadores online dentro do embed
- Atualiza nomes de canais de voz com a contagem de players e o status online/offline
- Botões de link abaixo do embed (site, convite do Discord, etc.)
- Suporte a thumbnail e imagem de banner
- Ciente de proxy: consulta o servidor backend direto para um ping interno preciso
- IP de exibição customizado — mostre um endereço diferente do usado na consulta
- Tudo configurável por slash commands `/` — sem editar arquivo depois do setup
- Salva todas as configurações automaticamente no `config.yml`

---

## Preview

> Estado online — cor, título, descrição, botões e imagens são todos customizáveis.

```
⛵  SEU SERVIDOR   ·   🟢 ONLINE
O servidor está no ar. Conecte e comece a jogar!

👥 Players      📡 Ping      🗺 Versão
  8 / 30         12 ms        1.21.1

🌐 IP de Conexão
  play.seuservidor.com

⚔ Online agora
  Player1  ·  Player2  ·  Player3

[ ▶ Como Jogar ]  [ 💬 Discord ]
```

---

## Requisitos

- Python 3.10 ou superior
- Um token de bot do Discord ([discord.com/developers](https://discord.com/developers/applications))

---

## Instalação

**1. Clone o repositório**
```bash
git clone https://github.com/maralto-js/minecraft-statusbot.git
cd minecraft-statusbot
```

**2. Instale as dependências**
```bash
pip install -r requirements.txt
```

**3. Crie seu arquivo de config**
```bash
cp config.example.yml config.yml
```
Abra o `config.yml` e defina no mínimo:
- `bot_token` — o token do seu bot do Discord
- `minecraft_server` — o endereço do seu servidor (IP ou domínio)
- `status_channel_id` — ID do canal de texto onde vai o embed

> **Dica:** você pode deixar o `status_channel_id` como `0` e usar `/setstatus` no Discord depois que o bot estiver rodando.

**4. Convide o bot**

No Discord Developer Portal, vá em **OAuth2 → URL Generator**, selecione os scopes `bot` + `applications.commands`, e habilite estas permissões:
- View Channels
- Manage Channels *(para renomear canais de voz)*
- Send Messages
- Manage Messages
- Read Message History
- Embed Links

**5. Execute**
```bash
python bot.py
```

---

## Slash Commands

Todos os comandos exigem a permissão **Gerenciar Servidor**.

| Comando | Descrição |
|---|---|
| `/setstatus [canal]` | Define o canal de texto do embed de status |
| `/setip <endereço>` | Muda o endereço do servidor de Minecraft (IP ou domínio) |
| `/setdisplayip [texto]` | Define um texto customizado para o campo de IP no embed |
| `/setbackend [endereço]` | Define o endereço backend para ping real (ignora o proxy) |
| `/setplayerschannel <canal>` | Define o canal de voz com a contagem de players ao vivo |
| `/setstatuschannel <canal>` | Define o canal de voz com o status online/offline |
| `/setthumbnail [url]` | Define a imagem pequena no canto superior direito do embed |
| `/setbanner [url]` | Define a imagem grande na parte de baixo do embed |
| `/settext <online\|offline> <título> <descrição>` | Edita o título e a descrição do embed |
| `/setinterval <segundos>` | Muda o intervalo de atualização (mínimo 30s) |
| `/update` | Força uma atualização imediata do embed |
| `/config` | Mostra a configuração atual |

---

## Hospedagem grátis (24/7)

Você não precisa deixar o PC ligado. Faça deploy de graça com:

| Serviço | Observações | Link |
|---|---|---|
| **Discloud** | Feito para bots de Discord, tier grátis, servidores no Brasil | [discloud.com](https://discloud.com) |
| **Render** | 750 horas grátis/mês, use o tipo background worker | [render.com](https://render.com) |
| **Oracle Cloud** | VM ARM sempre gratuita, mais recursos | [cloud.oracle.com](https://cloud.oracle.com) |

### Deploy no Discloud
1. Preencha seu `config.yml`
2. Zipe: `bot.py`, `config.yml`, `requirements.txt`, `discloud.config`
3. Suba o `.zip` no servidor do Discloud no Discord com `/app upload`

---

## Referência de configuração

Todas as opções estão documentadas no [`config.example.yml`](config.example.yml).

Principais opções:

| Chave | Descrição |
|---|---|
| `minecraft_server` | Endereço usado para consultar o status |
| `display_ip` | Texto mostrado no campo de IP (pode ser diferente do `minecraft_server`) |
| `backend_server` | Endereço backend direto para ping real (opcional) |
| `show_proxy_ping` | Mostra o ping do proxy mesmo sem backend (padrão: `false`) |
| `online_color` / `offline_color` | Cor hex para cada estado do embed |
| `voice_online_players` | Formato do nome do canal de voz, aceita `{count}` e `{max}` |

---

## Licença

MIT — livre para usar, modificar e distribuir.
