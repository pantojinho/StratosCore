# StratosCore · prova de encaixe sem energia

**Use apenas as peças impressas.** A placa, a tela e o volume traseiro são gabaritos. O volume é uma moldura vazia. Não coloque células, placa energizada ou carregador no conjunto. Esta versão não tem contatos, proteção, trava de bateria nem suporte aprovado para a tela real.

![Modelo das peças montadas sem parafusos](case.jpg)

## Comece com a amostra de 31 mm

1. Abra [StratosCore-teste.3mf](StratosCore-teste.3mf) no fatiador como geometria em milímetros. A amostra contém um trecho da frente, um trecho do fundo e **dois** botões idênticos aos do case. Para usar STL, imprima uma [guia](teste-rapido/guia.stl), um [apoio](teste-rapido/apoio.stl) e duas cópias de [botao.stl](botao.stl). Preserve a orientação e a escala de 100%.
2. Selecione sua impressora e o perfil de PLA. Como ponto de partida, use bico de 0,4 mm, camada de 0,2 mm inclusive na base, três perímetros, quatro camadas sólidas em cima e embaixo, 15% de preenchimento em grade, largura variável e sem suportes. Use **borda externa de aderência de 4 mm**. Sem essa borda, o PrusaSlicer alertou que os dois botões poderiam se soltar.
3. Retire a borda, inclusive em volta das abas dos botões. Apoie a guia mais larga com os dois canais para cima. Deslize um botão em cada canal, com a ponta longa voltada para fora. Alinhe o furo cego do apoio com o furo passante da guia. Segure as peças juntas. Verifique se os dois botões ficam presos e deslizam separadamente. Eles não voltam sozinhos.
4. Se quiser testar a rosca, use um parafuso para plástico de 3 × 20 mm, cabeça não escareada. Introduza pelo furo passante e aperte à mão. Pare se a peça abrir, trincar ou exigir força. Se o teste falhar, ajuste a impressão e repita apenas a amostra. Ela verifica o encaixe local. A caixa inteira ainda pode empenar ou apresentar interferências.

| [Fatiamento no PrusaSlicer 2.9.2](../../review/2026-12-14/after/slicing.txt) | Peças | Camadas | PLA estimado | Tempo estimado |
| --- | ---: | ---: | ---: | ---: |
| Amostra | 4 | 68 | 4,31 g | 30 min 42 s |
| Prova completa | 7 | 140 | 98,46 g | 9 h 58 min 26 s |

Ambos passaram sem alertas no perfil de referência, com filamento de 1,75 mm e densidade de 1,24 g/cm³. Confira no seu fatiador o tempo, consumo e a primeira camada. Não houve impressão física.

## Impressão da prova completa

Abra [StratosCore-prova.3mf](StratosCore-prova.3mf) como geometria. A mesa de referência mede 220 × 220 mm. Selecione sua impressora e perfil de filamento no fatiador. A escala é 100% em milímetros. O arquivo já contém **sete objetos**, com dois botões. Em mesa menor use os STL individuais, sem redimensionar.

| Arquivo | Quantidade | Conferência no fatiador |
| --- | ---: | --- |
| [frente.stl](frente.stl) | 1 | 74 × 91 × 13,6 mm, letras para a mesa |
| [fundo.stl](fundo.stl) | 1 | 74 × 91 × 28 mm até os pinos, cavidade para cima |
| [botao.stl](botao.stl) | 2 | 4,85 × 4,6 × 3,8 mm, flange apoiada |
| [placa.stl](placa.stl) | 1 | 60 × 84 × 1,6 mm, três furos de 2,7 mm |
| [tela.stl](tela.stl) | 1 | 50,45 × 69,90 mm, face lisa para baixo, pés integrados de 5 mm |
| [volume.stl](volume.stl) | 1 | 45,1 × 82,2 × 23,7 mm, moldura aberta |

Use o perfil da amostra. Confira as letras, aberturas e a lingueta de 0,7 mm entre os canais na prévia. As letras têm rebaixo de 0,4 mm. Retire a borda e evite alargar os furos antes de medir. Para reaproveitar os botões da amostra, imprima somente os cinco STL restantes.

