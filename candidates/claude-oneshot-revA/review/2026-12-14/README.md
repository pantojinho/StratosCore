# StratosCore Rev A · revisão de engenharia de 14/12/2026

**Fabricação bloqueada. Não energizar por USB nem por células.** O resultado desta rodada é um candidato corrigido para revisão, uma [prova mecânica imprimível](../../mech/prova/README.md) e uma [consulta preliminar de preços](../../cotacao/README.md). O esquema definitivo, os componentes em aberto e a segurança do circuito 2S ainda dependem das evidências descritas abaixo.

Base verificada em `origin/main` no início da revisão, árvore limpa, commit `92332951b7a1935fe433360271b26589aee74a5a`. Apenas a [placa de comparação](../../kicad/StratosCore_Claude.kicad_pcb) teve alterações no CAD eletrônico. Sem mudanças nos esquemas, bibliotecas, regras de projeto, contorno, posição dos componentes, escolhas de produto ou em `hardware/`.

## Testes reproduzidos

KiCad 10.0.9 em Linux com bibliotecas de símbolos e footprints 10.0.9. Recalculei os planos de cobre, conferi a paridade com o esquema, exportei a lista de redes das 12 folhas e comparei conexões, lista de componentes e posições. A tabela compara o mesmo ambiente nos dois momentos.

| Teste | Antes | Depois |
| --- | ---: | ---: |
| ERC da arquitetura parcial, raiz e oito folhas | [0](before/architecture.json) | [0](after/architecture.json) |
| ERC do candidato | [1 erro, 5 avisos](before/erc.json) | [1 erro, 5 avisos](after/erc.json) |
| DRC do candidato, sem somar conexões abertas | [209 erros, 126 avisos](before/drc.json) | [199 erros, 14 avisos](after/drc.json) |
| Distância elétrica entre cobres de redes diferentes | 10 | 0 |
| Máscara de solda, limite de exibição atingido | ≥199 | ≥199 |
| Serigrafia | 118 | 6 |
| Divergências com a biblioteca de footprints | 7 | 7 |
| Ponta de trilha solta | 1 | 1 |
| Ligações em aberto, contabilizadas à parte | 2 | 2 |
| Paridade esquema/placa | 0 divergências | 0 divergências |
| Comparação de redes e terminais | [970, sem divergências](before/reconcile.txt) | [970, sem divergências](after/reconcile.txt) |

Há cinco categorias de DRC desativadas no projeto recebido, listadas em `ignored_checks`. O ERC da arquitetura tem também duas exceções de rótulos temporárias descritas no [registro de validação](../../../../docs/FOUNDATION_CHECKS.md). Nenhuma nova exceção foi criada. A revisão de setembro usou 10.0.6 e não tinha os sete avisos de biblioteca desta execução. Esses sete já aparecem na entrada desta rodada. O relatório atingiu o limite de 199 ocorrências de máscara, portanto a ausência de outros itens na lista truncada não valida a máscara.

## Correções e rastreabilidade

- **T3, U3.8**. O trecho F.Cu de GND saía do pad 8 de TPS259474LRPWR e passava perto da via de EFUSE_ILM e do pad 1 de TP1 em VBUS. O menor isolamento reportado era 0,0728 mm para uma regra de 0,127 mm. Substituí 33 segmentos por sete, preservando largura de 0,127 mm, pontos inicial e final e a via em (24,30 / 75,05) mm. O [teste de ilhas](after/gnd.txt) encontrou um grupo de terra. Na comparação com o commit inicial, os 277 footprints mantiveram as posições, orientações e geometrias nominais dos pads. As 659 vias mantiveram centro, diâmetro, furação e rede. A correção usa a geometria real da placa e a rede já atribuída. Nenhum parâmetro do eFuse foi alterado.
- **U32**. Removi uma cópia exata da diagonal de 3V3_MAIN em (49,55 / 2,55) a (49,65 / 2,65) e dividi o trecho vertical sobreposto no nó Y = 2,95 mm. Essa limpeza preserva a área de cobre e a derivação. O problema de roteamento sob o sensor permanece.
- **Serigrafia**. Quatro identificações da frente foram reposicionadas e 39 sem área livre foram transferidas para F.Fab. Separei os textos no verso, conservando o aviso de fabricação. O [mapa de 25 pontos de teste](after/test-access.csv) informa a camada de cada identificação, com origem no canto superior esquerdo. O acesso físico com tela, cabos e gabarito de teste segue pendente.
- **T8**. O [inventário](after/summary.json) confere as 111 linhas da lista de materiais, inclusive intervalos e seis posições DNP, com o esquema e a placa. As 248 posições antigas de revisão conferem em X, Y, lado e rotação. Elas incluem seis DNP e três fiduciais e não devem ser usadas para montagem. O arquivo de consulta separa o display DS1, que existe apenas como volume 3D. Nenhum arquivo de produção foi emitido.
- **Verificação do repositório**. Os 24 testes de modelo e protocolo ADS-B passaram no computador. As 58 referências da lista preliminar têm 13 colunas, sem repetição. Os SHA-256 das duas licenças coincidem com o registro. A soma do perfil FLIGHT é 1,935 W antes da margem e produz uma estimativa de 10,72 h sob as premissas do orçamento. A autonomia real ainda requer medição. O teste isolado das três geometrias críticas encontrou 45 pares de máscara no BMP581 e nenhuma outra violação.

