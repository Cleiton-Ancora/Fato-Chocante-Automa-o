# Vídeo-teste do Bloco 6 – "Por que os pagodes do Japão não caem"

Modelo Virada com motor V3.1 + fundos 3D (`oriente`, `asakusa` e camadas animáveis do `asakusa`/`alto`).
Render (na pasta deste exemplo, com `voz.mp3` da ElevenLabs):
```
cp ../../motor/extras_placas_3d.py .
FUNDOS_DIR=../../fundos python3 build.py        # palavras.json + projeto.json a partir de voz_palavras.json
FUNDOS_DIR=../../fundos python3 ../../motor/folha_planos.py projeto.json folha.jpg
FUNDOS_DIR=../../fundos python3 ../../motor/motor_cinematico.py projeto.json saida.mp4
```
