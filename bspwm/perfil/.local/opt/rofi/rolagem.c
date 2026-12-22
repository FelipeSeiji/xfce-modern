#define _GNU_SOURCE
#include <dlfcn.h>
#include <xcb/xcb.h>
#include <stdlib.h>
#include <X11/extensions/XInput2.h>
#include <string.h>
// O ponteiro mestre herda as classes do dispositivo que está em uso.
static Display *display;
static int mouse_ativo(void) {
 if (!display) display = XOpenDisplay(NULL);
 if (!display) return 0;
 int n=0,source=-1,mouse=0;
 XIDeviceInfo *devices=XIQueryDevice(display,XIAllDevices,&n);
 if (!devices) return 0;
 for(int i=0;i<n;i++){
  XIDeviceInfo *d=&devices[i];
  if(d->use!=XIMasterPointer) continue;
  for(int j=0;j<d->num_classes;j++)
   if(d->classes[j]->type==XIButtonClass) source=d->classes[j]->sourceid;
 }
 for(int i=0;i<n;i++)
  if(devices[i].deviceid==source && strcasestr(devices[i].name,"mouse")) mouse=1;
 XIFreeDeviceInfo(devices);
 return mouse;
}
static unsigned direcao(unsigned b,int mouse){
 return mouse && b>=4 && b<=7 ? (b^1) : b;
}

// Preserve single steps and direction changes. Skip every fourth rapid step.
xcb_generic_event_t *xcb_poll_for_event(xcb_connection_t *c) {
 static xcb_generic_event_t *(*next)(xcb_connection_t *);
 static unsigned last,button,count,skip;
 if(!next) next=dlsym(RTLD_NEXT,"xcb_poll_for_event");
 for(;;){
  xcb_generic_event_t *ev=next(c);
  if(!ev)return NULL;
  unsigned type=ev->response_type&127;
  if(type!=XCB_BUTTON_PRESS && type!=XCB_BUTTON_RELEASE)return ev;
  xcb_button_press_event_t *b=(void*)ev;
  if(b->detail<4 || b->detail>7)return ev;
  static unsigned mapped[8];
  unsigned raw=b->detail;
  if(type==XCB_BUTTON_PRESS) mapped[raw]=direcao(raw,mouse_ativo());
  if(mapped[raw]) b->detail=mapped[raw];
  unsigned bit=1u<<b->detail;
  if(type==XCB_BUTTON_RELEASE){
   if(!(skip&bit))return ev;
   skip &= ~bit;
  } else {
   skip &= ~bit;
   if(button!=b->detail || b->time-last>120)count=0;
   last=b->time;button=b->detail;
   if(++count%4)return ev;
   skip|=bit;
  }
  free(ev);
 }
}
