import time
from parser import detectar_evento   # função que identifica o tipo de evento numa linha do log
from storage import processar_evento  # função que salva os dados do evento no JSON

# Abre o arquivo de log do servidor Minecraft em modo leitura
with open("../logs/latest.log", "r", encoding="utf-8") as log:
    log.seek(0, 2)  # move o cursor para o final do arquivo, ignorando o histórico antigo

    while True:  # loop infinito — o parser roda enquanto o servidor estiver ligado
        linha = log.readline()  # tenta ler a próxima linha do log

        if linha:  # só processa se uma nova linha foi lida (não está vazia)
            linha = linha.strip()  # remove espaços e quebras de linha nas bordas
            print("LOG:", linha)  # exibe a linha bruta no terminal para acompanhamento

            dados = detectar_evento(linha)  # tenta identificar um evento conhecido nessa linha

            if dados:  # se um evento foi reconhecido, processa e salva os dados
                processar_evento(dados)

        time.sleep(0.1)  # aguarda 100ms antes de tentar ler a próxima linha (evita uso excessivo de CPU)