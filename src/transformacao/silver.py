"""Transforma a bronze na silver: tipagem, validação e sinalização (ADR 0005)."""

from pyspark.sql import Column, DataFrame, SparkSession
from pyspark.sql import functions as F

CONTA = "sttransacoesfss.dfs.core.windows.net"
ORIGEM = f"abfss://bronze@{CONTA}/delta/transacoes/"
DESTINO = f"abfss://silver@{CONTA}/transacoes/"

# coluna da bronze: (coluna da silver, tipo)
COLUNAS = {
    "step": ("passo", "int"),
    "type": ("tipo", "string"),
    "amount": ("valor", "decimal(18,2)"),
    "nameOrig": ("conta_origem", "string"),
    "oldbalanceOrg": ("saldo_origem_antes", "decimal(18,2)"),
    "newbalanceOrig": ("saldo_origem_depois", "decimal(18,2)"),
    "nameDest": ("conta_destino", "string"),
    "oldbalanceDest": ("saldo_destino_antes", "decimal(18,2)"),
    "newbalanceDest": ("saldo_destino_depois", "decimal(18,2)"),
    "isFraud": ("eh_fraude", "int"),
    "isFlaggedFraud": ("marcada_pelo_sistema", "int"),
}
METADADOS = ["batch_id", "ingested_at"]
TIPOS_VALIDOS = ["CASH_IN", "CASH_OUT", "DEBIT", "PAYMENT", "TRANSFER"]
MARCADORES = ["eh_fraude", "marcada_pelo_sistema"]
TOLERANCIA = 0.01


def tipar(df: DataFrame) -> DataFrame:
    """Renomeia e converte as colunas. Valor que não converte vira nulo."""
    convertidas = [
        F.expr(f"try_cast({origem} as {tipo})").alias(nome)
        for origem, (nome, tipo) in COLUNAS.items()
    ]
    return df.select(*convertidas, *METADADOS)


def regras_bloqueantes() -> dict[str, Column]:
    """Cada regra é uma condição que identifica uma linha inválida."""
    nomes = [nome for nome, _ in COLUNAS.values()]
    nao_negativas = [n for n, t in COLUNAS.values() if t.startswith("decimal")]

    regras = {f"nulo_{n}": F.col(n).isNull() for n in nomes}
    regras |= {f"negativo_{n}": F.col(n) < 0 for n in nao_negativas}
    regras |= {f"marcador_{n}": ~F.col(n).isin(0, 1) for n in MARCADORES}
    regras["tipo_desconhecido"] = ~F.col("tipo").isin(TIPOS_VALIDOS)
    return regras


def validar(df: DataFrame) -> None:
    """Interrompe a carga se alguma regra bloqueante for violada."""
    contagens = [F.count_if(c).alias(n) for n, c in regras_bloqueantes().items()]
    resultado = df.select(*contagens).first().asDict()
    violacoes = {nome: total for nome, total in resultado.items() if total}
    if violacoes:
        raise ValueError(f"Carga interrompida. Linhas inválidas: {violacoes}")


def transformar(df: DataFrame) -> DataFrame:
    """Remove duplicatas, converte marcadores e sinaliza o saldo de origem."""
    originais = [nome for nome, _ in COLUNAS.values()]
    esperado = F.when(
        F.col("tipo") == "CASH_IN", F.col("saldo_origem_antes") + F.col("valor")
    ).otherwise(F.col("saldo_origem_antes") - F.col("valor"))

    df = df.dropDuplicates(originais)
    for nome in MARCADORES:
        df = df.withColumn(nome, F.col(nome) == 1)

    consistente = F.abs(F.col("saldo_origem_depois") - esperado) <= TOLERANCIA
    return df.withColumn("saldo_origem_consistente", consistente).select(
        *originais, "saldo_origem_consistente", *METADADOS
    )


def main() -> None:
    spark = SparkSession.builder.getOrCreate()

    tipada = tipar(spark.read.format("delta").load(ORIGEM))
    validar(tipada)
    transformar(tipada).write.format("delta").mode("overwrite").save(DESTINO)

    silver = spark.read.format("delta").load(DESTINO)
    inconsistentes = F.count_if(~F.col("saldo_origem_consistente"))
    linhas, sem_fechar = silver.select(F.count("*"), inconsistentes).first()
    print(f"linhas={linhas} saldo_nao_fecha={sem_fechar}")


if __name__ == "__main__":
    main()