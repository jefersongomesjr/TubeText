import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import truststore

truststore.inject_into_ssl()

import imageio_ffmpeg
import yt_dlp
from docx import Document
from dotenv import load_dotenv
from groq import Groq

MODELO = "whisper-large-v3-turbo"
DURACAO_PARTE_SEG = 1800
PASTA_SAIDA = Path("transcricoes")


def baixar_audio(url: str, pasta: Path, navegador: str | None,
                 cookies: str | None) -> tuple[Path, str]:
    print("1/4 Baixando o áudio do vídeo...")
    opcoes = {
        "format": "bestaudio/best",
        "outtmpl": str(pasta / "original.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
    }
    if navegador:
        opcoes["cookiesfrombrowser"] = (navegador,)
    if cookies:
        opcoes["cookiefile"] = cookies
    with yt_dlp.YoutubeDL(opcoes) as ydl:
        info = ydl.extract_info(url, download=True)
        arquivo = Path(ydl.prepare_filename(info))
    return arquivo, info.get("title", info["id"])


def converter_e_dividir(arquivo: Path, pasta: Path) -> list[Path]:
    print("2/4 Convertendo o áudio para MP3...")
    padrao = pasta / "parte_%03d.mp3"
    subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(arquivo),
         "-vn", "-ac", "1", "-ar", "16000", "-b:a", "32k",
         "-f", "segment", "-segment_time", str(DURACAO_PARTE_SEG),
         "-reset_timestamps", "1", str(padrao)],
        check=True,
    )
    return sorted(pasta.glob("parte_*.mp3"))


def transcrever(partes: list[Path], idioma: str | None) -> str:
    cliente = Groq(api_key=os.environ["GROQ_API_KEY"])
    textos = []
    for i, parte in enumerate(partes, 1):
        print(f"3/4 Transcrevendo parte {i}/{len(partes)}...")
        with open(parte, "rb") as f:
            resposta = cliente.audio.transcriptions.create(
                file=(parte.name, f.read()),
                model=MODELO,
                language=idioma,
                temperature=0.0,
            )
        textos.append(resposta.text.strip())
    return "\n\n".join(textos)


def salvar_documentos(titulo: str, url: str, texto: str) -> tuple[Path, Path]:
    print("4/4 Gerando os documentos...")
    PASTA_SAIDA.mkdir(exist_ok=True)
    nome = re.sub(r'[\\/:*?"<>|]', "", titulo).strip()[:100] or "transcricao"

    txt = PASTA_SAIDA / f"{nome}.txt"
    txt.write_text(f"{titulo}\n{url}\n\n{texto}\n", encoding="utf-8")

    docx = PASTA_SAIDA / f"{nome}.docx"
    doc = Document()
    doc.add_heading(titulo, level=1)
    doc.add_paragraph(url)
    for paragrafo in texto.split("\n\n"):
        doc.add_paragraph(paragrafo)
    doc.save(docx)
    return txt, docx


def main():
    parser = argparse.ArgumentParser(description="Transcreve um vídeo (YouTube, Instagram, TikTok...).")
    parser.add_argument("url", help="Link do vídeo")
    parser.add_argument("--idioma", default=None,
                        help="Código do idioma (ex.: pt, en). Padrão: automático")
    parser.add_argument("--navegador", default=None,
                        help="Usa o login deste navegador (ex.: firefox)")
    parser.add_argument("--cookies", default=None,
                        help="Arquivo cookies.txt exportado do navegador")
    args = parser.parse_args()

    load_dotenv()
    if not os.getenv("GROQ_API_KEY"):
        sys.exit("ERRO: defina GROQ_API_KEY no arquivo .env (veja o README).")

    with tempfile.TemporaryDirectory() as tmp:
        pasta = Path(tmp)
        original, titulo = baixar_audio(args.url, pasta, args.navegador, args.cookies)
        partes = converter_e_dividir(original, pasta)
        texto = transcrever(partes, args.idioma)

    txt, docx = salvar_documentos(titulo, args.url, texto)
    print(f"\nPronto!\n  {txt}\n  {docx}")


if __name__ == "__main__":
    main()
