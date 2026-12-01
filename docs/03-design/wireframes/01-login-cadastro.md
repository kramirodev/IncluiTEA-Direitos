# Tela 1 - Login e cadastro

> RF01, RF02 · RN07, RN09, RN16 · `design-system.md` §6.1, §6.2, §6.3
> Rota proposta: `/entrar` e `/criar-conta` (a confirmar em T-027). Duas rotas, o mesmo layout.

## 1. Objetivo

Deixar a pessoa entrar ou criar a conta com o mínimo de leitura, sem parecer cadastro de banco e sem esconder o que será feito com os dados. **Uma decisão por tela:** entrar **ou** criar conta, nunca as duas competindo.

## 2. Hierarquia

1. Marca (contexto, não ação)
2. `h1` "Entrar" ou "Criar conta"
3. Uma frase de apoio
4. Campos
5. Ação principal
6. Alternância entre entrar e criar conta
7. Aviso de projeto acadêmico e privacidade

## 3. Estrutura em 360 px - Entrar

```text
+--------------------------------------+
| IncluiTEA                            |
+--------------------------------------+
|                                      |
|  Entrar                              |
|  Use o e-mail e a senha da conta.    |
|                                      |
|  E-mail                              |
|  +--------------------------------+  |
|  |                                |  |
|  +--------------------------------+  |
|                                      |
|  Senha                               |
|  +--------------------------------+  |
|  |                                |  |
|  +--------------------------------+  |
|  [Mostrar]                           |
|                                      |
|  [Esqueci minha senha]               |
|                                      |
|  +--------------------------------+  |
|  |            Entrar              |  |  <- acento
|  +--------------------------------+  |
|                                      |
|  Ainda não tem conta?                |
|  [Criar conta]                       |
|                                      |
|  (i) Informação orientativa.         |
|  Regra vigente em 01/12/2026.        |
|  Projeto acadêmico. Não é do governo.|
+--------------------------------------+
```

- "Mostrar" é botão de texto de 44 px, com `aria-pressed` e rótulo que alterna para "Ocultar". **Não use ícone de olho.**
- O link "Esqueci minha senha" leva à tela de RF03, que não está nesta rodada; até existir, o link não é renderizado (nada de link morto).
- A frase "Informação orientativa" já aparece no login porque o produto trata de direitos, mesmo antes de autenticar.

## 4. Estrutura em 360 px - Criar conta

```text
+--------------------------------------+
| IncluiTEA                            |
+--------------------------------------+
|                                      |
|  Criar conta                         |
|  Você precisa de um e-mail.          |
|                                      |
|  E-mail                              |
|  +--------------------------------+  |
|  |                                |  |
|  +--------------------------------+  |
|  Você vai usar este e-mail para      |
|  entrar.                             |
|                                      |
|  Senha                               |
|  +--------------------------------+  |
|  |                                |  |
|  +--------------------------------+  |
|  [Mostrar]                           |
|  Use pelo menos 8 caracteres.        |
|                                      |
|  [ ] Declaro que sou responsável     |
|      legal pela criança.             |
|                                      |
|  [ ] Li e aceito o Termo de Uso e a  |
|      Política de Privacidade.        |
|                                      |
|  +--------------------------------+  |
|  |          Criar conta           |  |  <- acento
|  +--------------------------------+  |
|                                      |
|  Já tem conta? [Entrar]              |
|                                      |
|  (i) Informação orientativa...       |
+--------------------------------------+
```

- **Sem confirmação de senha.** O botão "Mostrar" resolve a conferência e evita redigitar (SC 3.3.7). A política de 8 caracteres é exemplo até o backend fechar a regra (DSN-11).
- Os dois checkboxes são obrigatórios e separados: um declara o vínculo (RN16), o outro registra o aceite do Termo/Política. O consentimento de dado sensível da criança (RF04/RN07) é pedido **antes do primeiro dado da criança**, em tela própria, fora desta rodada.
- O texto do Termo e da Política é link sublinhado; o checkbox não vem marcado.
- "Criar conta" é o único `accent`.

