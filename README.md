# XFCE Modern

Escolha como organizar suas janelas no XFCE em X11.

- **Com XFWM4**, use o [seletor de encaixe](#encaixe-com-xfwm4) para distribuir janelas com o mouse ou o teclado.
- **Com Bspwm**, explore o [perfil de janelas flutuantes](#perfil-bspwm) com barra Tint2, menu Rofi e efeitos adaptativos.

## Perfil Bspwm

O **Tint2** aparece ao levar o ponteiro à borda inferior, inclusive com janelas maximizadas. O **Rofi** organiza os aplicativos em ordem alfabética e aceita rolagem horizontal e vertical. O **Picom** alterna os efeitos conforme a fonte de energia. O **i3lock-color** bloqueia a sessão e o LightDM continua responsável pelo login.

| Atalho | Ação |
| --- | --- |
| Super | Abrir o Rofi com o xcape configurado |
| Super + ← ou → | Encaixar a janela em metade da tela |
| Alt + F9 | Minimizar |
| Alt + F10 | Maximizar ou restaurar |
| Alt + F4 | Fechar a janela |

### Preparar uma cópia para revisão

Em uma sessão gráfica, execute na raiz do repositório e escolha uma pasta de destino que ainda não exista.

~~~sh
/usr/bin/python3 bspwm/preparar.py "$HOME/perfil-bspwm-revisao"
~~~

O script gera os ícones e compila os controles de janela e de rolagem em uma pasta separada. A sessão atual permanece intacta. Os instaladores da raiz não ativam o Bspwm.

O perfil foi preparado no Linux Mint 22.3. Confira os identificadores da bateria, da alimentação e da tela antes de usar os scripts de energia em outro computador.

Consulte o [guia do Bspwm](bspwm/README.md) para instalar as dependências, configurar os serviços e testar o bloqueio de tela. A preparação foi testada em uma pasta temporária. A restauração completa em uma instalação limpa ainda aguarda validação.

## Encaixe com XFWM4

Organize janelas no XFCE arrastando a barra de título até o centro da borda superior. Passe o ponteiro sobre uma divisão para visualizar o espaço e solte para encaixar. Afaste o ponteiro para cancelar.

![Barra superior com seis opções de organização](docs/topo.png)

**Super + Z** abre o mesmo seletor pelo teclado. Escolha uma região com o mouse ou navegue com Tab e confirme com Enter. Esc fecha o menu.

![Menu de encaixe com metades, terços e quadrantes](docs/menu.png)

## Instalação do seletor para XFWM4

Para **XFCE com XFWM4 em X11**. A prévia translúcida requer composição. O encaixe funciona com o compositor padrão do XFCE. Ambientes Wayland não são compatíveis.

Em Linux Mint, Debian ou Ubuntu com XFCE, instale as dependências e abra a pasta do projeto.

~~~bash
sudo apt-get update
sudo apt-get install git python3-gi python3-gi-cairo python3-dbus gir1.2-gtk-3.0 gir1.2-wnck-3.0 xfconf xcape
git clone https://github.com/FelipeSeiji/xfce-modern.git
cd xfce-modern
/usr/bin/python3 instalar.py --verificar
/usr/bin/python3 instalar.py
~~~

Saia da sessão e entre novamente. A instalação básica ativa a barra superior e **Super + Z** na sua conta. Execute o instalador sem sudo. Se Super sozinho já aciona um comando, o instalador o associa a Ctrl + Alt + Espaço e usa xcape para preservar o toque na tecla Super. Se essa combinação estiver ocupada por outro comando, a instalação para antes de gravar os arquivos.

### Escolha os recursos

Para instalar os módulos opcionais, substitua o último comando acima por um dos exemplos. As opções podem ser combinadas. Para mudar a seleção depois, remova a instalação anterior e execute o instalador novamente.

~~~bash
/usr/bin/python3 instalar.py --atalhos --bloqueio
~~~

| Opção | Efeito |
| --- | --- |
| `--atalhos` | Super + ← ou → posiciona a janela. Super + ↑ maximiza. Super + ↓ restaura ou minimiza. Super + D mostra a área de trabalho. |
| `--bloqueio` | Acrescenta o tema violeta ao CSS GTK 3 da conta. Requer xfce4-screensaver instalado e configurado. |
| `--picom` | Ativa transições ao mudar tamanho ou posição das janelas. Requer Picom 12 ou superior, GLX e systemd de usuário. |
| `--verificar` | Mostra os atalhos e checa os pré-requisitos das opções escolhidas sem instalar. |
| `--remover` | Remove os componentes e recupera atalhos anteriores que ainda estão sob controle do instalador. |

### Animações do Picom

Confira a versão com `picom --version`. A configuração usa a animação experimental de geometria do Picom, com duração de 180 ms. Ela também pode atuar durante o arrasto manual. Se ocorrer atraso, mantenha o compositor padrão. Se já usa outro compositor, não habilite este módulo em paralelo. Quem já possui Picom configurado pode consultar [picom.conf](picom.conf) e incorporar apenas as regras desejadas.

~~~bash
/usr/bin/python3 instalar.py --verificar --atalhos --bloqueio --picom
/usr/bin/python3 instalar.py --atalhos --bloqueio --picom
~~~

Ao iniciar a sessão, o serviço opcional desliga a composição do XFWM e inicia o Picom. Ao parar o serviço, tenta reativar o compositor do XFWM. Para diagnosticar problemas, use `systemctl --user status xfce-modern-picom`. Para voltar ao padrão, pare o serviço com `systemctl --user stop xfce-modern-picom` e remova a instalação antes de reinstalar sem `--picom`.

### Bloqueio e login

![Prévia do diálogo de desbloqueio com nome genérico](docs/bloqueio.png)

O tema de bloqueio personaliza o campo de senha e os botões. Não altera a autenticação. Confira a legibilidade dos avisos no seu tema. O visual depende da versão do xfce4-screensaver.

A tela que aparece antes de entrar na sessão usa outro programa. Para quem usa **LightDM com Slick Greeter**, há um [modelo de configuração](temas/slick-greeter.conf) e um [tema GTK](temas/login.css). A aplicação é manual e opcional. É necessário ter Mint-Y-Dark-Purple instalado. Guarde uma cópia do arquivo anterior, coloque o CSS em `/usr/share/themes/XFCE-Modern/gtk-3.0/gtk.css` e mescle as opções da seção Greeter em `/etc/lightdm/slick-greeter.conf`. Preserve as demais configurações. O instalador não grava arquivos do sistema.

## Remoção e diagnóstico

~~~bash
/usr/bin/python3 instalar.py --remover
~~~

Saia e entre na sessão para encerrar os processos antigos. Os arquivos do programa ficam em `~/.local/share/xfce-modern` e os atalhos anteriores ficam no arquivo local `estado.json`. A remoção preserva mudanças posteriores nos atalhos e remove o bloco de CSS se ele estiver intacto. Se você editou o bloco, remova-o manualmente de `~/.config/gtk-3.0/gtk.css`.

- **A barra não aparece** — arraste pela barra de título da janela, mantendo o botão pressionado. Em uma sessão mínima com uma única janela, o XFWM pode não fornecer a lista de empilhamento ao libwnck. Abra uma segunda janela e tente novamente.
- **Uma janela não cabe na região** — aplicativos podem impor dimensões mínimas. O encaixe respeita a área disponível do monitor.
- **O atalho não funciona** — confira conflitos nas configurações de teclado do XFCE e do gerenciador de janelas. A tecla Super geralmente tem o logotipo do Windows.

## Testes

O primeiro teste valida a cobertura das seis divisões, inclusive em resoluções ímpares e monitores com origem negativa. O segundo requer uma sessão X11, dbus-run-session, desktop-file-utils e as dependências do instalador. Ele usa uma pasta temporária e um barramento D-Bus isolado para verificar instalação e remoção.

~~~bash
/usr/bin/python3 -m unittest discover -s tests
bash tests/instalacao.sh
~~~
