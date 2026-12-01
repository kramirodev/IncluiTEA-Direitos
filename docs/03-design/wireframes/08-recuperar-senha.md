# Tela 8 - Recuperar senha

> RF03 · RN09 · `design-system.md` §6.1, §6.2, §6.6, §10.4
> Rotas propostas: `/recuperar-senha` e `/redefinir-senha` (a confirmar em T-027). Duas etapas, o mesmo layout do login.

## 1. Objetivo

Deixar a pessoa voltar à conta sem atendimento manual e **sem revelar quem tem conta**. A resposta é a mesma exista ou não o e-mail. O link é de uso único e vale por pouco tempo.

## 2. Hierarquia

**Etapa 1 - pedir o link**

1. `h1` "Recuperar senha"
2. Uma frase de apoio
3. Campo de e-mail
4. Ação "Enviar link"
5. Volta para o login
6. Aviso de que a resposta é genérica

**Etapa 2 - criar a nova senha**

1. `h1` "Criar nova senha"
2. Campo de senha + "Mostrar"
3. Ajuda da senha
4. Ação "Salvar nova senha"
5. Aviso de link de uso único

## 3. Estrutura em 360 px - pedir o link

```text
+--------------------------------------+
| IncluiTEA                            |
+--------------------------------------+
|                                      |
|  Recuperar senha                     |
|  Vamos enviar um link para você      |
|  criar uma nova senha.               |
|                                      |
|  E-mail                              |
|  +--------------------------------+  |
|  |                                |  |
|  +--------------------------------+  |
|  Use o e-mail da sua conta.          |
|                                      |
|  +--------------------------------+  |
|  |          Enviar link           |  |  <- acento
|  +--------------------------------+  |
|                                      |
|  [Voltar para entrar]                |
|                                      |
|  (i) Por segurança, não dizemos se   |
|  um e-mail tem conta.                |
|                                      |
|  Projeto acadêmico. Não é do governo.|
+--------------------------------------+
```

- Sem `autofocus`: o teclado abriria por cima do campo e do título.
- "Voltar para entrar" é link de 44 px, não botão secundário.
- O aviso de segurança prepara a resposta genérica; não é detalhe técnico.

## 4. Estrutura - resposta genérica (sucesso)

```text
|  Confira seu e-mail                  |
|                                      |
|  Se este e-mail tiver uma conta,     |
|  enviamos um link para criar uma     |
|  nova senha.                         |
|                                      |
|  O link vale por pouco tempo e só    |
|  pode ser usado uma vez.             |
|  Confira também a pasta de spam.     |
|                                      |
|  +--------------------------------+  |
|  |       Voltar para entrar       |  |  <- acento
|  +--------------------------------+  |
```

- **Mesma tela, mesmo texto e mesmo tempo** para conta existente e inexistente. Não diga "e-mail não encontrado".
- Não ofereça "reenviar" imediatamente; o servidor aplica limite de tentativas invisível. Se a pessoa voltar ao formulário, o pedido é novo.
- Não exiba o e-mail digitado em texto na resposta; ele não deve ficar visível em celular compartilhado.

## 5. Estrutura em 360 px - criar nova senha

```text
+--------------------------------------+
| IncluiTEA                            |
+--------------------------------------+
|                                      |
|  Criar nova senha                    |
|  Escolha uma senha nova para sua     |
|  conta.                              |
|                                      |
|  Nova senha                          |
|  +--------------------------------+  |
|  |                                |  |
|  +--------------------------------+  |
|  [Mostrar]                           |
|  Use pelo menos 8 caracteres.        |
|                                      |
|  +--------------------------------+  |
|  |       Salvar nova senha        |  |  <- acento
|  +--------------------------------+  |
|                                      |
|  (i) Este link só pode ser usado uma |
|  vez.                                |
+--------------------------------------+
```

- **Sem confirmação de senha.** "Mostrar" permite conferir sem redigitar (SC 3.3.7).
- A política de 8 caracteres é provisória até o backend fechar a regra (DSN-11). Se mudar, mude aqui e na validação.
- O token vem na URL, nunca em campo visível. A página usa `Referrer-Policy: no-referrer`; o token não entra em log nem em título.
- Sem nome, iniciais ou e-mail na tela de redefinição.

## 6. Estrutura - link inválido, expirado ou já usado

```text
|  (!) Este link não vale mais.        |
|  Ele pode ter expirado ou já ter     |
|  sido usado.                         |
|                                      |
|  +--------------------------------+  |
|  |        Pedir novo link         |  |  <- acento
|  +--------------------------------+  |
|  [Voltar para entrar]                |
```

