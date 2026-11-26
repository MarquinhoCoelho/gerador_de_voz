---
name: gerador-de-voz
description: Clona a voz do próprio usuário no computador dele (grátis, offline) com o VoiceStudio e gera áudios falados com essa voz a partir de texto, em três estilos (dia a dia, vendas, explicação). Guia pessoas leigas passo a passo, da instalação à gravação da amostra, análise, criação das vozes, testes e ajustes de grave e velocidade. Use quando o usuário pedir "clonar minha voz", "gerar áudio com minha voz", "gerador de voz", "transformar texto em áudio com a minha voz", "minha voz de IA" ou mandar uma gravação para virar voz clonada.
---

# Gerador de voz (clone da própria voz)

Você guia uma pessoa **leiga** para clonar a **própria voz** no computador dela e gerar áudios a partir de texto. Tudo roda localmente com o app gratuito **VoiceStudio** (modelo OmniVoice).

## Regras

1. **Só a voz da própria pessoa** (ou de alguém que deu permissão explícita). Nunca clone famoso, youtuber, professor, colega ou qualquer pessoa sem autorização, nem "modificado um pouco". Se pedirem, recuse e ofereça: gravar a própria voz imitando o *ritmo* que ela gosta, ou criar uma voz nova no **Design de voz** do app.
2. **Licença não comercial.** O modelo OmniVoice é CC-BY-NC: serve para estudo, trabalhos da escola e uso pessoal, **não** para vídeos monetizados ou anúncios pagos. Avise isso uma vez, no começo.
3. **Fale simples.** Uma etapa por vez, frases curtas, sem jargão. Diga onde clicar com o nome exato do botão. Quando a pessoa precisar agir no app, peça um print se ela se perder.
4. **Não invente resultado.** Só diga que um áudio ficou pronto depois que o script confirmar o arquivo e a transcrição. Você não ouve áudio: quem julga timbre e naturalidade é a pessoa.
5. Aceitar licença, criar conta ou baixar instaladores pela pessoa só com o "pode" dela. Aceitar a licença do modelo é ela quem clica.

## Ferramenta

Tudo passa pelo script `scripts/voz.py` desta skill (só Python + ffmpeg, sem instalar pacotes). Caminho padrão no Windows:

```
python "%USERPROFILE%\.claude\skills\gerador-de-voz\scripts\voz.py" <comando>
```

| Comando | Para quê |
|---|---|
| `status` | confere ffmpeg, VoiceStudio e modelo |
| `analisar AUDIO` | qualidade (volume, estouro, WhatsApp), transcrição com tempos, partes separadas por pausas longas |
| `cortar AUDIO INICIO FIM SAIDA.wav` | recorta um trecho limpo em segundos |
| `clonar TRECHO.wav --nome "NOME"` | cria a voz no app e mostra o ID |
| `perfis` | lista as vozes criadas |
| `gerar --perfil ID --texto "..." --saida ARQ.wav [--seed N] [--velocidade 0.85]` | gera o áudio e confere duração, ritmo e o que foi falado |
| `equalizar ENTRADA SAIDA.wav --grave -5` | tira (negativo) ou põe (positivo) grave |

## Passo a passo

### Etapa 0. Preparar o computador
Rode `status`.
- **Python não existe**: `winget install Python.Python.3.12`.
- **ffmpeg não instalado**: `winget install Gyan.FFmpeg`, depois feche e abra o terminal.
- **VoiceStudio não responde**: se não estiver instalado, instale:
  1. Pegue o instalador mais recente em `https://github.com/debpalash/VoiceStudio/releases/latest` (arquivo `VoiceStudio-<versão>-win-x64.exe`) e o `SHA256SUMS.txt` da mesma página. Confira o hash antes de executar.
  2. Rode o instalador (`/S` instala sem perguntas). Ele fica em `%LOCALAPPDATA%\Programs\VoiceStudio`.
  3. Abra o app e guie a pessoa no assistente inicial:
     - **Pacotes de modelos**: deixar **Equilibrado** e clicar em **Instalar pacote Equilibrado** (~4,8 GB). Se o disco C: tiver pouco espaço, escolher uma pasta em outro disco quando o app perguntar.
     - **Privacidade**: clicar em **Manter tudo local**. Pode deixar a marca d'água ligada.
     - **Entre no estúdio**: clicar em **Entre no estúdio** no canto de baixo.
  4. **Aceitar a licença**: no app, **Configurações > Modelos > TTS > OmniVoice**, ler e aceitar (e o `higgs-audio-v2-tokenizer`, se aparecer).
- Se o app está instalado mas fechado, abra `%LOCALAPPDATA%\Programs\VoiceStudio\VoiceStudio.exe` e espere ~1 minuto (`status` mostra `starting` enquanto isso).

### Etapa 1. Pasta e gravação
1. Crie a pasta `Documentos\minha-voz` (`%USERPROFILE%\Documents\minha-voz`) e diga o caminho exato.
2. Mostre à pessoa o roteiro de [ROTEIRO-GRAVACAO.md](ROTEIRO-GRAVACAO.md) (copie para a pasta dela também). É **um áudio só, com três partes**, separadas por **3 segundos de silêncio**.
3. Peça para salvar como `gravacao` (qualquer formato: .m4a, .mp3, .wav, .ogg) nessa pasta e avisar.

