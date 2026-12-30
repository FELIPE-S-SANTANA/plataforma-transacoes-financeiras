"""Testes da silver e da gold com um Spark local."""

import pytest
from pyspark.sql import SparkSession

# step, type, amount, nameOrig, saldo antes, saldo depois, nameDest,
# destino antes, destino depois, isFraud, isFlaggedFraud
PAGAMENTO = ["1", "PAYMENT", "10", "A", "100", "90", "M", "0", "0", "0", "0"]
DEPOSITO = ["1", "CASH_IN", "5", "B", "1", "6", "C", "9", "4", "0", "0"]
FRAUDE = ["2", "TRANSFER", "181", "D", "0", "0", "E", "0", "0", "1", "0"]


@pytest.fixture(scope="module")
def spark():
    sessao = (
        SparkSession.builder.master("local[1]")
        .config("spark.sql.shuffle.partitions", "1")
        .getOrCreate()
    )
    yield sessao
    sessao.stop()


def criar_bronze(spark, linhas):
    from transformacao import silver

    colunas = [*silver.COLUNAS, *silver.METADADOS]
    return spark.createDataFrame([[*linha, "lote", "agora"] for linha in linhas], colunas)


def criar_silver(spark, linhas):
    from transformacao import silver

    return silver.transformar(silver.tipar(criar_bronze(spark, linhas)))


def test_remove_duplicatas(spark):
    assert criar_silver(spark, [PAGAMENTO, PAGAMENTO]).count() == 1


def test_sinaliza_saldo_sem_descartar(spark):
    linhas = criar_silver(spark, [PAGAMENTO, DEPOSITO, FRAUDE]).collect()
    resultado = {linha.tipo: linha.saldo_origem_consistente for linha in linhas}
    assert resultado == {"PAYMENT": True, "CASH_IN": True, "TRANSFER": False}


@pytest.mark.parametrize(
    "posicao, valor, regra",
    [
        (2, "abc", "nulo_valor"),
        (2, "-1", "negativo_valor"),
        (1, "OUTRO", "tipo_desconhecido"),
        (9, "2", "marcador_eh_fraude"),
    ],
)
def test_valor_invalido_interrompe(spark, posicao, valor, regra):
    from transformacao import silver

    linha = list(PAGAMENTO)
    linha[posicao] = valor
    with pytest.raises(ValueError, match=regra):
        silver.validar(silver.tipar(criar_bronze(spark, [linha])))


def test_fraude_por_tipo(spark):
    from transformacao import gold

    df = criar_silver(spark, [PAGAMENTO, FRAUDE])
    resultado = {linha.tipo: linha for linha in gold.fraude_por_tipo(df).collect()}
    assert resultado["TRANSFER"].fraudes == 1
    assert resultado["TRANSFER"].valor_fraude == 181
    assert resultado["PAYMENT"].taxa_fraude == 0


def test_ranking_so_tem_contas_com_fraude(spark):
    from transformacao import gold

    df = criar_silver(spark, [PAGAMENTO, FRAUDE])
    contas = [linha.conta_destino for linha in gold.contas_destino_fraude(df).collect()]
    assert contas == ["E"]
