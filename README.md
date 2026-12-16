# Meu armário

Catálogo local de roupas. As fotos originais ficam em `images/<categoria>/`; o processamento cria PNGs com fundo removido em `images/filtered/<categoria>/`.

## Estrutura do projeto

```text
backend/      servidor local e processamento das imagens
frontend/     página, estilos e JavaScript do navegador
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

A rotação é aplicada pelo site a partir de `rotacao_graus`: ângulos positivos giram para a direita e negativos, para a esquerda. Depois de salvar uma alteração no catálogo, a página a detecta automaticamente em até alguns segundos. Não é necessário executar o processador novamente para mudar o ângulo.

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

## Montar um look

Na página, use o botão **Vestir** em uma peça para colocá-la no provador 2D. É possível selecionar uma peça por categoria; ao vestir outra da mesma categoria, ela substitui a anterior. Use **Tirar** ou **Limpar look** para remover peças. O look é temporário e não é salvo ao atualizar a página. A montagem é apenas visual e não representa o caimento real das roupas.

Para rodar os testes:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```