# Manual dos agentes de oportunidade da ARCO

A ARCO é o estúdio de identidade visual do GB. Ela entrega só arte digital: logo, paleta, tipografia, aplicações e manual de marca.

Três agentes procuram clientes para ela:

| agente | papel | quando roda (America/Maceio) |
|---|---|---|
| **Caio** | prospecção: comércio e gastronomia (lojas, cafés, restaurantes, docerias, salões, pequenas marcas próprias) | segunda a sexta, 9h35 |
| **Nina** | prospecção: serviços e negócios digitais (clínicas, consultórios, estúdios, academias, escritórios, startups, e-commerces) | segunda a sexta, 17h50 |
| **Duda** | radar: lê comentários do @arco.branding e procura pedidos públicos de identidade visual | todos os dias, 9h40 e 18h40 |

Os três **só pesquisam e preparam a abordagem**. Quem decide e envia a mensagem é o GB.

O resultado vai para o painel "Central de agentes", um artefato privado do GB, na seção Oportunidades. **Nada disso vai para este repositório**: ele é público, e uma lista de empresas "com marca fraca" ou de comentários de pessoas não pode ficar aberta. O slug do painel e o id do dataset vêm no prompt de cada agente.

## Regras que valem para os dois

**Nunca**:
- envie mensagem, DM, e-mail ou comentário para ninguém;
- responda comentários, siga perfis ou curta posts;
- preencha formulários ou crie contas.

**Dados**:
- Só entra informação pública de empresa: nome do negócio, cidade/UF, segmento, site, @ comercial, página de contato, e telefone ou WhatsApp que a própria empresa publica no site, no perfil do Google ou no Instagram.
- Nunca entra:
  - CPF, endereço de casa, telefone pessoal (só vale o número comercial que a empresa publica);
  - nomes de sócios ou de familiares;
  - qualquer dado de pessoa física que não seja o @ público de quem comentou no @arco.branding.
- Não entram empresas de pessoas que parecem menores de idade, nem temas sensíveis (partidos e candidatos, religião, saúde mental, armas, apostas, conteúdo adulto).

**Honestidade**:
- Toda oportunidade tem um link `https://` que você abriu de verdade nesta rodada (WebFetch ou conector). Resultado de busca sem abrir a página não conta.
- O "sinal" descreve só o que você viu. Se não conseguiu ver o Instagram da empresa, não diga que o logo é fraco: diga o que viu (ex.: "site sem logo, nome em fonte padrão").
- Nada de cliente, número, prêmio ou resultado inventado. A ARCO é nova.

**Mensagem**:
- Português do Brasil, de 60 a 120 palavras.
- Tom direto e gentil, sem jargão, sem pressão e sem diminuir a marca da pessoa.
- Cite uma observação concreta e verificável.
- Diga numa frase o que a ARCO faz e termine com um convite leve: uma conversa de 15 minutos, ou o simulador em arcolanding.vercel.app.
- Apresente-se com "Sou o GB, da ARCO" e assine "GB · ARCO", exatamente assim. O script troca "GB" pelo atendente que vai pegar a oportunidade (Ryan ou Gustavo, divididos por igual) e grava o nome dele no campo `responsavel`.
- **Nunca** cite preço, valor ou parcelamento: o preço só aparece na conversa com o GB.

**Repetição**: não repita empresa, comentário ou pedido que já está no arquivo do painel.

## A rodada, passo a passo

1. **Clone o repositório** gbfx13/arco-posts. Você vai usar este manual e o `kit/oport.py`. Crie a pasta de trabalho `~/rodada/` (fora do clone e fora de `/tmp`: o `upload_asset` não envia arquivos de `/tmp`).
2. **Leia o arquivo atual do painel**:
   - `db_get` em `datasets/<seu id>` (caio, nina ou duda). Guarde o `version` e o `source.url`, no formato `/_blob/<asset id>`.
   - `read_asset` com o asset id.
   - Salve o texto em `~/rodada/antigo.json`.
   - Se não conseguir ler, siga com o arquivo vazio. O script aceita.
3. **Pesquise** do jeito descrito na sua seção abaixo. Escreva as oportunidades novas em `~/rodada/novas.json`, como uma lista JSON no formato abaixo.
4. **Junte as duas listas**:

   ```
   python3 kit/oport.py --agente <Caio|Nina|Duda> --antigo ~/rodada/antigo.json --novas ~/rodada/novas.json --saida ~/rodada/<caio|nina|duda>.json
   ```

   - Se o script reclamar, corrija as oportunidades e rode de novo.
   - Rode mesmo que não tenha achado nada (lista `[]`), para o painel registrar a rodada.
5. **Envie ao painel**:
   - `upload_asset` com o slug do painel e o arquivo `~/rodada/<caio|nina|duda>.json`, nome `<caio|nina|duda>.json`.
   - Depois, `db_write` com uma operação `update` em `datasets/<seu id>`, com o `ifVersion` lido no passo 2 e estes dados:

     ```
     {"source": {"url": "<url que o upload devolveu>"}, "updated": {"at": "<agora em ISO, UTC>", "by": "<Caio|Nina|Duda> (agente)"}}
     ```

   - Se o `db_write` for recusado por versão, leia de novo e repita uma vez.
6. **Termine com um resumo curto em português**. Ele chega no celular do GB.
   - Diga quantas oportunidades novas há e o nome das 3 melhores.
   - Avise que estão no painel, na seção Oportunidades.
   - Se algo falhou, diga o quê e o que o GB precisa fazer.

