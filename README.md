# Roadmap: Engenheiro de IA (site com banco de dados)

Checklist de estudos que salva tudo num banco SQLite: tópicos marcados, tópicos que você adicionou e as horas estudadas.

## Arquivos
- `app.py`: servidor (Flask) e banco de dados
- `static/index.html`: a página
- `data/roadmap.db`: o banco (é criado sozinho na primeira vez que o servidor roda)

## Rodar no seu computador
1. Instale o Python 3.10 ou mais novo.
2. Dentro da pasta do projeto: `pip install -r requirements.txt`
3. Rode: `python app.py` (Windows, com senha: `set APP_PASSWORD=minhasenha` e depois `python app.py`)
4. Abra http://localhost:5000

## Hospedar
O site precisa de um servidor Python e de um **disco que não apaga** (o banco é um arquivo).
Hospedagens grátis que apagam o disco a cada deploy (muitos planos gratuitos do Render e do Railway, por exemplo) vão perder seus dados, a não ser que você use um volume/disco persistente.
Uma opção simples pra começar é o PythonAnywhere, que mantém seus arquivos. Siga o guia deles pra "web app com Flask" e use o `app.py` como aplicação.

**Defina a senha:** crie a variável `APP_PASSWORD` no servidor. Sem ela, qualquer pessoa com o link pode mexer nos seus dados. Com ela, o navegador pede login (usuário: qualquer um, senha: a sua). Use sempre o endereço com `https://`.

Se quiser o banco em outra pasta (por exemplo, um volume persistente), defina `DB_PATH`, como `/dados/roadmap.db`.

## Backup
Copie o arquivo `data/roadmap.db` de vez em quando. Ele tem tudo.

## Mudar os tópicos
Os tópicos ficam na lista `D` dentro do `<script>` de `static/index.html`. Você marca o progresso pelo texto do tópico, então se renomear um, ele aparece como não concluído.
