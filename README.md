
# ReplayPro Free — Gerenciador de Replay Buffer para OBS (Script Python)

Gerencia o **Replay Buffer** com hotkeys, salva clipes com **nomes personalizáveis** e grava **marcadores** (markers) em CSV durante a live.

## Recursos
- Hotkeys: **Salvar Clip**, **Marcar Evento**.
- Arquivo de **marcadores CSV** com: data/hora, cena atual, nome do marcador e caminho do último clip salvo.
- Padrão de nome do arquivo do clip: suportados `{date}`, `{time}`, `{scene}`, `{marker}`.
- Pasta de saída customizável.

## Instalação
1. Em **OBS → Ferramentas → Scripts**.
2. Clique em **+** e selecione `replaypro_free.py`.
3. Ajuste as opções na lateral e **defina as teclas** em **Configurações → Atalhos → Script: ReplayPro Free**.

> É necessário que o **Replay Buffer** esteja habilitado nas Configurações do OBS.

## Uso
- Use a hotkey **Salvar Clip** para fazer o OBS gravar o buffer atual.
- Pressione **Marcar Evento** para registrar um marcador no CSV (útil para editar depois).
- O arquivo CSV é criado na mesma pasta de saída, por padrão `markers.csv`.

## Observações
- O tamanho do replay (duração) é definido nas Configurações do OBS.
- Este script não substitui encoders, apenas **orquestra** o Replay Buffer.

## Licença
MIT.
