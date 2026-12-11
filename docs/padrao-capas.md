# Padrão de capas de alto CTR (vídeo longo 16:9; vale para qualquer formato)

Origem: o longo "E se você ganhasse R$ 1 a cada SEGUNDO?" teve capa fraca (quase nenhum clique). Comparação com as capas que mais rendem no nicho "E se…" (referências do usuário, 12/2026: "E se sua velocidade DOBRASSE todo dia?", "reflexos SOBRE-HUMANOS", "E se o seu pulo DOBRASSE…", "IA EM 2004" etc.).

## Por que a nossa falhou
| Nossa capa | Referências que funcionam |
|---|---|
| Fundo azul chapado e escuro | Cenas saturadas, contraste frio × quente, brilho atrás do rosto |
| Personagem pequeno (~25% da altura), no canto | **Rosto enorme em close** (50–70% do quadro), expressão forte e legível em miniatura |
| Celular com app como protagonista (parece print) | Nenhuma UI como protagonista; o personagem é o centro |
| 2 textos concorrendo (título + selo) em tamanhos diferentes | **1 a 3 palavras por painel**, fonte condensada gigante, branco com contorno preto, o **número em amarelo** |
| Um único momento, sem história | **2 ou 3 painéis do mesmo personagem** (antes → depois, "1x → 1.000.000x", "DIA 1 → DIA 7", "25 CM → 16 M → ESPAÇO"): a capa conta a escalada sozinha |
| Texto no meio da imagem | Texto no **topo**, ocupando ~20% da altura, acima da cabeça |

## Regras (checklist antes de aprovar a capa)
1. **2 ou 3 painéis** com o mesmo protagonista (mesma roupa), mostrando a escala da regra (início × fim, ou início × meio × absurdo).
2. **Rosto em close**, expressão diferente em cada painel (neutro/cansado → chocado/eufórico). Olhos grandes legíveis a 160 px de largura.
3. **Texto:** no máximo 3 palavras por painel, topo, fonte condensada (Anton), branco com contorno preto grosso; só **um** elemento em amarelo (o número ou a palavra-chave do painel final).
4. **Número concreto** em pelo menos um painel ("R$ 1", "31 MI", "1.000.000x", "DIA 7", "MACH 3").
5. **Cor:** painéis com temperaturas opostas (azul/roxo frio → laranja/dourado quente), saturação alta, brilho atrás do rosto do painel "final". Nada de fundo escuro chapado.
6. **Sem UI, sem selo extra, sem 2º título.** O título do vídeo faz o resto (a capa não repete o título).
7. **Teste de miniatura:** reduzir para ~320×180 e conferir que o número e a expressão ainda leem. Se não leem, aumentar.
8. **Exceção autorizada pelo usuário (11/12/2026): a CAPA pode usar IA de imagem** para o fundo/arte dos painéis. A animação do vídeo continua só por código (sem IA de imagem ou vídeo). Texto, números e layout final continuam por código (`capa_ctr.py`), porque a IA erra letra.

## Ferramenta
`motor/capa_ctr.py` monta a capa por código (motor 16x9 + Pillow): `montar(paineis, saida)`. Cada painel = `fundo` (cor ou placa 3D), `ator` (expressão/pose/roupa), `rotulo`, `destaque`, `brilho`. Exemplo mínimo:

```python
import sys; sys.path.insert(0, "motor"); import capa_ctr as C
VC = {"chapeu": "cabelo", "roupa": [40,165,90], "detalhe": "botoes", "seed": 5}
C.montar([{"rotulo": "R$ 1", "fundo": [25,60,150], "ator": dict(VC, expr="neutro", pose="maos_rosto"), "brilho": [90,150,255]},
          {"rotulo": "R$ 31 MI", "destaque": True, "fundo": [200,80,20], "ator": dict(VC, expr="chocado", pose="maos_rosto"), "brilho": [255,200,60]}],
         "capa_youtube.jpg")   # rodar com FUNDOS_DIR=fundos
```
Limite atual: o boneco do motor é simples; o ganho vem da composição (close, painéis, cor, texto). Fundos `placa3d` (biblioteca 3D) com desfoque dão mais profundidade que cor chapada.

## Medir
Depois de publicar, comparar o CTR de capa (YouTube Studio → Alcance) com o do vídeo anterior em 48 h e registrar no painel; capa com CTR baixo em 48 h pode ser trocada (a troca de miniatura pede confirmação do usuário).

## Fluxo com IA (somente capa)
1. Eu entrego o **brief**: 2 ou 3 painéis (cena, expressão, cores frio × quente) e a imagem de referência do boneco (print do motor, mesma roupa do vídeo).
2. O usuário gera as imagens no PC (Gemini/ImageFX com referência, Ideogram, Bing, Flux local) e envia os arquivos. Esta sessão não alcança esses sites.
3. Eu monto: recorte/enquadramento, divisórias, texto no topo e número amarelo por código, teste de miniatura 320x180, e mostro ao usuário antes de qualquer envio ao YouTube.
Regras: o personagem tem de ser o mesmo boneco do vídeo (cabeça redonda branca, contorno preto, mesma roupa); sem pessoa real, marca ou logo; sem texto gerado pela IA na imagem final (cobrir/refazer por código); guardar o prompt usado ao lado da capa.

## Meta de CTR e teste A/B
- **Meta do usuário (11/12/2026): CTR de capa ≥ 10%.** É uma meta, não uma garantia: o CTR depende também do título, do público e da origem do tráfego (Sugeridos e Início costumam dar CTR menor que a Busca). Medir sempre em Studio → Alcance → "CTR de impressões", nas primeiras 48 h e depois em 7 dias.
- **Sempre 3 variantes por vídeo**, mudando uma coisa de cada vez: (A) 2 painéis antes→depois; (B) 3 painéis em escada (X → Y → absurdo); (C) 1 rosto gigante + 1 número gigante. Todas seguem o checklist acima.
- **Usar "Testar e comparar" do YouTube Studio** (teste de miniaturas): subir as 3 e deixar o YouTube dividir o tráfego; ficar com a vencedora por tempo de exibição. Se o canal não tiver o recurso, trocar a capa após 48 h e comparar o CTR da janela (`publicacao/trocar_capa.py`).
- **Capa e título juntos:** título "E se você [regra]?" com 1 palavra em CAIXA ALTA que NÃO repete o texto da capa; a capa mostra o número/escala, o título faz a pergunta.
- **Registrar** no painel (`producao/<id>`): variante vencedora, CTR 48 h e 7 dias, e o que mudou. Se ficar abaixo de 6% em 48 h, trocar por outra variante antes de investir em novo vídeo parecido.
- **Referência de nicho (prints do usuário):** vídeos com capa em painéis + número tiveram 150 mil a 1,9 mi de visualizações; usar como padrão visual, nunca copiar personagem, arte ou texto de outro canal.

