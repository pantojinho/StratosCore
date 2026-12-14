# StratosCore · prova de encaixe sem energia

**Use apenas as peças impressas.** A placa, a tela e o volume traseiro são gabaritos. O volume é uma moldura vazia. Não coloque células, placa energizada ou carregador no conjunto. Esta versão não tem contatos, proteção, trava de bateria nem suporte aprovado para a tela real.

![Modelo das peças montadas sem parafusos](case.jpg)

## Impressão em casa

Abra [StratosCore-prova.3mf](StratosCore-prova.3mf) como geometria. A mesa de referência mede 220 × 220 mm. Selecione sua impressora e perfil de filamento no fatiador. A escala é 100% em milímetros. O arquivo já contém **sete objetos**, com dois botões. Em mesa menor use os STL individuais, sem redimensionar.

| Arquivo | Quantidade | Conferência no fatiador |
| --- | ---: | --- |
| [frente.stl](frente.stl) | 1 | 74 × 91 × 13,6 mm, letras para a mesa |
| [fundo.stl](fundo.stl) | 1 | 74 × 91 × 28 mm até os pinos, cavidade para cima |
| [botao.stl](botao.stl) | 2 | 4,85 × 4,6 × 3,8 mm, flange apoiada |
| [placa.stl](placa.stl) | 1 | 60 × 84 × 1,6 mm, três furos de 2,7 mm |
| [tela.stl](tela.stl) | 1 | 50,45 × 69,90 mm, face lisa para baixo, pés integrados de 5 mm |
| [volume.stl](volume.stl) | 1 | 45,1 × 82,2 × 23,7 mm, moldura aberta |

Sugestão inicial para FDM em bancada com PLA e bico de 0,4 mm. Use camada de 0,20 mm, três perímetros e 15–20% de preenchimento. Comece sem suportes. Confira a primeira camada, letras, aberturas e a união entre os botões na prévia. As letras têm rebaixo de 0,4 mm. A lingueta entre os dois canais mede 0,7 mm. Use largura de linha variável se o fatiador a omitir. Uma borda removível pode ajudar nos botões. Remova as rebarbas e evite alargar os furos antes de medir. Para economizar material, imprima primeiro a frente e os dois botões.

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

Para a conferência opcional com a placa exportada pelo KiCad, use `python3 verify.py --board /caminho/placa.step`. A [revisão de engenharia](../../review/2026-12-14/README.md) descreve a exportação. O teste exige o conjunto completo com os modelos da mesma revisão. Geometria sob CERN-OHL-P-2.0. Fonte do projeto em [StratosCore](https://github.com/pantojinho/StratosCore).
