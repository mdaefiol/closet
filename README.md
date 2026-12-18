# Meu armário

Catálogo local de roupas. As fotos originais ficam em `images/<categoria>/`; o processamento cria PNGs com fundo removido em `images/filtered/<categoria>/`.

## Estrutura do projeto

```text
backend/      servidor local, processamento das imagens e guia do boneco
frontend/     página, estilos e JavaScript do navegador
frontend/assets/  boneco 2D (SVG/PNG) e guia para Procreate
data/         catálogo em JSON
images/       fotos originais e imagens tratadas
tests/        testes do processamento de imagens
```

## Preparar o processamento de imagens

No PowerShell, na pasta do projeto, crie um ambiente Python e instale as dependências:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Para cada peça em `data/catalogo.json`, informe `imagem_original`, `imagem_filtrada` e `rotacao_graus`. O processamento remove o fundo e centraliza a peça em uma imagem PNG transparente de 1024 × 1024. Os originais não são alterados.

A rotação é aplicada pelo site a partir de `rotacao_graus`: ângulos positivos giram para a direita e negativos, para a esquerda. O campo `escala_roupa` controla o tamanho da peça **no provador**: `1` mantém o tamanho padrão, `0.7` deixa a peça 30% menor e `1.2` aumenta 20%. O valor precisa estar entre `0.1` e `3`.

Os campos `posicao_x` e `posicao_y` movem a peça no provador, em porcentagem do boneco. `0` mantém a posição padrão da categoria; valores positivos movem para a direita/baixo e negativos para a esquerda/cima. Por exemplo, `"posicao_x": -4` e `"posicao_y": 6` deslocam a peça 4% à esquerda e 6% para baixo. O intervalo aceito é de `-100` a `100`.

Ajuste esses valores de cada peça em `data/catalogo.json` até o encaixe ficar bom. Depois de salvar uma alteração no catálogo, a página a detecta automaticamente em até alguns segundos. Não é necessário executar o processador novamente para mudar ângulo, escala ou posição.

Execute o processamento com:

```powershell
.\.venv\Scripts\python.exe -m backend.process_images
```

Na primeira execução, o modelo leve de remoção de fundo é baixado para uso local. As fotos são processadas no computador.

## Executar

Na pasta do projeto, inicie o servidor local com:

```powershell
.\.venv\Scripts\python.exe -m backend.server
```

Abra `http://127.0.0.1:8000` no navegador. O servidor usa a biblioteca padrão do Python e, por padrão, aceita conexões apenas do próprio computador. Para encerrá-lo, pressione `Ctrl+C` no terminal.

## Abrir no iPad ou celular (mesmo Wi-Fi)

Inicie o servidor com o modo rede local:

```powershell
.\.venv\Scripts\python.exe -m backend.server --wifi
```

Ele imprime os IPs do computador, por exemplo `http://192.168.1.12:8000`. Abra esse endereço no Safari do iPad ou no navegador do celular. O computador e o dispositivo precisam estar na mesma Wi-Fi. Se o Windows perguntar sobre o firewall, permita o acesso em **Redes privadas** e negue em redes públicas.

Sem `--wifi`, o servidor continua acessível somente no próprio computador.

## Trocar o boneco 2D pelo seu desenho

O boneco do provador vem de `frontend/assets/boneco.svg`. Para usar um boneco desenhado por você no Procreate:

1. Crie uma imagem transparente com a proporção **360 × 500** (por exemplo, 1080 × 1500 px). Use `frontend/assets/guia-procreate.png` como referência: ela mostra o contorno do corpo e os retângulos tracejados onde o site coloca cada categoria (verde: blusa; azul: parte de baixo; laranja: sapatos; roxo: bolsa). A guia também pode ser vista em `http://127.0.0.1:8000/assets/guia-procreate.png`.
2. Exporte como PNG com fundo transparente e salve como `frontend/assets/boneco.png`.
3. Volte à aba do navegador: a página troca o SVG pelo seu desenho automaticamente. Se você apagar o PNG, o boneco padrão volta.

As roupas continuam sendo sobrepostas pelo site nas mesmas posições, então desenhe apenas o corpo. Para gerar a guia novamente:

```powershell
.\.venv\Scripts\python.exe -m backend.make_guide
```

## Montar um look

Na página, use o botão **Vestir** em uma peça para colocá-la no provador 2D. É possível selecionar uma peça por categoria; ao vestir outra da mesma categoria, ela substitui a anterior. Use **Tirar** ou **Limpar look** para remover peças. O look é temporário e não é salvo ao atualizar a página. A montagem é apenas visual e não representa o caimento real das roupas.

Para rodar os testes:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```