## Ensaio separado da máscara S1

A [rotina de ensaio](../../tools/probe_mask.py) usa uma cópia temporária do projeto com as mesmas regras e os mesmos cobres. Em U30 ela troca a janela comum por aberturas por terminal com 0,05 mm de expansão por lado. Em U32 faz o mesmo com 0,02 mm por lado. O [DRC exclusivamente experimental](experiment-S1-only.json) deixou de listar pontes de máscara e manteve duas conexões abertas, zero divergências de paridade e 16 avisos. Os dois avisos de biblioteca adicionais são as alterações temporárias de U30 e U32. A biblioteca de origem permaneceu intacta.

O ensaio confirma o efeito das aberturas sobre o verificador. O cobre sob os sensores continua no lugar, incluindo a via de U32. A recomendação da Bosch de evitar máscara sob o corpo e a confirmação de processo da fábrica impedem aceitar essa hipótese por contagem de DRC. A decisão de engenharia foi preservar as aberturas do candidato até a revisão de roteamento e processo. O arquivo da placa manteve o mesmo SHA-256 após o ensaio. O teste isolado em Python 3.12 emitiu um aviso de memória do vínculo SWIG de KiCad para LSET ao encerrar, depois de concluir o relatório.

## Pendências que impedem a fabricação

| Grupo | Evidência atual e próxima ação |
| --- | --- |
| O05, bateria e carga | U5 e Q1 são provisórios. Há conflito entre a referência de terra do carregador e a proteção no retorno. F1, R15, TH1 e BT1 não estão definidos. Um profissional qualificado deve revisar o circuito completo, a inibição após reset, o corte, a terminação com carga simultânea e as falhas de inversão, ausência, remoção, temperatura e desequilíbrio. Registrar responsável, evidência, testes e aceite antes de fechar o circuito ou energizar. |
| T2, U7 e fontes | A placa recebida e a atual têm **uma única via de terra** centrada em (22,35 / 48,00) dentro do pad exposto de 1,68 mm. A grade de quatro vias do [estudo anterior](../../docs/review_notes/GND_BUCK_RELAYOUT.md) não está implementada. BUCK_SW atravessa a projeção em In2.Cu e SD_CT passa em B.Cu. Rever posição de L2, retornos, corrente, transferência térmica e processo de vias. Rever também C12/C13 junto a U6. |
| T4, U30 e U32 | O último relatório lista 135 ocorrências na abertura de U30 e 64 na de U32. Há uma via GND com centro em (49,55 / 1,3375) dentro da projeção de U32. Em U30 três anéis de vias interceptam a projeção, mesmo com os centros fora. Rever cobre, planos, vias e saídas de pads antes de aceitar máscara individual. Solicitar processo de máscara e estêncil à montadora e resolver a recomendação da Bosch. Não ocultar pontes com permissões globais. |
| ERC | U32.7 INT está em GND. A análise Bosch anterior condiciona isso a manter a interrupção desabilitada. Revisar com o firmware e o fabricante antes de aceitar a conexão. Permanecem quatro avisos de pinos em U14.7, U30.1, U30.9 e U32.5 e a divergência do símbolo Q2 com a biblioteca. |
| LoRa, ADS-B e GNSS | U40.23 LORA_RFO e U40.21 LORA_RFI_P continuam abertos. A ponta solta é de LORA_RFI_P. Rever a topologia contra [E449](../../docs/review_notes/SX1262_E449_REFERENCE_VALUES.md), oscilador e valores. Resolver limiar e resposta do detector ADS-B e terra de U54. Obter empilhamento e geometrias calculadas pela fábrica para RF a 50 Ω e USB a 90 Ω antes do roteamento final. Validar retornos, coexistência, antenas e ensaios conduzidos. |
| T5, controles | U13.13 já aciona SX_NRESET com R70 para 3V3_MAIN. R91 de 10 kΩ liga RP_RUN a **3V3_ADSB**, o mesmo domínio dos pinos IOVDD de U20. U13.17 usa um expansor alimentado por 3V3_MAIN. Verificar alta impedância, acionamento apenas para nível baixo e ausência de realimentação. A5/A8 ainda não implementadas. U13.11 controla EXP_CS_N, J4.1 compartilha LCD_RST_CTRL, e GPIO8 já está ligado aos dois OE de U14 por R55. Não reutilizar GPIO8 sem garantir o estado de OE e validar o reset do touch com amostras. |
| Tela e caixa | Obter o desenho controlado de alimentação e dos dois flexíveis, testar dois módulos Orient rotulados e confirmar o suporte 2S. A projeção do display ainda cobre parte da antena do ESP32. Resolver também a orientação vertical de J2, cabos, acesso de manutenção, ventilação e encaixes. A impressão física segue pendente. |
| SNS-02, sensores e células | O modelo apresenta duas separações insuficientes. Rever U31 e U33 com o suporte definitivo, o isolamento térmico e as tolerâncias de montagem. A abertura acústica no fundo da prova também diverge do agrupamento superior previsto em SNS-02. |
| Outros avisos DRC | Comparar FID1–3, U6, U20, U40 e U54 com as revisões exatas das bibliotecas e desenhos. Corrigir seis conflitos gráficos de footprints após a revisão de marcações de orientação. São dois itens de U31 sobre cobre, dois de U1 e um de U33 na borda e uma sobreposição R96/U54. |
| T7, compra | 192 das 239 posições previstas por unidade não têm código preenchido ou têm código TBD. Há [23 referências com TBD no valor](after/summary.json). Fechar códigos, variantes, preços e disponibilidade, revisar a montagem e só então comparar o lote completo com R$ 1.000. Nenhum preço novo foi obtido. |

