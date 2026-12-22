#include <X11/Xlib.h>
#include <X11/Xatom.h>
#include <string.h>
int main(int argc,char **argv){
 Display*d=XOpenDisplay(NULL);if(!d)return 1;
 Window r=DefaultRootWindow(d);Atom s=XInternAtom(d,"_NET_SUPPORTED",False),a=XInternAtom(d,"_GTK_FRAME_EXTENTS",False),type;
 unsigned long n,left;int format;unsigned char *buf=NULL;
 if(XGetWindowProperty(d,r,s,0,1024,False,XA_ATOM,&type,&format,&n,&left,&buf)!=Success||type!=XA_ATOM||left)return 1;
 Atom *list=(Atom*)buf;unsigned long k=0;
 for(unsigned long i=0;i<n;i++)if(list[i]!=a)list[k++]=list[i];
 if(argc==1&&n==k)XChangeProperty(d,r,s,XA_ATOM,32,PropModeAppend,(unsigned char*)&a,1);
 if(argc>1&&n!=k)XChangeProperty(d,r,s,XA_ATOM,32,PropModeReplace,buf,k);
 XCloseDisplay(d);
}
