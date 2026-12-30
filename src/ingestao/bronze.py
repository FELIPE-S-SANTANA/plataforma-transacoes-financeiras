"""Carga do CSV do PaySim para a camada bronze, em Delta (ADR 0004)."""

import uuid

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

CONTEINER = "abfss://bronze@sttransacoesfss.dfs.core.windows.net"
ORIGEM = f"{CONTEINER}/raw/paysim/PS_20174392719_1491204439457_log.csv"
DESTINO = f"{CONTEINER}/delta/transacoes/"


def ler_csv(spark: SparkSession, caminho: str) -> DataFrame:
    """Lê o CSV com cabeçalho, mantendo todas as colunas como texto."""
    return spark.read.option("header", True).csv(caminho)


def adicionar_metadados(df: DataFrame, batch_id: str) -> DataFrame:
    """Acrescenta a identificação e o momento da carga."""
    return df.withColumn("batch_id", F.lit(batch_id)).withColumn(
        "ingested_at", F.current_timestamp()
    )


def gravar_bronze(df: DataFrame, destino: str) -> None:
    """Sobrescreve a tabela, para que reexecutar não duplique linhas."""
    df.write.format("delta").mode("overwrite").save(destino)


def main() -> None:
    spark = SparkSession.builder.getOrCreate()
    batch_id = str(uuid.uuid4())

    df = adicionar_metadados(ler_csv(spark, ORIGEM), batch_id)
    gravar_bronze(df, DESTINO)

    linhas = spark.read.format("delta").load(DESTINO).count()
    print(f"batch_id={batch_id} linhas={linhas}")


if __name__ == "__main__":
    main()