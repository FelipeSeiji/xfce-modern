#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <unistd.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
static Display *d;
static Window root;
static int ignore(Display *display,XErrorEvent *e){return 0;}
static void run(Window w,int restore){
 char id[32];snprintf(id,sizeof id,"0x%08lx",w);
 pid_t p=fork();
 if(p==0){
  if(restore==2){execlp("bspc","bspc","node",id,"-g","hidden=off","-f",NULL);_exit(1);}
  if(restore) execlp("janela-bsp","janela-bsp","toggle",id,NULL);
  else execlp("bspc","bspc","node",id,"-g","hidden=on",NULL);
  _exit(1);
 }
 if(p>0)waitpid(p,NULL,0);
}
static void drag(Window w,int px,int py,int dir){
 XWindowAttributes a; Window r,c;int x,y,u,v;unsigned m;
 if(dir<0||dir>8||!XGetWindowAttributes(d,w,&a)||a.override_redirect||a.map_state!=IsViewable)return;
 if(!XQueryPointer(d,root,&r,&c,&x,&y,&u,&v,&m)||!(m&Button1Mask))return;
 if(XGrabPointer(d,root,False,0,GrabModeAsync,GrabModeAsync,None,None,CurrentTime)!=GrabSuccess)return;
 int ox=a.x,oy=a.y,lastx=px,lasty=py;
 int full=a.width>=DisplayWidth(d,DefaultScreen(d))-3&&a.height>=DisplayHeight(d,DefaultScreen(d))-3;
 while(XQueryPointer(d,root,&r,&c,&x,&y,&u,&v,&m)&&(m&Button1Mask)){
  if(x!=lastx||y!=lasty){
   lastx=x;lasty=y;
   if(full&&dir==8){
    double fraction=(double)(px-ox)/a.width;
    run(w,1); if(!XGetWindowAttributes(d,w,&a))break;
    ox=px-(int)(fraction*a.width);oy=py-18;full=0;
   }
   int dx=x-px,dy=y-py,X=ox,Y=oy,W=a.width,H=a.height;
   if(dir==8){X+=dx;Y+=dy;}
   else{
    if(dir==0||dir==6||dir==7){X+=dx;W-=dx;}
    if(dir==2||dir==3||dir==4)W+=dx;
    if(dir<=2){Y+=dy;H-=dy;}
    if(dir>=4&&dir<=6)H+=dy;
   }
   if(Y<0)Y=0;
   if(W>=80&&H>=45)XMoveResizeWindow(d,w,X,Y,W,H);
  }
  usleep(9000);
 }
 XUngrabPointer(d,CurrentTime);XFlush(d);
}
#include <string.h>
static Window panel;
static void attach(Window w){
 XClassHint h={0};
 if(!XGetClassHint(d,w,&h))return;
 if(h.res_class && !strcmp(h.res_class,"Tint2")){
  XWindowAttributes a;
  if(XGetWindowAttributes(d,w,&a)&&a.width>300){
   panel=w;
   XGrabButton(d,Button3,AnyModifier,w,False,ButtonPressMask|ButtonReleaseMask,GrabModeSync,GrabModeAsync,None,None);
  }
 }
 if(h.res_class)XFree(h.res_class);
 if(h.res_name)XFree(h.res_name);
}
static void discover(void){
 Window r,p,*children=NULL;unsigned int n;
 if(XQueryTree(d,root,&r,&p,&children,&n)){
  for(unsigned int i=0;i<n;i++)attach(children[i]);
  if(children)XFree(children);
 }
}
static void menu(void){
 pid_t child=fork();
 if(child==0){
  if(fork()==0){execlp("painel-popup","painel-popup","barra",NULL);_exit(1);}
  _exit(0);
 }
 if(child>0)waitpid(child,NULL,0);
}

int main(){
 d=XOpenDisplay(NULL);if(!d)return 1;
 XSetErrorHandler(ignore);root=DefaultRootWindow(d);
 Atom change=XInternAtom(d,"WM_CHANGE_STATE",False),move=XInternAtom(d,"_NET_WM_MOVERESIZE",False);
 Atom activate=XInternAtom(d,"_NET_ACTIVE_WINDOW",False);
 XSelectInput(d,root,SubstructureNotifyMask);discover();
 for(;;){
  XEvent e;XNextEvent(d,&e);
  if(e.type==MapNotify)attach(e.xmap.window);
  if(e.type==ButtonPress && e.xbutton.window==panel){
   if(e.xbutton.subwindow!=None)XAllowEvents(d,ReplayPointer,e.xbutton.time);
   else XAllowEvents(d,AsyncPointer,e.xbutton.time);
   XFlush(d);continue;
  }
  if(e.type==ButtonRelease && e.xbutton.window==panel){menu();continue;}
  if(e.type!=ClientMessage||e.xclient.format!=32)continue;
  XClientMessageEvent *a=&e.xclient;
  if(a->message_type==activate&&a->data.l[0]==2){XWindowAttributes wa;if(XGetWindowAttributes(d,a->window,&wa)&&wa.map_state==IsUnmapped)run(a->window,2);}
  if(a->message_type==change&&a->data.l[0]==IconicState)run(a->window,0);
  if(a->message_type==move)drag(a->window,a->data.l[0],a->data.l[1],a->data.l[2]);
 }
}
