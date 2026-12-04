# Execução local

Instale Docker com Compose e Python 3 no host. No WSL, habilite a integração do Docker Desktop com o Ubuntu. Execute os comandos na raiz do repositório.

```bash
cp -n .env.example .env
curl -fL https://www.kaggle.com/api/v1/datasets/download/olistbr/brazilian-ecommerce -o /tmp/olist.zip
python3 -m zipfile -e /tmp/olist.zip data
docker compose up -d --build
docker compose logs -f airflow
```

Se o Kaggle pedir autenticação, baixe o ZIP pela página da base e extraia os CSVs diretamente em `data/`. O primeiro build precisa de internet. Quando o Airflow estiver pronto, use Ctrl+C para sair dos logs. Para executar a DAG com suas duas tarefas e acompanhar o resultado no terminal:

```bash
docker compose exec airflow airflow dags test olist_analytics
```

Para disparar pelo agendador, abra o Airflow em http://localhost:8080, ative a DAG e clique em Trigger DAG. O usuário é `admin`. A senha do modo standalone fica em `docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt`.

## Painel

Abra http://localhost:3000, crie o administrador e adicione uma conexão PostgreSQL chamada **Olist**. Use host `postgres`, porta `5432`, banco `olist`, usuário `metabase` e a senha `METABASE_PASSWORD` do .env. Na configuração local padrão ela é `olist_metabase`. Escolha o schema `gold` se quiser restringir a sincronização. Na raiz do repositório, rode:

```bash
python3 -m pipeline.dashboard
```

Informe o e-mail e a senha do administrador do Metabase. O script imprime o endereço do painel. Se alterar a porta, defina `METABASE_URL` antes de rodar o comando. Use uma instância dedicada ao projeto: o script mantém o layout do painel e as perguntas com os nomes definidos no código.

## Conferência e encerramento

```bash
docker compose exec postgres psql -U olist -d olist -c 'select * from gold.sales_monthly order by month_start;'
docker compose exec postgres psql -U olist -d olist -c 'select table_name, row_count, loaded_at from bronze.loads order by table_name;'
docker compose down
```

Os volumes preservam o banco e o painel entre execuções. No primeiro uso, o PostgreSQL cria os bancos do Airflow e do Metabase. As senhas de inicialização do .env devem ser definidas antes da criação dos volumes. Use uma senha alfanumérica para o warehouse, pois ela faz parte da URL de conexão do Airflow.

## Testes

Em um ambiente Python 3.11, execute `python -m pip install -r requirements.txt pytest` e `python -m pytest -q`. Para o teste de integração, use um banco exclusivo de teste e exporte as variáveis `WAREHOUSE_HOST`, `WAREHOUSE_PORT`, `WAREHOUSE_DB`, `WAREHOUSE_USER`, `WAREHOUSE_PASSWORD` e `RUN_INTEGRATION=1`. Esse teste substitui os dados do banco indicado por uma amostra sintética. O workflow em `.github/workflows/ci.yml` cria um serviço PostgreSQL descartável para essa finalidade.
