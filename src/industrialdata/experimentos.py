"""A7: completar la misma agregación en ambos motores. Leer docs/EXPERIMENTOS.md."""
import pandas as pd

def pandas_agregar(df):
    """Solo power; agrupar por machine_id y hora UTC.
    Devolver DataFrame: machine_id, hour (YYYY-MM-DD HH:00:00), mean_power, n.
    n cuenta observaciones. Ordenar machine_id/hour y reiniciar índice.
    """
    cols = ["machine_id", "hour", "mean_power", "n"]
    if df is None or len(df) == 0:
        return pd.DataFrame(columns=cols)

    sub = df[df["variable"] == "power"].copy()
    if len(sub) == 0:
        return pd.DataFrame(columns=cols)

    ts = pd.to_datetime(sub["timestamp_utc"], utc=True)
    sub["hour"] = ts.dt.floor("h").dt.strftime("%Y-%m-%d %H:00:00")

    agg = (
        sub.groupby(["machine_id", "hour"], as_index=False)["value"]
        .agg(mean_power="mean", n="count")
        .sort_values(["machine_id", "hour"], kind="mergesort")
        .reset_index(drop=True)
    )
    return agg[cols]
    raise NotImplementedError('A7 pendiente: pandas_agregar')

def spark_agregar(df):
    """Mismo contrato que pandas_agregar. Recibe Spark DataFrame, devuelve pandas.
    Usar operaciones Spark antes de recoger la agregación con toPandas().
    """
    from pyspark.sql import functions as F

    cols = ["machine_id", "hour", "mean_power", "n"]
    if df is None:
        return pd.DataFrame(columns=cols)

    filtered = df.filter(F.col("variable") == F.lit("power"))
    with_hour = filtered.withColumn(
        "hour",
        F.date_format(
            F.date_trunc("hour", F.to_timestamp(F.col("timestamp_utc"))),
            "yyyy-MM-dd HH:00:00",
        ),
    )

    grouped = (
        with_hour.groupBy("machine_id", "hour")
        .agg(
            F.avg("value").cast("double").alias("mean_power"),
            F.count("*").cast("long").alias("n"),
        )
        .orderBy("machine_id", "hour")
    )

    out = grouped.toPandas()
    if out.empty:
        return pd.DataFrame(columns=cols)
    return out[cols].reset_index(drop=True)
    raise NotImplementedError('A7 pendiente: spark_agregar')
