import os,sys,json,urllib.request,concurrent.futures as cf
import threading,time
KEY=os.environ["GEMINI_API_KEY"]
MODELS=["gemini-3.7-flash","gemini-3.5-flash-lite","gemini-3.1-flash-lite","gemini-3.8-flash"]
DEAD=set(); L=threading.Lock()
OUT="ana"
PROMPT="""Assista este YouTube Short inteiro (imagem E áudio) e devolva SOMENTE um JSON válido, em português do Brasil, dissecando como foi feito para viralizar. Seja concreto e mensurável (segundos, contagens, nomes de efeitos), sem elogios vagos. Chaves:
duracao_s; titulo; idioma_fala;
hook:{tipo(pergunta|afirmação absurda|contradição|número|cena em ação|outro), fala_exata_0a3s, texto_na_tela_0a3s, visual_0a3s, por_que_segura};
roteiro:{estrutura(lista de {t_ini,t_fim,funcao,resumo}), loops_abertos(lista de {abre_em_s,fecha_em_s,pergunta}), virada_s, payoff_s, fecho(corta seco|loop pro início|CTA|pergunta), palavras_totais_aprox, palavras_por_segundo};
visual:{estilo(2D flat|2D cartoon|3D|stock|IA|mistura|outro), descricao_estilo, paleta_cores, personagens(lista com descrição), cenarios(lista), plano_medio_duracao_s, cortes_totais, cortes_por_10s};
animacao:{como_personagem_se_move, expressoes, lip_sync(sim|não), efeitos_visuais(lista), transicoes(lista), elementos_graficos(lista: setas, círculos, números, ícones, mapas...)};
camera:{movimentos(lista com timestamp: zoom in/out, pan, travelling, shake, rack focus, ângulo), enquadramentos(lista), variacao_a_cada_s};
legenda:{existe, estilo(fonte, cor, contorno, tamanho relativo), posicao, palavras_por_bloco, destaque_palavra_ativa(como), emojis, sincronia};
audio:{voz(gênero, tom, energia, velocidade, pausas), musica(gênero, volume relativo à voz, entra_em_s, muda_na_virada), sfx(lista com timestamp e tipo), silencio_estrategico};
retencao:{tecnicas(lista), mudancas_de_estimulo_a_cada_s, momento_de_maior_risco_de_saida_s, como_evita};
titulo_e_tema:{formula_do_titulo, tipo_de_tema, emocao_dominante};
segredo_principal:"em 2 frases, o que mais provavelmente explica o desempenho";
replicavel_por_codigo:{o_que_sim(lista), o_que_nao(lista)}"""
def run(vid):
    f=f"{OUT}/{vid}.json"
    if os.path.exists(f): return vid,"cache"
    body={"contents":[{"parts":[{"file_data":{"file_uri":f"https://www.youtube.com/watch?v={vid}","mime_type":"video/*"}},{"text":PROMPT}]}],
          "generationConfig":{"responseMimeType":"application/json","temperature":0.2}}
    err=""
    for a in range(12):
        with L: alive=[m for m in MODELS if m not in DEAD]
        if not alive: return vid,"ERRO todos os modelos sem cota"
        MODEL=alive[0]
        req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={KEY}",json.dumps(body).encode(),{"Content-Type":"application/json"})
        try:
            r=json.load(urllib.request.urlopen(req,timeout=300))
            txt=r["candidates"][0]["content"]["parts"][0]["text"]
            json.loads(txt); open(f,"w").write(txt); open(f+".modelo","w").write(MODEL)
            return vid,f"ok {MODEL} tokens={r.get('usageMetadata',{}).get('totalTokenCount')}"
        except Exception as e:
            code=getattr(e,"code",0); err=str(e)
            if hasattr(e,"read"):
                try: err+=e.read().decode()[:200].replace("\n"," ")
                except: pass
            if code in (429,404):
                with L: DEAD.add(MODEL)
            elif code==503: time.sleep(20)
    return vid,"ERRO "+err[:400]
if __name__=="__main__":
    ids=sys.argv[1:]
    with cf.ThreadPoolExecutor(3) as ex:
        for v,s in ex.map(run,ids): print(v,s,flush=True)
