# TubeText

Link do YouTube → áudio → transcrição em `.txt` e `.docx`, usando a API **gratuita** do Groq (modelo Whisper).

## Como funciona

1. **yt-dlp** baixa só o áudio do vídeo.
2. **ffmpeg** (vem junto pelo pacote `imageio-ffmpeg`, sem instalar nada no Windows) converte para MP3 leve e divide em partes de 30 min (o plano gratuito aceita até 25 MB por arquivo).
3. **API do Groq** (`whisper-large-v3-turbo`) transcreve cada parte.
4. **python-docx** gera o documento Word, e também é salvo um `.txt`.

## Passo a passo (Windows)

### 1. Instale o Python
- Python 3.10+: https://www.python.org/downloads/ (marque "Add Python to PATH").
- Não precisa instalar o ffmpeg: ele vem dentro do pacote `imageio-ffmpeg` no passo 3.

### 2. Crie a chave gratuita do Groq
1. Acesse https://console.groq.com e entre com sua conta Google ou GitHub.
2. Vá em **API Keys** → **Create API Key** e copie a chave (`gsk_...`).

### 3. Prepare o projeto
```powershell
cd C:\Users\jeferson\Documents\code\TubeText
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```
Abra o `.env` e cole sua chave: `GROQ_API_KEY=gsk_...`

> Se o PowerShell bloquear o `Activate.ps1`, rode uma vez:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 4. Rode
```powershell
python transcrever.py "https://www.youtube.com/watch?v=XXXXXXXXXXX"
```
Para forçar o idioma (melhora a precisão):
```powershell
python transcrever.py "https://youtu.be/XXXXXXXXXXX" --idioma pt
```
Os arquivos aparecem na pasta `transcricoes/`.

### Instagram (e outros sites que pedem login)
Funciona com Instagram, TikTok, X, Facebook e outros sites. O Instagram costuma bloquear downloads sem login, mesmo de vídeos públicos. Nesse caso, entre no Instagram pelo **Firefox** e rode:
```powershell
.venv\Scripts\python transcrever.py "https://www.instagram.com/reel/XXXX/" --navegador firefox
```
No Chrome e no Edge isso não funciona, porque eles criptografam os cookies. Para esses navegadores, instale a extensão **"Get cookies.txt LOCALLY"**, exporte os cookies do instagram.com e use `--cookies cookies.txt`. Não compartilhe esse arquivo com ninguém: ele dá acesso à sua conta.

## Problemas comuns
- **Erro 429 (rate limit)**: o plano gratuito tem um limite de segundos de áudio por hora e por dia. Espere um pouco e rode de novo.
- **Erro ao baixar o vídeo**: atualize o yt-dlp com `pip install -U yt-dlp` (o YouTube muda com frequência).
