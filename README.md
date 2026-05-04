# Minecraft Log Parser

Este projeto foi desenvolvido como um estudo pessoal de processamento de logs em tempo real, com foco em análise de dados de servidores Minecraft (Java Edition), parsing de arquivos e estruturação de informações em JSON.

## Funcionalidades

- Processamento de logs em tempo real
- Rastreamento de jogadores por UUID
- Persistência de dados em JSON
- Estrutura modular (parser, storage, main)

### Eventos detectados

| Evento | Dados coletados |
|---|---|
| Login | IP, porta, entity ID, contagem de logins |
| Logoff | Duração da sessão, tempo total online |
| Morte | Contagem de mortes e histórico com causa |
| Advancement | Lista de conquistas desbloqueadas |
| Comando | Frequência de uso por comando |
| Gamemode | Modo de jogo atual |
| OP / DEOP | Status de operador do servidor |

## Estrutura do projeto

```
parser_python/
├── main.py       # Loop principal de leitura do log
├── parser.py     # Regex e detectores de cada evento
├── storage.py    # Lógica de negócio e persistência em JSON
└── users.json    # Banco de dados dos jogadores (gerado automaticamente)
```

## Requisitos

- Python 3.8+
- Servidor Minecraft Java Edition com log em `../logs/latest.log` (relativo ao diretório do script)

Nenhuma dependência externa é necessária — apenas bibliotecas padrão do Python (`re`, `json`, `os`, `time`, `datetime`).

## Como usar

1. Clone o repositório:
   ```bash
   git clone https://github.com/seu-usuario/parser_python.git
   cd parser_python
   ```

2. Certifique-se de que o servidor Minecraft está rodando e o arquivo `latest.log` existe em `../logs/latest.log`.

3. Execute o parser:
   ```bash
   python main.py
   ```

O script ficará rodando em loop, lendo novas linhas do log a cada 100ms e atualizando o `users.json` automaticamente.

## Exemplo de dado salvo

```json
{
    "73670ab6-aeb6-4a4a-8bf2-16bfeeac0c38": {
        "nick": "Mathie",
        "ips": ["127.0.0.1"],
        "logins": 2,
        "primeiro_login": "23:59:01",
        "ultimo_login": "00:06:16",
        "ultimo_logoff": "00:18:06",
        "online": false,
        "tempo_ultima_sessao_segundos": 710,
        "tempo_total_segundos": 710,
        "mortes": 2,
        "historico_mortes": [
            "[00:08:57] Mathiee12 was blown up by Creeper"
        ],
        "conquistas": ["Diamonds!", "Sweet Dreams"],
        "comandos_usados": { "/tp": 6, "/give": 2 },
        "gamemode": "survival",
        "operador": true
    }
}
```

## Como funciona

1. **`main.py`** abre o `latest.log` no final do arquivo e entra em loop, lendo linha por linha.
2. **`parser.py`** testa cada linha contra os padrões regex dos eventos e retorna um dicionário com os dados extraídos.
3. **`storage.py`** recebe o evento, carrega o `users.json`, aplica as atualizações e salva o arquivo.
