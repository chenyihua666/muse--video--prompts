# Muse Video Prompts (205 Prompts Reais) & Guia da API Meta Muse Video ($0.037/s)

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · **Português (BR)** · [Galeria com vídeos no apimodels.app](https://apimodels.app/muse-video-prompts) · [Calculadora e busca no GitHub Pages](https://apimodels.github.io/muse-video-prompts/)

Coleção aberta com **205 prompts reais** criados por 68 criadores no **Muse Video (`muse-video`)** — o modelo de geração de vídeo da família Muse AI da Meta — com texto integral, créditos aos autores originais no X e guia completo para rodar via API REST, Playground Web sem código e Creator MCP por **$0.037 por segundo solicitado**.

> **Nota transparente sobre acesso à API**: A Meta ainda não disponibiliza uma API pública self-serve para o Muse Video. Na [APIMODELS (`apimodels.app`)](https://apimodels.app/pt/models/muse-video), você acessa o `muse-video` sem precisar de conta Meta via `POST /v1/video/generations`, Playground no navegador ou [Creator MCP (`/mcp`)](https://apimodels.app/pt/mcp) no Claude Desktop / Cursor, pagando apenas pelo uso (**$0.037/s**, **$0.00** em tarefas que falham e **$0.20** de crédito grátis no cadastro — suficiente para gerar um vídeo de 5s com áudio por `$0.185`).

---

## 1. Benchmark de Produção (2.768 Chamadas em 30 Dias) e Regras da API

Dados reais medidos no gateway de produção da APIMODELS (análise completa em [Meta Muse Video API Review](https://apimodels.app/muse-video-review)):

| Parâmetro | Valor Verificado | Regra de Engenharia |
| --- | --- | --- |
| **Model ID** | `muse-video` | `POST https://api.apimodels.app/v1/video/generations` |
| **Preço por Segundo** | **$0.037 / s solicitado** | 4s = `$0.148`, 5s = `$0.185`, 10s = `$0.37`, 15s = `$0.555`, 20s = `$0.74` |
| **Consistência de Personagem** | 1 quadro inicial (`image_url`) **OU** 1–4 referências (`images`) | **Taxa extra de $0.00** para até 4 imagens de referência do mesmo personagem (enviar ambos juntos retorna `HTTP 400`) |
| **Resolução e Áudio** | `720p` (`16:9` 1280×720 ou `9:16` 720×1280) a 24 fps | Gera vídeo + trilha ambiente/música + fala em inglês sincronizada na mesma chamada |
| **Bônus de Arredondamento** | Degraus exatos: `5, 6, 8, 10, 15, 20` segundos | Pedir `4s` cobra `$0.148` e entrega **5.0s** (**$0.0296/s entregue**); pedir `11s` cobra `$0.407` e entrega **15.0s** (**$0.0271/s entregue**) |
| **Taxa de Entrega (30d)** | **94,5%** (2.616 entregues / 2.768 chamadas) · `p50 = 116s` | Tarefas com erro ou bloqueio de moderação custam **$0.00** |

---

## 2. Custo Real para Lote de 100 Vídeos de 10s (720p com Áudio)

| Modelo na APIMODELS | Preço 720p / s | Lote 100 × 10s | Controle de Personagem / Quadros | Melhor Cenário |
| --- | ---: | ---: | --- | --- |
| **Meta Muse Video (`muse-video`)** | **$0.037/s** | **$37.00** | 1 frame inicial OU 1–4 refs de personagem ($0 extra) | **Reels/TikTok 9:16 com personagem fixo e diálogo (-76,4% vs Kling 4.0)** |
| **Alibaba HappyWan (`happywan`)** | $0.09–$0.10/s (480P $0.045–$0.05) | $90.00–$100.00 | Até 70 referências + edição de vídeo 1080P | Cenas longas de 21–45s, edição de vídeo e master 1080P |
| **Kling 4.0 (`kling-4.0`)** | $0.157/s | $157.00 | Até 10 keyframes + `@Subject` | Coreografia exata com quadros inicial, intermediários e final |
| **Grok Video 1.5 Lite** | $0.015/s (480p $0.010) | $15.00 | Texto ou 1 imagem inicial | Rascunhos ultrarrápidos sem folha de personagem |

- Comparativo completo e roteador Python: [Muse Video vs HappyWan vs Kling 4.0](https://apimodels.app/muse-video-vs-happywan-vs-kling-4)
- Guia passo a passo de prompts e personagem fixo: [Meta Muse Video Guide](https://apimodels.app/muse-video-guide)

---

## 3. Quickstart em Python (Zero Dependências)

Execute [`starter/muse_video_quickstart.py`](starter/muse_video_quickstart.py) usando apenas a biblioteca padrão do Python 3:

```bash
export APIMODELS_API_KEY="sk-..."
python3 starter/muse_video_quickstart.py
```

## Licença e Créditos

Cada prompt pertence ao seu respectivo autor no X e é citado integralmente com link para o post original. A organização, tabelas, calculadora web ([`index.html`](index.html)) e scripts deste repositório são licenciados sob [CC BY 4.0](LICENSE) com atribuição para [apimodels.app](https://apimodels.app).
