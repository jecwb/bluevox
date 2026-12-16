# Histórico de versões - Repertório BlueVox

A versão que está no ar aparece no rodapé da página. O commit de cada versão está indicado abaixo, para criar a tag com o mesmo número no GitHub.

## v2.4.0 - 16/12/2026
- Pedal Bluetooth: Page Down/↓ rola a letra e, no fim, mais um toque vai para a próxima música. Page Up/↑ faz o mesmo para trás. → e ← continuam trocando de música direto.
- Modo palco (🎤 Palco): letra grande, cifras em destaque e a próxima música no canto, com o recado dela.
- Metrônomo visual: a borda da tela pisca no tempo, mais forte no tempo 1. Em "Cores e ajustes" dá para deixar só o pisca, sem som.
- Rolagem no ritmo (♪): com o VS tocando, a letra chega ao fim junto com a faixa; sem VS, usa uma estimativa pelo BPM.
- Recado entre músicas (💬 no setlist): aparece no setlist, no topo da letra e no modo palco, e vai junto no setlist da banda.
- Corrigido: desligar o scroll nos primeiros 10 segundos não impede mais que ele volte a rolar sozinho.

## v2.3.0 - 16/12/2026 (commit de81d17)
- Metrônomo com som novo: clique curto tipo bloco de madeira, mais agudo no tempo 1 e com som próprio na pré-contagem.
- Afinadores com notas de referência afinadas em A=440 e timbre de corda, que dá para ouvir no alto-falante do celular. Tocar a mesma corda de novo desliga a nota.

## v2.2.0 - 16/12/2026 (commit 44ea275)
- Setlist: corrigido o erro que trocava as músicas depois de adicionar, renomear, importar ou excluir música. Botões ▲▼ para mudar a ordem.
- "Preparar para o show": baixa todos os VS de uma vez para tocar sem internet.
- Setlist da banda: vai junto no "Exportar Backup" / repertorio.xml e é carregado no Update ou em "Carregar Setlist da Banda".
- Metrônomo firme, sem oscilar quando o celular está ocupado.
- Senha simples opcional (senha.js e gerar-senha.html) e aviso para buscadores não mostrarem a página.
- Removidas cópias antigas da página e um arquivo de teste.

## v2.1.0 - 01/12/2026 (commit bd758d7)
- Versão anterior às melhorias. Guardada também na branch backup-2026-12-16.
