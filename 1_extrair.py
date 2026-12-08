import zipfile
import gdown
import pandas as pd
import banco
import config


def baixar_zip():
    config.PASTA_DADOS.mkdir(exist_ok=True)
    destino = config.PASTA_DADOS / "bases.zip"
    if not destino.exists():
        gdown.download(id=config.DRIVE_FILE_ID, output=str(destino), quiet=False)
    return destino


def carregar_csv(conexao, zip_aberto, nome_csv, tabela):
    banco.executar(conexao, f"TRUNCATE TABLE {tabela}")
    total = 0
    with zip_aberto.open(nome_csv) as arquivo:
        pedacos = pd.read_csv(
            arquivo,
            sep=config.CSV_SEPARADOR,
            encoding=config.CSV_ENCODING,
            dtype=str,
            keep_default_na=False,
            chunksize=config.TAMANHO_BLOCO,
        )
        for pedaco in pedacos:
            linhas = pedaco.values.tolist()
            marcadores = ", ".join(["%s"] * len(pedaco.columns))
            comando = f"INSERT INTO {tabela} VALUES ({marcadores})"
            banco.inserir_em_lote(conexao, comando, linhas)
            total += len(linhas)
    print(f"{tabela}: {total} linhas carregadas")


def main():
    conexao = None
    try:
        conexao = banco.conectar()
        caminho_zip = baixar_zip()
        with zipfile.ZipFile(caminho_zip) as zip_aberto:
            for item in config.ARQUIVOS.values():
                carregar_csv(conexao, zip_aberto, item["csv"], item["tabela_raw"])
        print("Camada RAW concluida.")
    except Exception as erro:
        print(f"Erro na extracao: {erro}")
        raise
    finally:
        if conexao is not None:
            conexao.close()


if __name__ == "__main__":
    main()
