"""Agregações da silver para o dashboard (ADR 0004)."""

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

CONTA = "sttransacoesfss.dfs.core.windows.net"
ORIGEM = f"abfss://silver@{CONTA}/transacoes/"
DESTINO = f"abfss://gold@{CONTA}"

FRAUDES = F.count_if(F.col("eh_fraude")).alias("fraudes")
VALOR_FRAUDE = F.sum(F.when(F.col("eh_fraude"), F.col("valor")).otherwise(0)).alias(
    "valor_fraude"
)


def fraude_por_tipo(df: DataFrame) -> DataFrame:
    return (
        df.groupBy("tipo")
        .agg(
            F.count("*").alias("transacoes"),
            FRAUDES,
            F.sum("valor").alias("valor_total"),
            VALOR_FRAUDE,
        )
        .withColumn("taxa_fraude", F.col("fraudes") / F.col("transacoes"))
    )


def volume_por_hora(df: DataFrame) -> DataFrame:
    return df.groupBy("passo").agg(
        F.count("*").alias("transacoes"),
        F.sum("valor").alias("valor_total"),
        FRAUDES,
    )


def contas_destino_fraude(df: DataFrame, limite: int = 100) -> DataFrame:
    return (
        df.where("eh_fraude")
        .groupBy("conta_destino")
        .agg(F.count("*").alias("fraudes"), F.sum("valor").alias("valor_fraude"))
        .orderBy(F.desc("fraudes"), F.desc("valor_fraude"), "conta_destino")
        .limit(limite)
    )


def main() -> None:
    spark = SparkSession.builder.getOrCreate()
    silver = spark.read.format("delta").load(ORIGEM)

    tabelas = {
        "fraude_por_tipo": fraude_por_tipo(silver),
        "volume_por_hora": volume_por_hora(silver),
        "contas_destino_fraude": contas_destino_fraude(silver),
    }
    for nome, tabela in tabelas.items():
        caminho = f"{DESTINO}/{nome}/"
        tabela.write.format("delta").mode("overwrite").save(caminho)
        linhas = spark.read.format("delta").load(caminho).count()
        print(f"{nome}: {linhas} linhas")

    totais = spark.read.format("delta").load(f"{DESTINO}/fraude_por_tipo/")
    totais.agg(F.sum("transacoes"), F.sum("fraudes")).show()


if __name__ == "__main__":
    main()