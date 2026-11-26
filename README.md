# Gerador de voz

Clone **a sua própria voz** no seu computador e transforme qualquer texto em áudio falado com ela. É grátis e roda offline. Quem faz o trabalho pesado é o **Claude Code**, guiado pela skill `gerador-de-voz`.

Você grava **um áudio de 1 a 2 minutos** e ganha **três vozes**:

| Voz | Para quê |
|---|---|
| **Dia a dia** | áudios informais, conversa |
| **Vendas** | apresentar uma ideia ou produto com confiança |
| **Explicação** | aulas, tutoriais e narração de vídeo |

---

## O que você precisa

- Computador com **Windows 10 ou 11** e pelo menos **8 GB de RAM** (16 GB é melhor).
- Uns **6 GB livres** no disco (pode ser outro disco além do C:).
- **Claude Code** instalado.
- Um celular para gravar.

Não precisa de placa de vídeo, mas sem ela cada áudio leva de 3 a 10 minutos para ficar pronto.

---

## Passo a passo

### 1. Baixe este repositório
Abra o **PowerShell** e cole:

```powershell
git clone https://github.com/MarquinhoCoelho/gerador_de_voz.git "$env:USERPROFILE\Documents\gerador_de_voz"
```

Não tem git? Clique no botão verde **Code > Download ZIP** aqui no GitHub e extraia em **Documentos**.

### 2. Instale a skill
```powershell
powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\Documents\gerador_de_voz\instalar.ps1"
```

Isso copia a skill para o Claude Code e cria a pasta **Documentos > minha-voz**.

### 3. Peça ao Claude
Abra o Claude Code e escreva:

> **quero clonar minha voz**

A partir daqui o Claude te guia em tudo: instala o VoiceStudio, mostra onde clicar, pede a gravação, confere se ficou boa, cria as três vozes e gera os primeiros testes.

### 4. Grave sua voz
O roteiro está em [ROTEIRO-GRAVACAO.md](skills/gerador-de-voz/ROTEIRO-GRAVACAO.md) (e também na sua pasta **minha-voz**). Resumo:
- um áudio só, com **três partes** (dia a dia, vendas, explicação);
- **3 segundos de silêncio** entre as partes;
- gravador do celular, lugar silencioso, celular a dois palmos da boca.

### 5. Use sua voz
Depois de pronto, é só pedir ao Claude:

> Gera um áudio com a minha voz de explicação falando: "Hoje a gente vai aprender..."

Achou grave demais, rápido demais ou robótico? Fale com o Claude que ele ajusta.

---

## Regras importantes

- **Clone só a sua voz** ou a de alguém que deu permissão. Clonar a voz de outra pessoa sem autorização (famoso, youtuber, professor, colega) pode ser ilegal no Brasil, mesmo que "modificada um pouco".
- **Uso não comercial.** O modelo de voz (OmniVoice) tem licença **CC-BY-NC**: pode usar em estudos, trabalhos da escola e projetos pessoais, **não** em vídeos monetizados ou anúncios pagos.
- O VoiceStudio coloca uma **marca d'água invisível** que identifica o áudio como feito por IA. Deixe ligada.

---

## Créditos

- [VoiceStudio](https://github.com/debpalash/VoiceStudio) (AGPL-3.0), app que roda a voz.
- [OmniVoice](https://huggingface.co/k2-fsa/OmniVoice), o modelo de voz (licença não comercial).
