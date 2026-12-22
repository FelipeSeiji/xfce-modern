# Perfil opcional para XFCE com Bspwm em X11

Este diretório guarda a configuração de uma sessão Linux Mint 22.3. Os instaladores da raiz continuam independentes. O perfil inclui a barra Tint2 sempre visível com 32 pixels reservados, o Rofi em ordem alfabética com rolagem nos dois eixos, o Picom adaptativo, a política de energia, os atalhos, os serviços de usuário e o bloqueio i3lock-color. O login continua a cargo do LightDM.

## Preparar uma cópia para revisão

Em uma sessão gráfica, dentro desta pasta, execute o comando abaixo com um destino novo.

~~~sh
/usr/bin/python3 preparar.py "$HOME/perfil-bspwm-revisao"
~~~

O script substitui os marcadores de conta, compila os controles de janelas e a biblioteca de rolagem e gera os ícones com o tema GTK disponível. Requer Python 3, PyGObject, GTK 3, compilador C, cabeçalhos X11, XCB e XInput2 (pacote `libxi-dev` no Mint) e libXinerama.so.1. O resultado fica separado do perfil ativo. Os ícones podem variar conforme o tema.

## Restaurar por componente

1. Faça uma cópia das configurações existentes. Compare os arquivos ocultos da pasta gerada com os da sua conta. Mescle a exportação GTK_CSD de .xsessionrc se o arquivo já existir.
2. Confira as dependências antes de ativar qualquer entrada de inicialização. Os executáveis de terceiros ficam fora do Git. Os lançadores esperam, sob ~/.local/opt, bspwm/{bspwm,bspc,sxhkd}, rofi/usr/bin/rofi, tint2/bin/tint2, picom-13/bin/picom e i3lock-color/{i3lock-color,xss-lock}. Ajuste os caminhos para instalações da distribuição. O atalho Super usa ~/.local/bin/xcape apontando para /usr/bin/xcape.
3. Confira também wmctrl, xfconf, libwnck 3 com GI, Python D-Bus, Pillow, wpctl, pactl, Zenity, Xephyr, xfce4-screensaver e as ferramentas X11. O Picom precisa aceitar as animações da versão 13. Os atalhos da barra pressupõem os aplicativos indicados nos arquivos desktop.
4. Adapte BAT1, ACAD, eDP-1 e os modos de vídeo ao equipamento antes de usar carga, nitro-energia e picom-janela. As entradas Hidden=true registram programas desativados nesta sessão. Revise cada uma antes de copiar.
5. Depois de instalar os arquivos escolhidos em ~/.config e ~/.local, execute systemctl --user daemon-reload e systemctl --user enable max-bsp.service. iniciar-bsp inicia o gerenciador e as teclas. barra-tint2 usa o painel do XFCE como alternativa. O script corrigir-barra.py serve para instalações anteriores.
6. Recrie os atalhos de referencias/atalhos.txt nas configurações de teclado do XFCE. Substitua @HOME@ pelo caminho da conta. Super abre o Rofi via Ctrl+Alt+Espaço. Alt+F10 maximiza e restaura. Alt+F4 fecha. Após reiniciar, maximize uma janela e confirme que a barra continua visível. Teste os dois eixos no Rofi com o mouse e o touchpad. Dispositivos com “mouse” no nome usam rolagem convencional. Os demais mantêm a rolagem natural.
7. Mantenha o bloqueio atual até verificar a autenticação e a suspensão. O fundo usa uma imagem local ~/.face. Testar-i3color usa Xephyr e altera o comando de bloqueio após desbloqueio bem-sucedido. Só ative i3color-auto após validar o conjunto. Os XML em referencias registram o estado observado com xss-lock e não devem ser importados isoladamente, pois desativam mecanismos de bloqueio do XFCE. restaurar-bloqueio.sh retorna ao xfce4-screensaver.

O perfil não inclui a foto da conta, credenciais, caches ou dados de aplicativos. A preparação foi testada em diretório temporário. A restauração integral em uma instalação limpa permanece sem teste.