### SNS-02 · separação dos sensores

O [teste de distância](../../tools/check_sensor_clearance.py) mede a menor distância 3D entre superfícies dos sólidos no [STEP de revisão](after/StratosCore-review-STEP.zip). A interpretação usada para os mínimos do [plano mecânico](../../../../docs/MECHANICAL_RF_FLOORPLAN.md) é de borda a borda, considerando os cilindros modelados de BT1 como envelope externo das células. A esquerda e a direita seguem a vista da frente da placa. Os [seis resultados](after/sensor-spacing.csv) mostram duas falhas.

| Sensor | Mínimo do projeto | Célula esquerda | Célula direita | Menor margem |
| --- | ---: | ---: | ---: | ---: |
| U31, magnetômetro MMC5983MA | 15 mm | **14,893 mm** | 34,775 mm | −0,107 mm |
| U33, sensor de temperatura e umidade SHT40 | 10 mm | 12,202 mm | **5,919 mm** | −4,081 mm |

U31 também fica a 43,170 mm de L1 e 20,427 mm de L2, acima de 15 mm. Os números têm a precisão do cálculo nominal. O suporte e a posição do metal real dentro dos envelopes ainda são incertos. A interferência magnética e o erro térmico exigem medição posterior. A distância aos laços de corrente, o isolamento térmico de U33, a ventilação e as demais restrições continuam em aberto. Nenhum sensor foi deslocado.

### T1 · alternativas para a região USB

U2 e U23 têm campo MPN `TPD4E05U06DQARG4`, valor abreviado `TPD4E05U06DQAR`. U2 trata dados e CC do USB e U23 atende o microSD. Confirmar o sufixo no pedido. U3 é o eFuse da alimentação. A cadeia VBUS vai de J1 a U3.5 e sai de U3.6 para U6.23. A decisão de posição fica aberta.

1. Manter J1 em (8,0 / 80,6) e usar o recorte ampliado da prova como referência. Rever o percurso até U2, a geometria do par até U1 e o engate real. É a opção de menor retrabalho mecânico para o primeiro ensaio.
2. Alinhar J1 com a referência de borda do desenho GCT em Y = 80,9. Reposicionar U2 para encurtar o trecho desprotegido e refazer o cruzamento D+/D− e VBUS_PROT junto aos apoios da blindagem. Exige nova conferência de interferência.

Nenhuma dessas opções autoriza mover peças sem a escolha prevista em T1. Consulte o [levantamento de USB, antena e botões](../../docs/review_notes/ESP32_USB_BUTTONS_AUDIT.md).

## Conferência 3D e limites das fontes

| Frente | Sem a tela | Verso |
| --- | --- | --- |
| ![Frente](after/frontal.jpg) | ![Componentes](after/componentes.jpg) | ![Verso](after/traseira.jpg) |

