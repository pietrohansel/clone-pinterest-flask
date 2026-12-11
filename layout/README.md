# Layout com Bootstrap - Pinterest Clone

Este diretório contém os arquivos de layout e protótipos visuais responsivos criados com **Bootstrap 5.3**, **Bootstrap Icons** e CSS customizado com a identidade visual do Pinterest.

---

## 📁 Estrutura de Arquivos

| Arquivo | Descrição |
|---|---|
| `style.css` | Folha de estilos customizada (grade Masonry estilo Pinterest, botões pílula vermelhos `#e60023`, sombras e overlays de pins) |
| `base.html` | Template base contendo CDN do Bootstrap 5, Bootstrap Icons, blocos Jinja2 (`{% block %}`) e importações de estilo |
| `navbar.html` | Barra de navegação com logo do Pinterest, busca arredondada, modal de criação/upload e menu de usuário |
| `homepage.html` | Tela de Login com card centralizado, logo oficial e campos de autenticação |
| `criarconta.html` | Tela de Cadastro (Username, E-mail, Senha e Confirmação de Senha) |
| `feed.html` | Feed principal no clássico layout **Masonry** com cards de fotos dinâmicas, hover de "Salvar", autor e ações |
| `perfil.html` | Página de perfil do usuário com avatar grande, estatísticas, abas (Criados/Salvos) e galeria de fotos |
| `index.html` | Atalho que abre a homepage |

---

## 🎨 Características do Design

1. **Masonry Grid Puro em CSS**:
   - As fotos se organizam automaticamente em colunas (5 em telas grandes, 4 em médias, 3 e 2 em tablets e 1 no mobile).
   - Sem espaços em branco verticais, acomodando fotos em retrato ou paisagem perfeitamente.

2. **Cores e Componentes do Pinterest**:
   - Vermelho Pinterest: `#e60023` (Hover: `#b6001a`)
   - Botões arredondados em formato de pílula (`border-radius: 9999px`)
   - Barra de pesquisa integrada com ícone de lupa
   - Cards com cantos arredondados (`border-radius: 16px`) e efeito hover com botão de "Salvar"

3. **Modal de Upload de Fotos**:
   - Integrado tanto no feed quanto no perfil, permitindo o envio de novas imagens com título e descrição.

---

## 🚀 Como testar no navegador

Você pode dar um duplo clique diretamente nos arquivos `.html` ou abrir no seu navegador preferido (ex: `feed.html`, `homepage.html`, `perfil.html`) para visualizar o design antes de integrá-los ao Flask.