## 5. Comportamento

| # | Situação | Comportamento |
|---|---|---|
| A1 | Toque em "Mostrar" | Alterna o tipo do campo, mantém o foco e anuncia o novo estado; não move o cursor. |
| A2 | Envio | Valida no cliente o básico (vazio, formato) e no servidor a regra real; botão vira "Entrando..." / "Criando conta..." com spinner de 16 px e `aria-busy="true"`; segundo toque é ignorado. |
| A3 | Erro de credencial | Resumo `role="alert"` acima dos campos: "Não foi possível entrar. Confira o e-mail e a senha." **Nunca** diga qual dos dois está errado. |
| A4 | Erro de campo | Mensagem de 14,4 px abaixo do campo, ícone + texto, `aria-invalid="true"` e `aria-describedby`. |
| A5 | Erro de rede | Aviso no topo: "Sem conexão com a internet. Confira a rede e tente de novo." O que foi digitado permanece. |
| A6 | Muitas tentativas | "Muitas tentativas. Espere alguns minutos e tente de novo." Sem revelar limite exato. |
| A7 | Cadastro com e-mail existente | "Este e-mail já tem uma conta. Entre ou recupere a senha." (decisão DSN-12: específico no cadastro, genérico no login). |
| A8 | Sucesso | Redireciona para o painel; foco no `h1` "Meus pedidos"; anúncio implícito pelo foco. |
| A9 | Voltar do navegador | Não reenvia POST; mostra o formulário limpo ou a sessão existente. |
| A10 | Sessão já ativa | Se já autenticado, `/entrar` redireciona ao painel; não mostra formulário. |

## 6. Estados

| Estado | Desenho / comportamento |
|---|---|
| **Vazio** | Formulário em branco, sem mensagem e sem `autofocus` (o teclado cobriria o campo no celular). Ajuda visível antes de digitar. |
| **Carregando** | Botão com spinner e rótulo "Entrando..." / "Criando conta..."; altura não muda; campos permanecem legíveis. |
| **Erro** | Resumo no topo + erro no campo; foco no resumo; `role="alert"`. |
| **Sucesso** | Redireciona; não há tela intermediária. |

## 7. Acessibilidade

- `label` visível em todos os campos; `autocomplete="username"` e `current-password` / `new-password`.
- `inputmode="email"`, `type="email"`, `spellcheck="false"` no e-mail; senha com `type="password"` e botão "Mostrar".
- **Sem teste cognitivo** (sem captcha de imagem, sem pergunta de somas). A proteção contra abuso é rate limit no servidor, invisível.
- Colar e gerenciador de senhas são permitidos; não bloqueie `paste` (SC 3.3.8).
- Checkboxes com área de 44 px, rótulo clicável, `fieldset`/`legend` quando em grupo.
- Erros não mudam a ordem de tabulação; o resumo tem links para os campos na ordem visual.
- Botão de 52 px; links isolados com 44 px de altura.
- Texto em 18 px; a 200% de zoom, nada corta (usar `min-height`, não `height`).

## 8. Responsivo

- **>= 600 px:** formulário em cartão de 400 px centrado, marca acima; sem imagem lateral, sem split-screen. O cartão usa `shadow-1` e borda `line`.
- **>= 960 px:** o mesmo cartão, centralizado; o papel (`paper`) fica visível ao redor. Nada de hero.

## 9. Copy

Chaves e textos em `copy.md` §6.1. Resumo: `h1` "Entrar"/"Criar conta"; apoio "Use o e-mail e a senha da conta."; "Esqueci minha senha"; "Ainda não tem conta?"; "Criar conta"; "Já tem conta?"; "Entrar"; "Mostrar"/"Ocultar"; erros específicos.

## 10. Fora de escopo

Recuperação de senha (RF03), login social, login por telefone, captcha, consentimento de dado sensível (RF04), tela de termos completa. O cadastro só referencia esses textos.