## Montagem de prova

1. Apoie a frente com o nome contra a mesa e o recorte USB maior voltado para você. Encaixe os botões pelas guias abertas do lado direito visto de frente. A haste mais longa sai pela parede, a aba larga fica presa no canal. Eles ficam soltos até fechar o fundo, sem retorno por mola.
2. Coloque a tela falsa entre as guias, com a face plana sobre a janela e os pés voltados para a placa falsa. Na orientação final, a borda superior da tela fica a 13,6 mm do topo da placa. Use fita removível para segurar os gabaritos durante o teste se necessário.
3. Encaixe a placa nos três pinos do fundo. A moldura fica entre ela e o fundo, do lado oposto aos pinos, centralizada no comprimento. Há cerca de 1,1 mm de folga vertical para o gabarito. Para mantê-lo nivelado na conferência, use um calço solto de papelão de 1 mm sob a moldura.
4. Una as metades sem forçar. Os quatro furos laterais ficam fora da placa. Teste primeiro com fita. A opção proposta é quatro parafusos para plástico de 3 × 20 mm, cabeça não escareada, pelo lado da tela. Passagem de 3,6 mm, piloto de 2,6 mm com 10 mm de profundidade, engate nominal de 6,4 mm. Verifique a rosca em uma sobra antes de apertar à mão. Pare se houver trinca ou deformação.
5. Meça o conjunto. A largura máxima com as abas é de 74 mm, comprimento de 91 mm e espessura fechada de 40,4 mm sem as cabeças. A soma das alturas impressas inclui os pinos internos de 1,2 mm. Confira se ambos os botões deslizam, se a placa assenta plana e se a tela não fica sob pressão. Anote impressora, material, medidas e qualquer ponto de interferência.

## O que foi verificado

O candidato usa coordenadas medidas a partir do canto superior esquerdo da placa, com Y crescente para baixo. O centro do cartão está em Y = 57,375 mm, calculado pela posição de J8 e pelas bordas do cartão no desenho Hirose. O conceito antigo usava 50 mm. A abertura para o corpo do cabo USB foi ampliada em torno de X = 8 mm. A janela de 44,8 × 59,2 mm usa a posição provisória de DS1. Os eixos dos botões estão em Y = 53,5 e 59,5 mm.

A [verificação digital](../../review/2026-12-14/after/fit.txt) passou para o modelo nominal. A distância ao fundo é de cerca de 1,02 mm nos cilindros do STEP, e a dobra provisória do flex tem 0,70 mm até a parede interna. Não há margem garantida após tolerâncias. Faltam o suporte 2S exato, desenho e amostras da tela e cabos, fixação definitiva da placa e tela, curso real dos botões, saída e alívio dos três cabos de antena, ventilação, acústica e teste impresso. As aberturas de antena são passagens de prova. Não foram dimensionadas para travar conectores SMA. A projeção da tela sobre a antena do ESP32 continua em análise.

## Reproduzir

Fontes em [case.py](case.py) e [prova.step](prova.step). Use Python 3.12, CadQuery 2.7.0, fonte DejaVu Sans Bold, trimesh 5.2.5, NumPy, SciPy, NetworkX, Shapely e lxml. Os comandos a seguir substituem as saídas locais nesta pasta. Para conferir somente os STL e o STEP existentes, execute apenas o último comando.

```sh
python3 case.py
python3 plate.py
python3 verify.py
```

Para repetir o fatiamento dos dois 3MF com `prusa-slicer` 2.9.2 no PATH, execute `python3 check_slicing.py`. A rotina confere as malhas, os nomes e quantidades das peças, o número de camadas e os avisos. O G-code fica apenas em diretório temporário.

Para a conferência opcional com a placa exportada pelo KiCad, use `python3 verify.py --board /caminho/placa.step`. A [revisão de engenharia](../../review/2026-12-14/README.md) descreve a exportação e as distâncias insuficientes dos sensores em relação aos cilindros da bateria. O teste exige o conjunto completo com os modelos da mesma revisão. Geometria sob CERN-OHL-P-2.0. Fonte do projeto em [StratosCore](https://github.com/pantojinho/StratosCore).
