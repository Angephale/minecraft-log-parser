import re

# -------------------------
# REGEX DOS EVENTOS
# -------------------------

padrao_uuid = re.compile(
    r"\[(\d{2}:\d{2}:\d{2})\] \[User Authenticator.*?\]: UUID of player (.+?) is ([a-f0-9\-]+)"
)

padrao_login = re.compile(
    r"\[(\d{2}:\d{2}:\d{2})\] \[Server thread/INFO\]: ([^\[]+)\[/([\d\.]+):(\d+)\] logged in with entity id (\d+)"
)

padrao_logoff = re.compile(
    r"\[(\d{2}:\d{2}:\d{2})\] \[Server thread/INFO\]: (.*?) left the game$"
)

padrao_comando = re.compile(
    r"\[(\d{2}:\d{2}:\d{2})\] \[Server thread/INFO\]: (.+?) issued server command: (/.+)"
)

padrao_advancement = re.compile(
    r"\[(\d{2}:\d{2}:\d{2})\] \[Server thread/INFO\]: (.+?) has made the advancement \[(.+)\]"
)

padrao_op = re.compile(
    r"\[(\d{2}:\d{2}:\d{2})\] \[Server thread/INFO\]: Made (.+?) a server operator"
)

padrao_deop = re.compile(
    r"\[(\d{2}:\d{2}:\d{2})\] \[Server thread/INFO\]: Made (.+?) no longer a server operator"
)

padrao_gamemode = re.compile(
    r"\[(\d{2}:\d{2}:\d{2})\] \[Server thread/INFO\]: \[(.+?): Set own game mode to (.+?) Mode\]"
)

padrao_morte = re.compile(
    r"\[(\d{2}:\d{2}:\d{2})\] \[Server thread/INFO\]: (.+?) (was .+|fell .+|drowned|burned .+|starved .+|hit the ground .+|tried to swim .+)"
)

# -------------------------
# DETECTORES
# -------------------------
# Cada função abaixo testa uma linha do log contra o seu padrão regex.
# Se der match, retorna um dicionário com os dados extraídos. Caso contrário, retorna None.

def detectar_uuid(linha):
    m = padrao_uuid.search(linha)  # tenta encontrar o padrão de UUID na linha
    if m:
        return {
            "tipo": "uuid",
            "hora": m.group(1),       # grupo 1: horário no formato HH:MM:SS
            "usuario": m.group(2).strip(),  # grupo 2: nome do jogador
            "uuid": m.group(3)        # grupo 3: UUID do jogador
        }


def detectar_login(linha):
    m = padrao_login.search(linha)  # tenta encontrar o padrão de login na linha
    if m:
        return {
            "tipo": "login",
            "hora": m.group(1),            # grupo 1: horário
            "usuario": m.group(2).strip(), # grupo 2: nome do jogador
            "ip": m.group(3),              # grupo 3: endereço IP do jogador
            "porta": m.group(4),           # grupo 4: porta de conexão
            "entity_id": m.group(5)        # grupo 5: ID da entidade no servidor
        }


def detectar_logoff(linha):
    m = padrao_logoff.search(linha)  # tenta encontrar o padrão de saída do servidor
    if m:
        return {
            "tipo": "logoff",
            "hora": m.group(1),            # grupo 1: horário
            "usuario": m.group(2).strip()  # grupo 2: nome do jogador
        }


def detectar_comando(linha):
    m = padrao_comando.search(linha)  # tenta encontrar o padrão de comando executado
    if m:
        comando_completo = m.group(3).strip()    # grupo 3: comando com todos os argumentos (ex: /tp 0 64 0)
        comando_base = comando_completo.split()[0]  # extrai apenas o comando base sem argumentos (ex: /tp)

        return {
            "tipo": "comando",
            "hora": m.group(1),             # grupo 1: horário
            "usuario": m.group(2).strip(),  # grupo 2: nome do jogador
            "comando": comando_base,         # somente o nome do comando (para agrupar estatísticas)
            "completo": comando_completo     # comando completo com argumentos
        }


def detectar_advancement(linha):
    m = padrao_advancement.search(linha)  # tenta encontrar o padrão de conquista desbloqueada
    if m:
        return {
            "tipo": "advancement",
            "hora": m.group(1),             # grupo 1: horário
            "usuario": m.group(2).strip(),  # grupo 2: nome do jogador
            "conquista": m.group(3).strip() # grupo 3: nome da conquista
        }


def detectar_op(linha):
    m = padrao_op.search(linha)  # tenta encontrar o padrão de promoção a operador
    if m:
        return {
            "tipo": "op",
            "hora": m.group(1),            # grupo 1: horário
            "usuario": m.group(2).strip()  # grupo 2: nome do jogador promovido
        }


def detectar_deop(linha):
    m = padrao_deop.search(linha)  # tenta encontrar o padrão de remoção de operador
    if m:
        return {
            "tipo": "deop",
            "hora": m.group(1),            # grupo 1: horário
            "usuario": m.group(2).strip()  # grupo 2: nome do jogador rebaixado
        }


def detectar_gamemode(linha):
    m = padrao_gamemode.search(linha)  # tenta encontrar o padrão de troca de modo de jogo
    if m:
        return {
            "tipo": "gamemode",
            "hora": m.group(1),             # grupo 1: horário
            "usuario": m.group(2).strip(),  # grupo 2: nome do jogador
            "modo": m.group(3).strip().lower()  # grupo 3: modo de jogo em letras minúsculas (ex: survival)
        }


def detectar_morte(linha):
    m = padrao_morte.search(linha)  # tenta encontrar o padrão de mensagem de morte
    if m:
        return {
            "tipo": "morte",
            "hora": m.group(1),             # grupo 1: horário
            "usuario": m.group(2).strip(),  # grupo 2: nome do jogador que morreu
            "causa": linha                  # linha inteira como causa (contém a descrição completa da morte)
        }


# -------------------------
# LISTA DE EVENTOS
# -------------------------

EVENTOS = [
    detectar_uuid,
    detectar_login,
    detectar_logoff,
    detectar_comando,
    detectar_advancement,
    detectar_op,
    detectar_deop,
    detectar_gamemode,
    detectar_morte
]

# -------------------------
# FUNÇÃO PRINCIPAL
# -------------------------

def detectar_evento(linha):
    for detector in EVENTOS:
        dados = detector(linha)

        if dados:
            return dados

    return None