# Dicionário do Palavreado

Dicionário de português do Brasil usado no jogo **Palavreado**, para iPhone. É derivado do **VERO** (Verificador Ortográfico Livre), de Raimundo Santos Moura e colaboradores.

## Conteúdo
- `source/`: arquivos do VERO 3.2 para o Hunspell (`pt_BR.dic`, `pt_BR.aff` e o README deles), sem alteração, obtidos de [LibreOffice/dictionaries](https://github.com/LibreOffice/dictionaries/tree/master/pt_BR).
- `blocklist.txt` e `allowlist.txt`: palavras retiradas e acrescentadas. As retiradas incluem um filtro de palavrões e ofensas.
- `build_dictionary.py`: gera o arquivo compacto a partir dos demais.
- `dictionary.dawg`: o arquivo que acompanha o jogo.

## O que muda em relação ao VERO
O gerador expande as flexões, mantém palavras de 3 a 16 letras e remove acentos, nomes próprios, abreviações, palavras com hífen e palavras com K, W ou Y. Dos prefixos, usa só "re-", "des-" e "in-".

## Gerar de novo
Precisa apenas de Python 3:

```bash
python3 build_dictionary.py dictionary.dawg
```

O formato do arquivo está descrito no início do script.

## Licença
O VERO é distribuído sob a LGPLv3 e a Mozilla Public License. Este repositório, incluindo o gerador e as listas, usa a [Mozilla Public License 2.0](LICENSE).

VERO: Copyright (C) 2006-2013 Raimundo Santos Moura e colaboradores.
