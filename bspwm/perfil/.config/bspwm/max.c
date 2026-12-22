#include <X11/Xlib.h>
#include <X11/Xatom.h>
#include <stdint.h>
typedef struct {int id; short x,y,w,h;} Monitor;
extern Monitor *XineramaQueryScreens(Display*,int*);
static Display *d;
static Window root;
static Atom state,hor,ver,fs,geo;
static int ignore(Display *a,XErrorEvent *e){return 0;}
static unsigned long *get(Window w,Atom prop,Atom type,unsigned long *n){
 Atom actual;int fmt;unsigned long rest;unsigned char *p=NULL;
 *n=0;
 if(XGetWindowProperty(d,w,prop,0,128,False,type,&actual,&fmt,n,&rest,&p)!=Success||fmt!=32||type!=actual){
  if(p)XFree(p);
  *n=0;return NULL;
 }
 return (unsigned long*)p;
}
static void syncstate(Window w){
 unsigned long n,*p=get(w,state,XA_ATOM,&n);
 int h=0,v=0,f=0;
 for(unsigned long i=0;i<n;i++){h|=p[i]==hor;v|=p[i]==ver;f|=p[i]==fs;}
 if(p)XFree(p);
 if(f)return;
 p=get(w,geo,XA_INTEGER,&n);
 XWindowAttributes a;
 if(!XGetWindowAttributes(d,w,&a)||a.override_redirect||a.map_state!=IsViewable)goto done;
 if(h&&v){
  int x=0,y=0,width=DisplayWidth(d,0),height=DisplayHeight(d,0),count=0;
  Monitor *ms=XineramaQueryScreens(d,&count);
  int cx=a.x+a.width/2,cy=a.y+a.height/2;
  for(int i=0;i<count;i++){
   Monitor m=ms[i];
   if(cx>=m.x&&cx<m.x+m.w&&cy>=m.y&&cy<m.y+m.h){
    x=m.x;y=m.y;width=m.w;height=m.h;break;
   }
  }
  if(ms)XFree(ms);
  if(n!=4){
   long old[]={a.x,a.y,a.width,a.height};
   if(a.width==width&&a.height==height){old[0]=x+width/8;old[1]=y+height/8;old[2]=width*3/4;old[3]=height*3/4;}
   XChangeProperty(d,w,geo,XA_INTEGER,32,PropModeReplace,(unsigned char*)old,4);
  }
  if(a.x!=x||a.y!=y||a.width!=width||a.height!=height)XMoveResizeWindow(d,w,x,y,width,height);
 }else if(n==4){
  XDeleteProperty(d,w,geo);
  if(p[2]>0&&p[3]>0&&p[2]<65536&&p[3]<65536)XMoveResizeWindow(d,w,(int32_t)p[0],(int32_t)p[1],p[2],p[3]);
 }
done: if(p)XFree(p);
}
static void watch(Window w){
 XWindowAttributes a;
 if(!XGetWindowAttributes(d,w,&a)||a.override_redirect||a.class==InputOnly)return;
 XSelectInput(d,w,PropertyChangeMask);
 syncstate(w);
}
int main(void){
 d=XOpenDisplay(NULL);if(!d)return 1;
 XSetErrorHandler(ignore);root=DefaultRootWindow(d);
 state=XInternAtom(d,"_NET_WM_STATE",False);
 hor=XInternAtom(d,"_NET_WM_STATE_MAXIMIZED_HORZ",False);
 ver=XInternAtom(d,"_NET_WM_STATE_MAXIMIZED_VERT",False);
 fs=XInternAtom(d,"_NET_WM_STATE_FULLSCREEN",False);
 geo=XInternAtom(d,"_FELIPE_BSP_RESTORE",False);
 XSelectInput(d,root,SubstructureNotifyMask);
 Window r,parent,*kids=NULL;unsigned count;
 if(XQueryTree(d,root,&r,&parent,&kids,&count)){
  for(unsigned i=0;i<count;i++)watch(kids[i]);
  if(kids)XFree(kids);
 }
 for(;;){
  XEvent e;XNextEvent(d,&e);
  if(e.type==MapNotify)watch(e.xmap.window);
  if(e.type==PropertyNotify&&e.xproperty.atom==state)syncstate(e.xproperty.window);
 }
}
