#define _GNU_SOURCE
#include <dlfcn.h>
#include <xcb/xcb.h>
#include <stdlib.h>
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