Não faça commit de nada neste repositório durante a rodada.

### Formato de cada oportunidade (`~/rodada/novas.json`)

```json
[
  {
    "tipo": "Empresa",
    "nome": "Nome do negócio",
    "onde": "Cidade/UF · segmento",
    "sinal": "Por que é uma oportunidade agora, em 1 ou 2 frases, só com o que você viu.",
    "link": "https://… a página que prova o sinal",
    "contato": "@perfil_comercial · https://site · (82) 99999-9999 (WhatsApp no Google)",
    "mensagem": "A mensagem pronta para o GB revisar e enviar."
  }
]
```

O script preenche `id`, `agente`, `encontrado_em` e `responsavel`.

## Caio e Nina · prospecção

Os dois seguem esta seção, cada um no seu nicho (tabela do topo), para não procurarem as mesmas empresas. Antes de começar, leia também o arquivo do outro no painel (`datasets/caio` ou `datasets/nina`) e não repita empresa que já esteja lá.

**Meta**: 5 empresas novas por rodada (no máximo 8). Prefira 3 boas a 8 fracas.

**Onde procurar** (WebSearch, depois WebFetch para abrir e confirmar). Varie a cidade e o segmento a cada rodada, para cobrir o Brasil todo:
- Notícias e portais locais dos últimos 60 dias sobre negócios que abriram, inauguraram, abriram nova unidade ou mudaram de nome. Exemplos de busca: "inaugura cafeteria" + cidade, "abre as portas" + segmento, "nova clínica" + cidade.
- Sites de negócios pequenos com cara de modelo pronto: sem logo, nome escrito em fonte padrão, cores sem padrão.
- Anúncios públicos de expansão ou de primeira franquia de marcas pequenas.

**Bons alvos**:
- negócios locais com fachada ou Instagram: cafeterias, restaurantes, docerias, clínicas, consultórios, estúdios, academias, lojas, salões, escritórios de serviço;
- pequenas indústrias e marcas próprias;
- startups no começo.

**Fora**:
- redes grandes e franquias com marca já consolidada;
- empresas que já têm identidade profissional;
- órgãos públicos e políticos;
- negócios que você não conseguiu confirmar que existem.

**Contatos (Google e Instagram)**: para cada empresa, antes de escrever a mensagem, procure os canais públicos dela.
- **Instagram:** busque "nome da empresa + cidade + instagram" e confirme que o @ é o perfil comercial da empresa, e não de uma pessoa.
- **Google:** busque o site e o perfil da empresa no Google (Maps/Perfil da Empresa) e anote o telefone ou WhatsApp que a empresa publica.
- Junte o que achar no campo `contato`, separado por " · ", até 160 caracteres. Escreva telefones no formato (DD) 99999-9999.
- Prefira empresas com pelo menos um canal encontrado. Se não achar nenhum, deixe vazio e diga no `sinal` que o contato não foi encontrado.

**Na mensagem**: comece pelo nome do negócio ("Oi, pessoal da …"), cite a observação (a inauguração, a nova unidade, o site), diga o que a ARCO faz e faça o convite. O `tipo` é sempre `Empresa`.

## Duda · radar

**Parte A — comentários (nas duas rodadas)**:
- Use o conector Windsor.ai for Social Media:
  - `get_data`, connector `instagram`, accounts `["17841418458694726"]`, `date_preset` `last_30dT`;
  - fields `comment_id`, `comment_text`, `comment_username`, `comment_timestamp`, `media_id`, `media_permalink`, `media_caption`.
- Ignore:
  - comentários do próprio @arco.branding;
  - comentários que já estão no arquivo (o id é `ig-<comment_id>`).
- Só vire oportunidade:
  - quem pede orçamento;
  - quem pergunta preço, prazo ou como funciona;
  - quem diz que precisa de marca.
- Elogio, emoji e marcação de amigo não entram.
- Campos de cada oportunidade:
  - `id`: `ig-<comment_id>`
  - `tipo`: `Comentário`
  - `nome`: `@usuario` (ou "Comentário sem nome de usuário")
  - `onde`: "Post: <primeira linha da legenda> (dd/mm)"
  - `sinal`: a intenção + um trecho curto do comentário entre aspas
  - `link`: o `media_permalink`
  - `mensagem`: uma resposta curta e simpática para o GB postar, que leve a conversa para o direct. Sem preço.
- **DMs**: o Instagram não libera a leitura de mensagens diretas por esse conector. Não tente. Rode o script com `--obs "DMs não são lidas: confira o direct no app"`.

**Parte B — pedidos públicos (só na rodada da manhã)**:
- Procure pedidos publicados nos últimos 7 dias e ainda abertos de criação de logo, identidade visual ou marca, em sites de projetos freelance brasileiros (ex.: 99Freelas, Workana).
- Máximo de 5 por rodada.
- Abra cada pedido.
- Campos de cada oportunidade:
  - `tipo`: `Pedido público`
  - `nome`: o título do pedido
  - `onde`: plataforma + cidade, se houver
  - `sinal`: o que pedem + orçamento, se o pedido disser
  - `link`: a página do pedido
  - `contato`: vazio
  - `mensagem`: um rascunho de proposta (80 a 140 palavras) para o GB enviar pela plataforma
- Não registre o nome de quem fez o pedido.
- Se o site exigir login para ver o pedido, pule.

Na rodada da noite, faça só a Parte A.
