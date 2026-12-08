import banco


def para_decimal(coluna):
    return (
        f"CAST(REPLACE(REPLACE(NULLIF(TRIM({coluna}), ''), '.', ''), ',', '.') "
        f"AS DECIMAL(10,2))"
    )


def para_data(coluna):
    return f"TO_DATE(NULLIF(TRIM({coluna}), ''), 'DD/MM/YYYY')"


LIMPAR_SILVER = (
    "TRUNCATE TABLE silver_trecho, silver_passagem, silver_pagamento, silver_viagem "
    "RESTART IDENTITY CASCADE"
)

SQL_VIAGEM = f"""
INSERT INTO silver_viagem (
    id_viagem, num_proposta, situacao, viagem_urgente,
    cod_orgao_superior, nome_orgao_superior,
    nome_viajante, cargo, data_inicio, data_fim, destinos, motivo,
    valor_diarias, valor_passagens, valor_devolucao, valor_outros_gastos
)
SELECT
    id_viagem, num_proposta, situacao, viagem_urgente,
    cod_orgao_superior, nome_orgao_superior,
    nome_viajante, cargo,
    {para_data("data_inicio")},
    {para_data("data_fim")},
    destinos, motivo,
    {para_decimal("valor_diarias")},
    {para_decimal("valor_passagens")},
    {para_decimal("valor_devolucao")},
    {para_decimal("valor_outros_gastos")}
FROM raw_viagem
ON CONFLICT (id_viagem) DO NOTHING
"""

SQL_PAGAMENTO = f"""
INSERT INTO silver_pagamento (
    id_viagem, num_proposta, nome_orgao_pagador, nome_ug_pagadora, tipo_pagamento, valor
)
SELECT
    id_viagem, num_proposta, nome_orgao_pagador, nome_ug_pagadora, tipo_pagamento,
    {para_decimal("valor")}
FROM raw_pagamento
WHERE id_viagem IN (SELECT id_viagem FROM silver_viagem)
"""

SQL_PASSAGEM = f"""
INSERT INTO silver_passagem (
    id_viagem, meio_transporte,
    pais_origem_ida, uf_origem_ida, cidade_origem_ida,
    pais_destino_ida, uf_destino_ida, cidade_destino_ida,
    valor_passagem, taxa_servico, data_emissao
)
SELECT
    id_viagem, meio_transporte,
    pais_origem_ida, uf_origem_ida, cidade_origem_ida,
    pais_destino_ida, uf_destino_ida, cidade_destino_ida,
    {para_decimal("valor_passagem")},
    {para_decimal("taxa_servico")},
    {para_data("data_emissao")}
FROM raw_passagem
WHERE id_viagem IN (SELECT id_viagem FROM silver_viagem)
"""

SQL_TRECHO = f"""
INSERT INTO silver_trecho (
    id_viagem, sequencia_trecho,
    origem_data, origem_uf, origem_cidade,
    destino_data, destino_uf, destino_cidade,
    meio_transporte, numero_diarias
)
SELECT
    id_viagem,
    CAST(NULLIF(TRIM(sequencia_trecho), '') AS INT),
    {para_data("origem_data")}, origem_uf, origem_cidade,
    {para_data("destino_data")}, destino_uf, destino_cidade,
    meio_transporte,
    {para_decimal("numero_diarias")}
FROM raw_trecho
WHERE id_viagem IN (SELECT id_viagem FROM silver_viagem)
"""

SQL_CALCULOS = """
UPDATE silver_viagem
SET valor_total = COALESCE(valor_diarias, 0)
                + COALESCE(valor_passagens, 0)
                + COALESCE(valor_outros_gastos, 0)
                - COALESCE(valor_devolucao, 0),
    duracao_dias = (data_fim - data_inicio)
"""


def main():
    conexao = None
    try:
        conexao = banco.conectar()
        banco.executar(conexao, LIMPAR_SILVER)
        for nome, sql in (
            ("silver_viagem", SQL_VIAGEM),
            ("silver_pagamento", SQL_PAGAMENTO),
            ("silver_passagem", SQL_PASSAGEM),
            ("silver_trecho", SQL_TRECHO),
        ):
            banco.executar(conexao, sql)
            print(f"{nome}: OK")
        banco.executar(conexao, SQL_CALCULOS)
        print("Camada SILVER concluida.")
    except Exception as erro:
        print(f"Erro na transformacao: {erro}")
        raise
    finally:
        if conexao is not None:
            conexao.close()


if __name__ == "__main__":
    main()
