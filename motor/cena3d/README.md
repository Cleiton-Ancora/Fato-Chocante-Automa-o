# cena3d (ponte 3D entre cenas)
Mundo 3D (three.js) usado pela **ponte por telas 3D** do motor: navegação de câmera de drone (arcos, paralaxe, DOF, ease smoother) herdada do Último Lance longo, aplicada a dois painéis flutuantes com as cenas A e B do próprio Fato Chocante (modo `paineis`, `paineis.js`). Não usa cabine, computador, campo nem telão.
Setup (uma vez): `cd motor/cena3d && npm install` (three@0.160.0). Requer Node 22 e Playwright com Chromium (WebGL por software). Veja `motor/ponte3d.py`.
