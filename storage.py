import json          # para ler e escrever o arquivo JSON
import os            # para verificar se o arquivo já existe no disco
from datetime import datetime  # para calcular a duração das sessões

ARQUIVO_JSON = "users.json"  # nome do arquivo onde os dados dos jogadores são salvos

# Dicionário em memória que mapeia nick -> uuid durante a sessão.
# É necessário porque o evento de UUID chega antes do login,
# então precisamos guardar o UUID temporariamente para usá-lo quando o login chegar.
uuid_cache = {}


# -------------------------
# BASE
# -------------------------

def carregar_usuarios():
    # Lê o arquivo JSON do disco e retorna todos os jogadores salvos.
    # Se o arquivo não existir ou estiver corrompido, retorna um dicionário vazio.
    if os.path.exists(ARQUIVO_JSON):  # verifica se o arquivo existe antes de tentar abrir
        try:
            with open(ARQUIVO_JSON, "r", encoding="utf-8") as f:
                return json.load(f)  # carrega e retorna o conteúdo como dicionário Python
        except:
            return {}  # arquivo corrompido ou inválido — começa do zero

    return {}  # arquivo ainda não existe — primeira execução


def salvar_json(usuarios):
    # Sobrescreve o arquivo JSON com o estado atual de todos os jogadores.
    with open(ARQUIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(usuarios, f, indent=4, ensure_ascii=False)  # indent=4 formata com recuo legível


def criar_usuario(usuario, hora):
    # Cria e retorna o dicionário padrão de um novo jogador com todos os campos zerados.
    return {
        "nick": usuario,                        # nome de exibição atual
        "ips": [],                              # lista de IPs usados para se conectar
        "logins": 0,                            # total de vezes que entrou no servidor
        "primeiro_login": hora,                 # horário do primeiro login registrado
        "ultimo_login": hora,                   # horário do login mais recente
        "ultimo_logoff": None,                  # horário do último logoff (None = ainda não saiu)
        "online": False,                        # indica se o jogador está online agora
        "tempo_ultima_sessao_segundos": 0,      # duração da sessão mais recente em segundos
        "tempo_total_segundos": 0,              # soma de tempo online em todas as sessões
        "porta": None,                          # porta de rede usada na última conexão
        "entity_id": None,                      # ID da entidade no servidor

        # campos de estatísticas adicionais
        "mortes": 0,              # contador de mortes
        "historico_mortes": [],   # lista com as linhas completas de cada morte
        "conquistas": [],         # lista de advancements desbloqueados
        "comandos_usados": {},    # dicionário comando -> quantidade de usos
        "gamemode": "survival",   # modo de jogo atual
        "operador": False         # se o jogador tem permissão de operador
    }


def obter_uuid(usuario):
    # Busca o UUID do jogador no cache em memória pelo nome.
    # Retorna None se o UUID ainda não foi registrado nessa sessão.
    return uuid_cache.get(usuario)


# -------------------------
# EVENTOS
# -------------------------

def processar_evento(dados):
    usuarios = carregar_usuarios()  # carrega o estado atual de todos os jogadores do disco
    tipo = dados["tipo"]            # identifica qual tipo de evento será processado

    # -------------------------
    # UUID
    # -------------------------
    if tipo == "uuid":
        # Armazena o UUID no cache em memória usando o nick como chave.
        # Não salva em JSON porque o UUID é apenas um dado de autenticação temporário;
        # ele será usado quando o evento de login chegar logo em seguida.
        uuid_cache[dados["usuario"]] = dados["uuid"]
        print(f'UUID detectado: {dados["usuario"]}')

    # -------------------------
    # LOGIN
    # -------------------------
    elif tipo == "login":
        usuario = dados["usuario"]
        uuid = obter_uuid(usuario)  # busca o UUID do cache (registrado pelo evento uuid)

        if not uuid:  # se o UUID não está no cache, o evento de autenticação não foi capturado — ignora
            return

        if uuid not in usuarios:  # jogador novo: cria o perfil do zero
            usuarios[uuid] = criar_usuario(usuario, dados["hora"])

        u = usuarios[uuid]  # atalho para o dicionário do jogador

        if dados["ip"] not in u["ips"]:  # adiciona o IP à lista apenas se ainda não estiver registrado
            u["ips"].append(dados["ip"])

        u["nick"] = usuario            # atualiza o nick (pode ter mudado desde o último login)
        u["logins"] += 1               # incrementa o contador de logins
        u["ultimo_login"] = dados["hora"]   # registra o horário deste login
        u["porta"] = dados["porta"]         # atualiza a porta de conexão
        u["entity_id"] = dados["entity_id"] # atualiza o ID da entidade no servidor
        u["online"] = True             # marca o jogador como online

        salvar_json(usuarios)
        print("LOGIN:", usuario)

    # -------------------------
    # LOGOFF
    # -------------------------
    elif tipo == "logoff":
        usuario = dados["usuario"]
        uuid = obter_uuid(usuario)

        if not uuid or uuid not in usuarios:  # jogador desconhecido — ignora
            return

        u = usuarios[uuid]

        # Calcula a duração da sessão subtraindo o horário de login do horário de logoff
        inicio = datetime.strptime(u["ultimo_login"], "%H:%M:%S")  # converte string para objeto datetime
        fim = datetime.strptime(dados["hora"], "%H:%M:%S")

        duracao = int((fim - inicio).total_seconds())  # diferença em segundos (inteiro)

        u["tempo_ultima_sessao_segundos"] = duracao          # duração desta sessão
        u["tempo_total_segundos"] += duracao                 # acumula no tempo total histórico
        u["online"] = False                                  # marca o jogador como offline
        u["ultimo_logoff"] = dados["hora"]                   # registra o horário de saída

        salvar_json(usuarios)
        print("LOGOFF:", usuario)

    # -------------------------
    # COMANDO
    # -------------------------
    elif tipo == "comando":
        usuario = dados["usuario"]
        uuid = obter_uuid(usuario)

        if not uuid or uuid not in usuarios:  # jogador desconhecido — ignora
            return

        u = usuarios[uuid]
        cmd = dados["comando"]  # somente o nome base do comando (ex: /tp)

        if cmd not in u["comandos_usados"]:  # primeiro uso desse comando — inicializa o contador
            u["comandos_usados"][cmd] = 0

        u["comandos_usados"][cmd] += 1  # incrementa a contagem de uso desse comando

        salvar_json(usuarios)
        print("COMANDO:", usuario, cmd)

    # -------------------------
    # CONQUISTA
    # -------------------------
    elif tipo == "advancement":
        usuario = dados["usuario"]
        uuid = obter_uuid(usuario)

        if not uuid or uuid not in usuarios:  # jogador desconhecido — ignora
            return

        u = usuarios[uuid]
        conquista = dados["conquista"]

        if conquista not in u["conquistas"]:  # evita duplicatas na lista de conquistas
            u["conquistas"].append(conquista)

        salvar_json(usuarios)
        print("CONQUISTA:", usuario, conquista)

    # -------------------------
    # GAMEMODE
    # -------------------------
    elif tipo == "gamemode":
        usuario = dados["usuario"]
        uuid = obter_uuid(usuario)

        if not uuid or uuid not in usuarios:  # jogador desconhecido — ignora
            return

        usuarios[uuid]["gamemode"] = dados["modo"]  # sobrescreve com o modo de jogo atual

        salvar_json(usuarios)
        print("GAMEMODE:", usuario, dados["modo"])

    # -------------------------
    # OP
    # -------------------------
    elif tipo == "op":
        usuario = dados["usuario"]
        uuid = obter_uuid(usuario)

        if not uuid or uuid not in usuarios:  # jogador desconhecido — ignora
            return

        usuarios[uuid]["operador"] = True  # marca o jogador como operador do servidor

        salvar_json(usuarios)
        print("OP:", usuario)

    # -------------------------
    # DEOP
    # -------------------------
    elif tipo == "deop":
        usuario = dados["usuario"]
        uuid = obter_uuid(usuario)

        if not uuid or uuid not in usuarios:  # jogador desconhecido — ignora
            return

        usuarios[uuid]["operador"] = False  # remove a permissão de operador do jogador

        salvar_json(usuarios)
        print("DEOP:", usuario)

    # -------------------------
    # MORTE
    # -------------------------
    elif tipo == "morte":
        usuario = dados["usuario"]
        uuid = obter_uuid(usuario)

        if not uuid or uuid not in usuarios:  # jogador desconhecido — ignora
            return

        u = usuarios[uuid]

        u["mortes"] += 1                           # incrementa o contador de mortes
        u["historico_mortes"].append(dados["causa"])  # adiciona a linha completa da morte ao histórico

        salvar_json(usuarios)
        print("MORTE:", usuario)