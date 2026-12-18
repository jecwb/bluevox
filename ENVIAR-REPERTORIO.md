# Enviar repertório para a banda

O botão **📤 Enviar repertório para a banda** grava as músicas do aparelho no `repertorio.xml` daqui do GitHub. Depois de alguns minutos, quem abrir a página recebe o aviso de update.

Para isso, cada aparelho que edita precisa da **chave do GitHub da banda**, colada uma vez. A chave fica guardada só naquele aparelho, nunca no repositório.

## 1. Criar a chave (uma vez, por quem cuida da página)

Entre no GitHub com a conta **jecwb**, que é a dona do repositório.

1. Clique na sua foto, no canto de cima, e em **Settings**.
2. No fim do menu da esquerda, clique em **Developer settings**.
3. Abra **Personal access tokens > Fine-grained tokens** e clique em **Generate new token**.
4. Preencha:
   - **Token name:** `Bluevox página`
   - **Resource owner:** `jecwb`
   - **Expiration:** escolha a validade (por exemplo, 1 ano). Anote a data para trocar a chave quando vencer.
   - **Repository access:** **Only select repositories** e escolha `jecwb/bluevox`.
   - **Permissions > Repository permissions > Contents:** **Read and write**. (O "Metadata" fica em leitura sozinho.)
5. Clique em **Generate token** e copie a chave. Ela começa com `github_pat_` e só aparece uma vez.

## 2. Colar no aparelho (uma vez em cada aparelho que edita)

1. Abra a página e toque em **🎨 Cores e ajustes**.
2. Em **Enviar repertório para a banda**, cole a chave e, se quiser, escreva seu nome (ele aparece no histórico do GitHub).
3. Toque em **💾 Guardar**.

Passe a chave para quem edita por mensagem privada, não em grupo. Ela só deixa mexer neste repositório, mas quem tem a chave consegue mudar os arquivos dele.

## 3. Usar

- Edite ou adicione as músicas normalmente e toque em **📤 Enviar repertório para a banda**.
- O app junta com o que já está na banda: se outra pessoa mudou uma música e você mudou outra, as duas mudanças ficam.
- Se a mesma música foi mudada por você e por outra pessoa, o app pergunta qual versão vale.
- Se o seu setlist for diferente do setlist da banda, o app pergunta se é para enviar.
- Antes de gravar, o app mostra o que vai mudar (novas, alteradas, apagadas) e só envia se você confirmar.
- O envio também traz para o seu aparelho o que os outros enviaram.
- Quem editou alguma coisa: envie antes de fazer o **Update do Repertório**, para não perder as suas mudanças.

## Se perder um celular ou a chave vazar

No GitHub, volte em **Settings > Developer settings > Fine-grained tokens**, apague a chave `Bluevox página` e crie outra. A chave antiga para de funcionar na hora.

## Se der erro

- **"errada ou vencida":** a chave venceu ou foi apagada. Crie outra e cole de novo.
- **"não tem permissão para gravar":** a chave foi criada sem **Contents: Read and write**.
- **"não tem acesso ao repositório":** a chave foi criada sem escolher `jecwb/bluevox`.
- **"Outra pessoa enviou agora mesmo":** toque em Enviar de novo.
- Para desfazer um envio errado, o histórico do `repertorio.xml` aqui no GitHub guarda todas as versões.
