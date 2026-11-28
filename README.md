# Fato Chocante – automação

Repositório do pipeline diário do canal Fato Chocante (TikTok, YouTube Shorts, Instagram Reels).

- `motor/motor_cinematico.py` – motor de render do "Modelo Virada" (tudo desenhado por código, Pillow + ffmpeg).
- `exemplos/AAAA-MM-DD-<tema>/` – roteiro com marcas de corte (`build.py`), cenários da história (`extras.py`), `projeto.json` e tempos das palavras.
- **Vídeos finais** ficam nos *Releases* (um release por vídeo, tag `video-AAAA-MM-DD`), em qualidade máxima (1080×1920, sem recompressão). O link do asset é importado no vidIQ para agendar.

Padrão completo: doc `claude/padrao-obrigatorio-videos.md` do projeto no claude.ai.
