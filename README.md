# Dicionário do Palavreado

Dicionário de português do Brasil usado no jogo **Palavreado**, para iPhone. É derivado do **VERO** (Verificador Ortográfico Livre), de Raimundo Santos Moura e colaboradores, e filtrado com dados do **Wikcionário** e do **FrequencyWords**.

## Conteúdo
- `source/`: arquivos do VERO 3.2 para o Hunspell (`pt_BR.dic`, `pt_BR.aff` e o README deles), sem alteração, obtidos de [LibreOffice/dictionaries](https://github.com/LibreOffice/dictionaries/tree/master/pt_BR).
- `blocklist.txt` e `allowlist.txt`: palavras retiradas e acrescentadas. As retiradas incluem um filtro de palavrões e ofensas.
- `evidence/`: palavras com definição, flexões e frequência de uso, reduzidas das fontes descritas no README da pasta.
- `extract_evidence.py`: gera `evidence/` a partir dos arquivos originais. Só é preciso para atualizar os dados.
- `build_dictionary.py`: gera o arquivo compacto a partir dos demais.
- `dictionary.dawg`: o arquivo que acompanha o jogo.

## O que muda em relação ao VERO
O gerador expande as flexões, mantém palavras de 3 a 16 letras e remove acentos, nomes próprios, abreviações, palavras com hífen e palavras com K, W ou Y. Dos prefixos, usa livremente só "re-", "des-" e "in-". Com os demais, como em "procurar" ("pro" + "curar"), a palavra inteira, ou aquela de que é flexão, precisa ter definição nas duas edições do Wikcionário.

O VERO é um corretor ortográfico e gera milhões de formas regulares sem significado. Por isso, uma palavra só fica se:

1. ela, ou aquela de que deriva, tem definição no Wikcionário (edição em português ou em inglês). Com os prefixos acima, nas duas edições;
2. a própria forma aparece ao menos 5 vezes nas legendas do OpenSubtitles.

As exceções revisadas estão em `allowlist.txt` e `blocklist.txt`, que também retira nomes próprios e palavras estrangeiras.

## Gerar de novo
Precisa apenas de Python 3:

```bash
python3 build_dictionary.py dictionary.dawg
```

O formato do arquivo está descrito no início do script.

## Licença
- **`source/`, geradores e listas:** [Mozilla Public License 2.0](LICENSE). O VERO é distribuído sob a LGPLv3 e a Mozilla Public License.
- **`evidence/` e `dictionary.dawg`:** [Creative Commons BY-SA 4.0](LICENSE-CC-BY-SA-4.0), por adaptarem dados do Wikcionário e do FrequencyWords. Isso não limita os direitos sobre as fontes do VERO dados pela MPL.

## Créditos
- VERO: Copyright (C) 2006-2013 Raimundo Santos Moura e colaboradores.
- Definições e flexões: colaboradores do [Wikcionário](https://pt.wiktionary.org) e do [Wiktionary](https://en.wiktionary.org), CC BY-SA 4.0, extraídas por [kaikki.org](https://kaikki.org). Foram reduzidas a listas de palavras, sem o texto das definições.
- Frequência: [FrequencyWords](https://github.com/hermitdave/FrequencyWords), de Hermit Dave, CC BY-SA 4.0, a partir do [OpenSubtitles](https://www.opensubtitles.org). Foi reduzida às palavras com 5 ou mais aparições.
