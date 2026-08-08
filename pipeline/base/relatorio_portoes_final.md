# Portoes de qualidade -- fase `final`

- registros avaliados: **19958**

## Portao 1 -- prov por campo preenchido

**PASSOU** -- 0 ocorrencia(s).


## Portao 2 -- level divergente sem conflito

**PASSOU** -- 0 ocorrencia(s).


## Portao 3 -- requires citando id inexistente

**PASSOU** -- 0 ocorrencia(s).

- por campo: {'favored_weapon': 1}
- `wb:weapon/light-crossbow` citado 1x
- toleradas (inconsistencia da fonte): ['wb:weapon/light-crossbow']

## Portao 4 -- cobertura caindo vs build anterior

**PASSOU** -- 0 ocorrencia(s).


## Portao 5 -- license ausente

**PASSOU** -- 0 ocorrencia(s).


## Portao 6 -- traits disjunto apos uniao

**PASSOU** -- 0 ocorrencia(s).


## Portao 7 -- homonimo no mesmo kind

NAO SE APLICA nesta fase.

## Portao 8 -- artefato citado que sumiu do disco

**PASSOU** -- 0 ocorrencia(s).


## Portao 9 -- kind ausente vs censo do AoN

**PASSOU** -- 0 ocorrencia(s).

- 
_Cobertura por raridade (AoN vigente em escopo):_
- - `common`: 12381 de 12714 na base (97.4%)
- - `uncommon`: 4206 de 4212 na base (99.9%)
- - `rare`: 1400 de 1451 na base (96.5%)
- - `unique`: 237 de 240 na base (98.8%)
- 
_Ausencias ja decididas (10 categorias) -- visiveis, nao bloqueiam:_
- - `action`: 44 de 225 vigentes do AoN nao estao na base -- action-3611, (auditory, emotion, incapacitation, magical, manipulate, mental), (concentrate, death, healing, positive), (concentrate, divine, incapacitation, manipulate), (concentrate, divine, mental), (concentrate, emotion, mental, spellshape) -- as 44 sao sub-documento de OUTRA entidade, nao acao autonoma. 42 sao o bloco `Activate-X` de um item magico, que o AoN publica como doc `action` proprio marcado `exclude_from_search: true` (o nome vem quebrado: o campo `name` carrega o parenteses de traits, ex. `(concentrate, manipulate)`); as 2 restantes sao acao de companheiro-cadeira do Treasure Vault. Nos 44 casos o conteudo ENTROU na base, no texto da entidade dona -- verificado casando `Activate-<rotulo>` contra o store de texto: 68 de 68 acharam o item pai, e as 2 acoes de cadeira estao em wb:text/animal-companion/{oozeform,rootball}-chair
- - `background`: 7 de 499 vigentes do AoN nao estao na base -- Borderlands Pioneer, Brevic Noble, Brevic Outcast, Issian Patriot, Local Brigand, Rostlander -- Conteudo de Kingmaker, removido do escopo do construtor por decisao do Igor em 2026-08-01. Nao e lacuna de extracao: os registros ENTRARAM na base e foram removidos de proposito pelo passo `pipeline/remover_kingmaker.py` (build.sh 7h). Sao 125 registros dos livros `Kingmaker Adventure Path`, `Kingmaker Companion Guide` e `Pathfinder Kingmaker` -- a maquinaria de reino (16 pericias de reino, 31 traits de reino/exercito/assentamento, 17 Kingdom Feats) e o conteudo comum publicado nos mesmos livros (7 backgrounds, 14 feats, 23 equipamentos, 6 armas, 10 magias, 1 ritual). A mesa nao usa as regras de reino, e manter o conteudo produzia candidato falso em slot de escolha -- medido em 33 das 34 fixtures do motor. Esta e a UNICA excecao ao principio 4 do README ("nada e descartado") e ela nao se estende a mais nada: ver specs/2026-08-01-remover-kingmaker.md, secao 1.
- - `class-feature`: 219 de 721 vigentes do AoN nao estao na base -- Alchemist Feats, Ancestry And Background, Ancestry And Background, Ancestry And Background, Ancestry Feat, Ancestry Feats -- 214 dos 219 sao LINHA DE TABELA DE PROGRESSAO, nao conteudo ('Attribute Boosts', 'Initial Proficiencies', 'Skill Feats', 'Skill Increases', 'Ancestry and Background', 'General Feats', '<Classe> Feats'), que a base modela dentro de `class.progressao`. Os 5 restantes sao class-features de verdade e estao no TODO 55: Incredible Senses, Lightning Reflexes (2 docs), Premonition's Reflexes, Vigilant Senses
- - `equipment`: 30 de 6304 vigentes do AoN nao estao na base -- Admirer's Bouquet, Azure Lily Pollen, Briar, Deathdrinking, Energy-Absorbing, Energy-Absorbing -- Conteudo de Kingmaker, removido do escopo do construtor por decisao do Igor em 2026-08-01. Nao e lacuna de extracao: os registros ENTRARAM na base e foram removidos de proposito pelo passo `pipeline/remover_kingmaker.py` (build.sh 7h). Sao 125 registros dos livros `Kingmaker Adventure Path`, `Kingmaker Companion Guide` e `Pathfinder Kingmaker` -- a maquinaria de reino (16 pericias de reino, 31 traits de reino/exercito/assentamento, 17 Kingdom Feats) e o conteudo comum publicado nos mesmos livros (7 backgrounds, 14 feats, 23 equipamentos, 6 armas, 10 magias, 1 ritual). A mesa nao usa as regras de reino, e manter o conteudo produzia candidato falso em slot de escolha -- medido em 33 das 34 fixtures do motor. Esta e a UNICA excecao ao principio 4 do README ("nada e descartado") e ela nao se estende a mais nada: ver specs/2026-08-01-remover-kingmaker.md, secao 1.
- - `feat`: 34 de 6085 vigentes do AoN nao estao na base -- Ambush Tactics, Civil Service, Cooperative Leadership, Crush Dissent, Dad Joke, Efficient Explorer -- Dois grupos independentes de ausencia sob o mesmo kind AoN `feat`, sem sobreposicao de ids (8798-8804 vs 3896-3924) -- ver `grupos` para o motivo de cada um.
- - `heritage`: 3 de 335 vigentes do AoN nao estao na base -- Half-Elf, Half-Orc, Three Kobolds in a Trench Coat -- As 3 sao herancas LEGADAS que o Remaster aposentou e que a fonte fixada do Foundry (pin 87f9e502) nao contem mais: Half-Elf virou Aiuvarin, Half-Orc virou Dromaar, e 'Three Kobolds in a Trench Coat' e piada de AP. O AoN ainda as lista como vigentes porque mantem o conteudo legado. Foram 20 registros de heranca legada que sairam da base em 2026-07-30, quando `extratores/ancestrias.py` voltou a ser rodado: a saida em disco estava parada em 27/07, de antes da fixacao da fonte, e carregava herancas que a fonte pinada nao produz. Terceira ocorrencia do mesmo padrao (taticas_kits fora do laco, magias.py no-op) e a que mais escondeu: a saida velha tambem mascarava que o extrator nunca migrou para o schema v2.
- - `ritual`: 1 de 145 vigentes do AoN nao estao na base -- Incarnate Ancestry -- Conteudo de Kingmaker, removido do escopo do construtor por decisao do Igor em 2026-08-01. Nao e lacuna de extracao: os registros ENTRARAM na base e foram removidos de proposito pelo passo `pipeline/remover_kingmaker.py` (build.sh 7h). Sao 125 registros dos livros `Kingmaker Adventure Path`, `Kingmaker Companion Guide` e `Pathfinder Kingmaker` -- a maquinaria de reino (16 pericias de reino, 31 traits de reino/exercito/assentamento, 17 Kingdom Feats) e o conteudo comum publicado nos mesmos livros (7 backgrounds, 14 feats, 23 equipamentos, 6 armas, 10 magias, 1 ritual). A mesa nao usa as regras de reino, e manter o conteudo produzia candidato falso em slot de escolha -- medido em 33 das 34 fixtures do motor. Esta e a UNICA excecao ao principio 4 do README ("nada e descartado") e ela nao se estende a mais nada: ver specs/2026-08-01-remover-kingmaker.md, secao 1.
- - `skill`: 14 de 33 vigentes do AoN nao estao na base -- Agriculture, Arts, Boating, Defense, Engineering, Folklore -- Conteudo de Kingmaker, removido do escopo do construtor por decisao do Igor em 2026-08-01. Nao e lacuna de extracao: os registros ENTRARAM na base e foram removidos de proposito pelo passo `pipeline/remover_kingmaker.py` (build.sh 7h). Sao 125 registros dos livros `Kingmaker Adventure Path`, `Kingmaker Companion Guide` e `Pathfinder Kingmaker` -- a maquinaria de reino (16 pericias de reino, 31 traits de reino/exercito/assentamento, 17 Kingdom Feats) e o conteudo comum publicado nos mesmos livros (7 backgrounds, 14 feats, 23 equipamentos, 6 armas, 10 magias, 1 ritual). A mesa nao usa as regras de reino, e manter o conteudo produzia candidato falso em slot de escolha -- medido em 33 das 34 fixtures do motor. Esta e a UNICA excecao ao principio 4 do README ("nada e descartado") e ela nao se estende a mais nada: ver specs/2026-08-01-remover-kingmaker.md, secao 1.
- - `spell`: 10 de 1661 vigentes do AoN nao estao na base -- Aqueous Blast, Blazing Blade, Dawnflower's Light, Infectious Ennui, Inkshot, Phantasmal Protagonist -- Conteudo de Kingmaker, removido do escopo do construtor por decisao do Igor em 2026-08-01. Nao e lacuna de extracao: os registros ENTRARAM na base e foram removidos de proposito pelo passo `pipeline/remover_kingmaker.py` (build.sh 7h). Sao 125 registros dos livros `Kingmaker Adventure Path`, `Kingmaker Companion Guide` e `Pathfinder Kingmaker` -- a maquinaria de reino (16 pericias de reino, 31 traits de reino/exercito/assentamento, 17 Kingdom Feats) e o conteudo comum publicado nos mesmos livros (7 backgrounds, 14 feats, 23 equipamentos, 6 armas, 10 magias, 1 ritual). A mesa nao usa as regras de reino, e manter o conteudo produzia candidato falso em slot de escolha -- medido em 33 das 34 fixtures do motor. Esta e a UNICA excecao ao principio 4 do README ("nada e descartado") e ela nao se estende a mais nada: ver specs/2026-08-01-remover-kingmaker.md, secao 1.
- - `trait`: 31 de 556 vigentes do AoN nao estao na base -- Army, Beneficial, Building, Camping, Cavalry, Civic -- Conteudo de Kingmaker, removido do escopo do construtor por decisao do Igor em 2026-08-01. Nao e lacuna de extracao: os registros ENTRARAM na base e foram removidos de proposito pelo passo `pipeline/remover_kingmaker.py` (build.sh 7h). Sao 125 registros dos livros `Kingmaker Adventure Path`, `Kingmaker Companion Guide` e `Pathfinder Kingmaker` -- a maquinaria de reino (16 pericias de reino, 31 traits de reino/exercito/assentamento, 17 Kingdom Feats) e o conteudo comum publicado nos mesmos livros (7 backgrounds, 14 feats, 23 equipamentos, 6 armas, 10 magias, 1 ritual). A mesa nao usa as regras de reino, e manter o conteudo produzia candidato falso em slot de escolha -- medido em 33 das 34 fixtures do motor. Esta e a UNICA excecao ao principio 4 do README ("nada e descartado") e ela nao se estende a mais nada: ver specs/2026-08-01-remover-kingmaker.md, secao 1.

## Portao 10 -- cobertura de grants_completos

**PASSOU** -- 0 ocorrencia(s).

- registros SEM resposta de `grants_completos`: **0** de 19958 (0.0%)
- linha de base anterior: 0

## Portao 11 -- campo critico ausente vs build anterior

**PASSOU** -- 0 ocorrencia(s).