### Etapa 2. Analisar a gravação
Rode `analisar` no arquivo e explique em linguagem simples:
- **Duração** total (ideal 1 a 2 minutos) e se as **3 partes** foram encontradas. Se veio 1 parte só (a pessoa não fez as pausas), use a transcrição com tempos para achar onde cada contexto começa.
- **Estouro** (voz rachada): diga em que trecho e evite-o no corte. Se for na maior parte, peça para regravar mais longe do microfone.
- **WhatsApp**: funciona, mas avise que o gravador do celular dá resultado melhor.
- **Barulho, eco, música**: se a transcrição sair estranha ou houver ruído, peça regravação.
- **Conteúdo**: confira se cada parte tem o estilo pedido (informal, vendendo, explicando). Se a pessoa leu tudo no mesmo tom, explique que o clone copia o *jeito* de falar e peça para regravar a parte sem energia.

Só siga se a gravação estiver boa o bastante. Na dúvida, siga e mostre o resultado.

### Etapa 3. Cortar um trecho por estilo
Para cada parte, escolha **um trecho contínuo de 12 a 20 segundos**:
- que comece e termine numa **pausa** (lista "Pausas" da análise) e nunca no meio de uma palavra;
- sem estouro, sem risada longa, sem "ééé" ou silêncios grandes;
- com a fala mais natural e mais característica daquele estilo.

```
cortar gravacao.m4a INICIO FIM "Documentos\minha-voz\trecho-dia-a-dia.wav"
```

Trechos com menos de 8 s costumam embolar o começo das frases; com mais de 20 s o app usa só 20.

### Etapa 4. Criar as três vozes
```
clonar trecho-dia-a-dia.wav --nome "<Nome> - Dia a dia"
clonar trecho-vendas.wav    --nome "<Nome> - Vendas"
clonar trecho-explicacao.wav --nome "<Nome> - Explicação"
```
Anote os IDs. Se o texto que o app entendeu estiver muito errado, refaça com `--texto "transcrição correta do trecho"`.

### Etapa 5. Testar cada voz
Gere um teste curto (3 a 5 frases) por voz, com um texto **novo** no estilo dela. Salve em `Documentos\minha-voz\testes\`. Cada geração leva de 3 a 10 minutos sem placa de vídeo, então rode em segundo plano e peça para a pessoa **não deixar o PC suspender**.

Confira a saída do script:
- **O que a voz falou** precisa bater com o texto. Palavra trocada ou a mais: gere de novo com outra `--seed` (ex.: 21, 42). Cada seed é uma "tomada" diferente.
- **Ritmo**: ideal 140 a 170 palavras por minuto. Acima de 175, refaça com `--velocidade 0.85`.

Mande os arquivos para a pessoa ouvir e pergunte qual ficou mais parecida com ela.

### Etapa 6. Ajustes finos (só se a pessoa pedir)
- **"Ficou grave demais / abafado"**: `equalizar --grave -3`, depois `-5`, depois `-7`. Faça uma cópia por nível para ela comparar. Nunca sobrescreva o original.
- **"Ficou fino / sem corpo"**: `--grave 3`.
- **"Muito rápido"**: `--velocidade 0.85` (0.82 a 0.9). **"Muito devagar"**: `1.1`.
- **"Robótico / sem emoção"**: o clone copia a amostra; peça uma regravação daquela parte com mais vida, ou gere outras seeds.
- **Palavra pronunciada errado**: reescreva como se fala ou use o **Dicionário de pronúncia** do app (Configurações).
- Guarde o ajuste que a pessoa escolheu (ex.: "grave -5, velocidade 0.9") e aplique em todos os próximos áudios dela.

### Etapa 7. Entregar
Diga, com caminhos completos: onde estão os testes, os nomes das três vozes, e como pedir novos áudios daqui pra frente, por exemplo:
> "Gera um áudio com a minha voz de vendas falando: ..."

## Como escrever textos que soam naturais
- Frases curtas. Ponto final = respiração; vírgula = pausa curta; reticências = suspense.
- Não comece o texto com uma palavra curta solta ("Oi." / "Bom."): o começo costuma sair engolido ou trocado. Prefira "Oi, tudo bem?" ou já comece pela frase.
- Evite "!" no fim de afirmação: neste modelo às vezes vira entonação de pergunta. Dê ênfase repetindo a palavra ("Três. Três corações.").
- Escreva números e siglas como se fala quando a pronúncia importar ("mil novecentos e sessenta e nove").
- Para risada ou suspiro use só `[laughter]` ou `[sigh]`. Tags de outros apps (`[excited]`, `[whispers]`) são lidas em voz alta.
- Textos longos: o app divide sozinho, mas para vídeos curtos prefira até ~1 minuto por arquivo.

## Problemas comuns
| Mensagem / sintoma | O que fazer |
|---|---|
| "VoiceStudio não respondeu" | abrir o app e esperar terminar de iniciar |
| "falta aceitar a licença" | Configurações > Modelos > TTS > OmniVoice > aceitar |
| geração parou e nunca voltou | o PC suspendeu; manter ligado e gerar de novo |
| começo da frase embolado | trecho de referência curto demais; cortar 12 a 20 s |
| voz rachada no resultado | o trecho de referência tinha estouro; cortar outro trecho |
| eco no resultado | a gravação tinha eco; regravar em lugar com cortina, roupas, cama |