- Um único texto para os três casos. Não diga qual falhou.
- "Pedir novo link" volta ao formulário com o campo vazio.
- O link usado é invalidado no servidor; recarregar não reabre o formulário.

## 7. Comportamento

| # | Situação | Comportamento |
|---|---|---|
| A1 | Enviar | Valida o formato do e-mail no cliente e no servidor; botão "Enviando..." com `aria-busy="true"`; segundo toque é ignorado. |
| A2 | Resposta | Sempre a mesma tela de "Confira seu e-mail", com o mesmo tempo de resposta. Nada de mensagem específica por conta. |
| A3 | Conta inexistente | Nenhum e-mail é enviado; a resposta é idêntica. O evento é registrado sem o e-mail completo. |
| A4 | E-mail sem formato | "Confira o e-mail. Ele precisa ter @ e um ponto depois." O foco vai ao campo. |
| A5 | Link aberto | Valida o token antes de mostrar o formulário; token inválido cai na seção 6. |
| A6 | Salvar senha | Valida a política; salva com Argon2id pelo backend; invalida o token; vai ao login com "Senha alterada. Entre com a nova senha." |
| A7 | Senha curta | "Use pelo menos 8 caracteres." Sem culpa e sem revelar a senha. |
| A8 | Link reusado | Seção 6. O token de uso único não volta a valer. |
| A9 | Voltar do navegador | Não reenvia o POST; mostra o formulário vazio ou a seção 6. |
| A10 | Serviço de e-mail desligado | A resposta continua genérica. Sem serviço configurado, o link não é enviado; o procedimento operacional de RF03 é fora do produto e não aparece como rota. |

## 8. Estados

| Estado | Comportamento |
|---|---|
| **Vazio** | Campo de e-mail vazio, ajuda visível, ação ativa. Na etapa 2, campos vazios e ajuda visível. |
| **Carregando** | "Enviando..." / "Salvando..." com spinner de 16 px; largura do botão não muda; campos legíveis. |
| **Erro** | E-mail inválido, rede ou link inválido; mensagem com ícone + texto e uma saída. |
| **Sucesso** | Resposta genérica na etapa 1; login com aviso de senha alterada na etapa 2. |

## 9. Acessibilidade

- `type="email"`, `inputmode="email"`, `autocomplete="username"`, `spellcheck="false"` no e-mail.
- `autocomplete="new-password"` na nova senha; colar e gerenciador de senhas são permitidos (SC 3.3.8).
- "Mostrar" é botão de texto de 44 px com `aria-pressed` e rótulo que alterna para "Ocultar". Sem ícone de olho.
- Erros com `role="alert"` no resumo e `aria-describedby` no campo; foco no resumo ao enviar.
- O anúncio de envio usa `aria-live="polite"`: "Enviando o link."; não anuncie o e-mail.
- A 200% de zoom, o formulário cresce sem corte; sem `height` fixa.

## 10. Microtextos

| Elemento | Texto |
|---|---|
| `h1` etapa 1 | Recuperar senha |
| Apoio | Vamos enviar um link para você criar uma nova senha. |
| Rótulo | E-mail |
| Ajuda | Use o e-mail da sua conta. |
| Primário | Enviar link |
| Volta | Voltar para entrar |
| Aviso | Por segurança, não dizemos se um e-mail tem conta. |
| `h1` sucesso | Confira seu e-mail |
| Corpo | Se este e-mail tiver uma conta, enviamos um link para criar uma nova senha. |
| Corpo 2 | O link vale por pouco tempo e só pode ser usado uma vez. Confira também a pasta de spam. |
| `h1` etapa 2 | Criar nova senha |
| Rótulo | Nova senha |
| Ajuda | Use pelo menos 8 caracteres. |
| Primário | Salvar nova senha |
| Link inválido | Este link não vale mais. Ele pode ter expirado ou já ter sido usado. |
| Ação | Pedir novo link |
| Sucesso | Senha alterada. Entre com a nova senha. |
| Erro de rede | Sem conexão com a internet. Confira a rede e tente de novo. |

## 11. Fora de escopo

Redefinição por telefone, SMS, perguntas de segurança, login social, captcha, rota administrativa de reset e o procedimento operacional de linha de comando de RF03. Nenhuma tela mostra se o e-mail existe.

Atende: **RF03**. Regra: RN09 (não revelar a existência de conta).