[STEP da placa para revisão](after/StratosCore-review-STEP.zip). Vistas ilustrativas do sólido via Blender 4.3.2, com cores por grupo de volumes. O renderizador nativo do KiCad falhou no ambiente. A revisão aqui foi por CLI, netlist, geometria e STEP, sem inspeção interativa completa T6, validação de todas as pinagens ou aprovação independente.

O fundo antigo invade o volume dos dois cilindros em até 1,88 mm. A frente antiga intercepta os dois flexíveis provisórios. O [teste da nova caixa](after/fit.txt) verifica os sólidos fornecidos e os gabaritos em separado. Não inclui tolerâncias de impressão, deformações, esforço, cabos externos ou simulação de RF. As dimensões externas de prova com abas são 74 × 91 × 40,4 mm. O tamanho extra acomoda folgas e parafusos fora da placa e não congela D16/D17.

O [ensaio com PrusaSlicer 2.9.2](after/slicing.txt) inclui a amostra de quatro peças e a montagem completa de sete. Uma borda externa de 4 mm eliminou o aviso de baixa aderência dos dois botões no fatiador. Os STL e a geometria interna dos dois arquivos 3MF foram reproduzidos a partir das fontes. Não há teste físico de aderência ou de encaixe.

Revisão de geometria em 14/12/2026 usando as transcrições do projeto. A rede do ambiente recusou a consulta direta à TI com HTTP 403. Nenhuma nova validação de datasheet, peça ou footprint é declarada. Referências primárias e datas de leitura anteriores estão nos seguintes registros.

- [TI SLVSFC9C, RPW0010A, pp. 72–74 e §7.3.5.2](../../../../docs/POWER_INPUT_EVIDENCE.md) e [registro de correções de 23/09](../../../../docs/FOOTPRINT_CORRECTIONS_2026_09_23.md). [Ficha TI](https://www.ti.com/lit/ds/symlink/tps25947.pdf).
- [TI SLVSAG7F, RGT0016C, pp. 40–42](../../docs/review_notes/TPS62130A_RGT_FOOTPRINT.md). [TDK AN-000393 v2.4 §§2–3 e Bosch BST-BMP581-DS004-13 §8.2](../../docs/review_notes/ASSEMBLER_MASK_AND_COST_SNAPSHOT.md).
- [GCT USB4105 Rev B4 e Alps SKSC desenho 1](../../docs/review_notes/ESP32_USB_BUTTONS_AUDIT.md), [Hirose DM3AT 0000947170 Rev 4](../../kicad/libs/SC.pretty/Hirose_DM3AT-SF-PEJM5_microSD_HC.kicad_mod) e [estudo dos volumes](../../../../docs/MECHANICAL_RF_FLOORPLAN.md). Dados de montagem da [tela](../../../../docs/DISPLAY_REQUIREMENTS.md) ainda provisórios.

## Repetir a partir da pasta do candidato

Use o Python com `pcbnew` do KiCad 10 e tabelas globais padrão de símbolos e footprints. Escolha uma pasta de saída nova. O primeiro comando retorna **2** quando há pendências ERC/DRC e grava os relatórios para inspeção. Execute os demais comandos separadamente. Um teste automático limpo por si só não aprova uma encomenda.

```sh
python3 tools/check_candidate.py /tmp/stratos-review
python3 tools/reconcile.py /tmp/stratos-review/netlist.xml kicad/StratosCore_Claude.kicad_pcb
python3 tools/check_net_islands.py kicad/StratosCore_Claude.kicad_pcb GND
python3 tools/probe_mask.py /tmp/stratos-s1-only.json
kicad-cli pcb export step --user-origin 0x0mm -o /tmp/StratosCore-review.step kicad/StratosCore_Claude.kicad_pcb
```

Com o ambiente Python mecânico e os modelos 3D do KiCad 10.0.6 disponíveis para a exportação, execute `python3 mech/prova/verify.py --board /tmp/StratosCore-review.step`. Os relatórios de entrada usam o mesmo ERC e DRC com `--schematic-parity --all-track-errors --refill-zones` da rotina acima sobre o commit de origem. As tabelas da biblioteca global foram configuradas antes da leitura final do ERC da arquitetura.

Execute `python3 tools/check_sensor_clearance.py` com CadQuery 2.7.0 para repetir as seis medições no STEP arquivado. A opção `--board /tmp/StratosCore-review.step` usa uma exportação local. A rotina exige os volumes desta revisão e retorna **2** para insuficiência de distância. A [prova de encaixe](../../mech/prova/README.md) e o fatiamento têm testes independentes.
