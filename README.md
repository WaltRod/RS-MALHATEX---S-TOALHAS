# RS Malhatex — Landing Page

Landing page estática da RS Malhatex, organizada para versionamento no GitHub e publicação no Cloudflare Pages. O projeto não exige instalação de dependências nem processo de build.

## Estrutura

```text
.
├── index.html
├── assets/
│   ├── css/
│   │   ├── main.css
│   │   ├── animations.css
│   │   └── responsive.css
│   ├── images/
│   │   ├── backgrounds/
│   │   ├── brand/
│   │   ├── hero/
│   │   ├── products/
│   │   └── store/
│   └── js/
│       └── main.js
├── _headers
├── robots.txt
└── out/                 # Arquivos antigos/auxiliares, ignorados pelo Git
```

Não há vídeos na versão atual da página; por isso, nenhum diretório vazio de vídeo é mantido.

## Visualização local

Na raiz do projeto, execute:

```powershell
python -m http.server 8080
```

Depois acesse `http://localhost:8080`.

## Publicação no Cloudflare Pages

Ao conectar o repositório do GitHub:

- Framework preset: `None`
- Build command: deixe em branco
- Build output directory: `.`
- Root directory: `/`
- Production branch: `main`

O arquivo `_headers` configura cabeçalhos básicos de segurança e cache para a publicação.

## Pendências de conteúdo antes do domínio entrar no ar

- Substituir o WhatsApp provisório `5500000000000` em todos os CTAs pelo número comercial definitivo, no formato internacional e apenas com dígitos.
- Substituir `[INSERIR ENDEREÇO DA RS MALHATEX]` pelo endereço correto.
- Revisar títulos, descrições e textos comerciais com o responsável pela marca.

## Convenções

- HTML sem estilos ou scripts inline.
- CSS separado entre estilos principais, animações/acessibilidade de movimento e responsividade.
- Imagens agrupadas por finalidade e com nomes legíveis.
- Arquivos antigos, duplicados e materiais que não fazem parte da LP ficam em `out/` e não são versionados.
