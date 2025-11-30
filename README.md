Tennis Analyzer
===============

Projeto de visao computacional para detectar e recortar automaticamente saques de tenis a partir de um unico video. O script `servecut.py` utiliza MediaPipe Pose para identificar o movimento do atleta e salvar tanto o clipe do saque quanto os pontos de articulacao para analise posterior.

Recursos
--------
- Detecao de saques usando a sequencia de tres condicoes baseadas em articulacoes (mao, cotovelo e ombro).
- Corte automatico dos ultimos quatro segundos relacionados ao saque identificado.
- Exportacao dos quadros com landmarks em arquivos pickle para processamento adicional.
- Visualizacao ao vivo do video com os landmarks desenhados para validacao rapida.

Requisitos
----------
- Python 3.12 ou superior.
- OpenCV (opencv-python) para manipulacao de video e exibicao.
- MediaPipe para estimativa de pose corporal.

Instalacao
----------
1. Criar e ativar um ambiente virtual (opcional, mas recomendado):
	```cmd
	python -m venv .venv
	.venv\Scripts\activate
	```
2. Instalar as dependencias definidas no `pyproject.toml`:
	```cmd
	pip install -e .
	```

Como usar
---------
1. Coloque o arquivo de video desejado na pasta raiz do projeto e atualize a variavel `file_name` em `servecut.py` se necessario.
2. Execute o script:
	```cmd
	python servecut.py
	```
3. O script cria automaticamente as pastas `serve/` (videos recortados) e `landmarks/` (arquivos pickle) caso nao existam.
4. Pressione a tecla `q` na janela do video para encerrar a aplicacao manualmente.

Saida gerada
------------
- `serve/<nome_do_video>_<n>.mp4`: clipes de aproximadamente quatro segundos contendo cada saque detectado.
- `landmarks/landmarks_<nome_do_video>_<n>.pickle`: lista serializada com os landmarks de pose para cada quadro relacionado ao saque.

Personalizacao
--------------
- Ajuste o tamanho da janela deslizante alterando a constante `seconds`.
- Modifique os limiares de confianca (`min_detection_confidence`, `min_tracking_confidence` e `min_visibility`) para se adequar a videos com iluminacao ou resolucao diferente.
- Atualize as condicoes de deteccao se quiser detectar outros gestos ou fases do saque.

Solucoes de problemas
---------------------
- `FileNotFoundError`: verifique se o video informado em `file_name` existe.
- `TypeError` ao salvar landmarks: certifique-se de estar utilizando a versao atual do script, que converte os landmarks para estruturas Python serializaveis.
- Baixo desempenho: reduza `STANDARD_WIDTH` e `STANDARD_HEIGHT` ou teste um `model_complexity` menor.

Etapas futuras sugeridas
------------------------
- Implementar interface grafica para selecionar videos e visualizar estatisticas.
- Adicionar normalizacao de nomes de arquivos para remover caracteres especiais automaticamente.
- Integrar um painel de analise com graficos ou exportacao para formatos adicionais (CSV, JSON).
